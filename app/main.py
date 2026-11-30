import os
import shutil
from pathlib import Path
from typing import Optional, List

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.database import get_connection, init_db
from app.parser import extract_text_from_pdf, detect_metadata_from_text, parse_articles_from_pages
from app.search import search_articles
from app.seed_data import seed_database_if_empty

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "storage" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Kitab Air & Regulasi - Legal Search Engine")

# Mount static files and templates
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

@app.on_event("startup")
def startup_event():
    init_db()
    seed_database_if_empty()
    try:
        from sync_uploads import index_all_uploads
        index_all_uploads()
    except Exception as e:
        print("Auto-sync uploads warning:", e)

@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/search")
def api_search(
    q: str = Query("", description="Kata kunci pencarian"),
    doc_type: Optional[str] = Query(None, description="Filter jenis aturan (UU, PP, Permen, dll)"),
    doc_id: Optional[int] = Query(None, description="Filter dokumen tertentu"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0)
):
    results = search_articles(query=q, doc_type=doc_type, doc_id=doc_id, limit=limit, offset=offset)
    return results

@app.get("/api/documents")
def get_documents():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, title, short_title, doc_type, number_year, filename, 
               page_count, pasal_count, description, created_at
        FROM documents
        ORDER BY created_at DESC
    """)
    rows = cursor.fetchall()
    conn.close()

    documents = []
    for r in rows:
        documents.append({
            "id": r["id"],
            "title": r["title"],
            "short_title": r["short_title"],
            "doc_type": r["doc_type"],
            "number_year": r["number_year"],
            "filename": r["filename"],
            "page_count": r["page_count"],
            "pasal_count": r["pasal_count"],
            "description": r["description"],
            "created_at": r["created_at"],
            "pdf_url": f"/uploads/{r['filename']}" if (UPLOAD_DIR / r["filename"]).exists() else None
        })
    return {"documents": documents}

@app.get("/api/article/{article_id}")
def get_article(article_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT a.*, d.title AS doc_title, d.short_title, d.doc_type, d.number_year, d.filename
        FROM articles a
        JOIN documents d ON a.doc_id = d.id
        WHERE a.id = ?
    """, (article_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="Pasal tidak ditemukan")

    return {
        "id": row["id"],
        "doc_id": row["doc_id"],
        "bab": row["bab"],
        "pasal_number": row["pasal_number"],
        "content": row["content"],
        "page_start": row["page_start"],
        "page_end": row["page_end"],
        "doc_title": row["doc_title"],
        "short_title": row["short_title"],
        "doc_type": row["doc_type"],
        "number_year": row["number_year"],
        "filename": row["filename"],
        "pdf_url": f"/uploads/{row['filename']}" if (UPLOAD_DIR / row["filename"]).exists() else None
    }

@app.post("/api/upload")
async def upload_pdf(
    file: UploadFile = File(...),
    custom_title: Optional[str] = Form(None),
    custom_type: Optional[str] = Form(None)
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Hanya file PDF yang diperbolehkan.")

    # Save to disk
    safe_filename = file.filename.replace(" ", "_")
    target_path = UPLOAD_DIR / safe_filename
    
    # Avoid overwriting directly if name conflicts
    counter = 1
    stem = Path(safe_filename).stem
    suffix = Path(safe_filename).suffix
    while target_path.exists():
        safe_filename = f"{stem}_{counter}{suffix}"
        target_path = UPLOAD_DIR / safe_filename
        counter += 1

    with open(target_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        pages = extract_text_from_pdf(str(target_path))
        if not pages:
            target_path.unlink(missing_ok=True)
            raise HTTPException(status_code=400, detail="File PDF kosong atau tidak dapat diekstrak.")

        # Combine text of first few pages for metadata
        first_pages_text = "\n".join([text for _, text in pages[:4]])
        meta = detect_metadata_from_text(first_pages_text, safe_filename)

        final_title = custom_title.strip() if custom_title and custom_title.strip() else meta["title"]
        final_type = custom_type.strip() if custom_type and custom_type.strip() else meta["doc_type"]
        short_title = meta["short_title"]
        number_year = meta["number_year"]

        # Anti-duplicate check
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, filename FROM documents WHERE filename = ? OR title = ?", (safe_filename, final_title))
        existing_doc = cursor.fetchone()
        if existing_doc:
            conn.close()
            target_path.unlink(missing_ok=True)
            return JSONResponse(
                status_code=400,
                content={
                    "detail": f"Peraturan '{existing_doc['title']}' sudah ada di dalam sistem. Dokumen tidak ditambahkan ulang agar tidak terjadi duplikasi."
                }
            )

        # Parse articles
        articles = parse_articles_from_pages(pages)

        cursor.execute("""
            INSERT INTO documents (title, short_title, doc_type, number_year, filename, file_path, page_count, pasal_count)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            final_title,
            short_title,
            final_type,
            number_year,
            safe_filename,
            str(target_path.relative_to(BASE_DIR)),
            len(pages),
            len(articles)
        ))
        doc_id = cursor.lastrowid

        # Insert articles & FTS index
        for art in articles:
            cursor.execute("""
                INSERT INTO articles (doc_id, bab, pasal_number, content, page_start, page_end)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                doc_id, art["bab"], art["pasal_number"], art["content"], art["page_start"], art["page_end"]
            ))
            art_id = cursor.lastrowid

            cursor.execute("""
                INSERT INTO articles_fts (article_id, doc_id, doc_title, short_title, doc_type, bab, pasal_number, content)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                art_id, doc_id, final_title, short_title, final_type, art["bab"], art["pasal_number"], art["content"]
            ))

        conn.commit()
        conn.close()

        return {
            "success": True,
            "message": f"Berhasil mengekstrak {len(articles)} pasal dari {len(pages)} halaman.",
            "document": {
                "id": doc_id,
                "title": final_title,
                "short_title": short_title,
                "doc_type": final_type,
                "page_count": len(pages),
                "pasal_count": len(articles),
                "filename": safe_filename
            }
        }
    except Exception as e:
        if target_path.exists():
            target_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"Gagal memproses file PDF: {str(e)}")

@app.delete("/api/documents/{doc_id}")
def delete_document(doc_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT filename FROM documents WHERE id = ?", (doc_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Dokumen tidak ditemukan")

    filename = row["filename"]
    file_path = UPLOAD_DIR / filename

    # Delete from FTS
    cursor.execute("DELETE FROM articles_fts WHERE doc_id = ?", (doc_id,))
    # Delete from articles
    cursor.execute("DELETE FROM articles WHERE doc_id = ?", (doc_id,))
    # Delete from documents
    cursor.execute("DELETE FROM documents WHERE id = ?", (doc_id,))

    conn.commit()
    conn.close()

    # Delete file
    if file_path.exists():
        file_path.unlink(missing_ok=True)

    return {"success": True, "message": "Dokumen dan seluruh pasal terkait berhasil dihapus."}

@app.get("/api/stats")
def get_stats():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM documents")
    total_docs = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM articles")
    total_articles = cursor.fetchone()[0]

    cursor.execute("SELECT doc_type, COUNT(*) as count FROM documents GROUP BY doc_type")
    type_counts = {r["doc_type"]: r["count"] for r in cursor.fetchall()}

    conn.close()
    return {
        "total_documents": total_docs,
        "total_articles": total_articles,
        "doc_types": type_counts
    }
