import os
import re
import time
from pathlib import Path
from app.database import get_connection, init_db
from app.parser import extract_text_from_pdf, detect_metadata_from_text, parse_articles_from_pages

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "storage" / "uploads"

def reindex_all():
    init_db()
    conn = get_connection()
    cursor = conn.cursor()

    # Clear previous indexes
    cursor.execute("DELETE FROM articles_fts")
    cursor.execute("DELETE FROM articles")
    cursor.execute("DELETE FROM documents")
    conn.commit()

    pdf_files = sorted([f for f in UPLOAD_DIR.glob("*.pdf") if f.is_file()])
    print(f"Memproses {len(pdf_files)} file PDF dengan parser halaman presisi...")

    for pdf_path in pdf_files:
        filename = pdf_path.name
        print(f"\n[+] Membaca: {filename} ...")
        start_t = time.time()
        try:
            pages = extract_text_from_pdf(str(pdf_path))
            if not pages:
                print("    [!] Halaman kosong.")
                continue

            first_pages_text = "\n".join([text for _, text in pages[:4]])
            meta = detect_metadata_from_text(first_pages_text, filename)
            articles = parse_articles_from_pages(pages)

            cursor.execute("""
                INSERT INTO documents (title, short_title, doc_type, number_year, filename, file_path, page_count, pasal_count)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                meta["title"],
                meta["short_title"],
                meta["doc_type"],
                meta["number_year"],
                filename,
                f"storage/uploads/{filename}",
                len(pages),
                len(articles)
            ))
            doc_id = cursor.lastrowid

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
                    art_id, doc_id, meta["title"], meta["short_title"], meta["doc_type"], art["bab"], art["pasal_number"], art["content"]
                ))

            conn.commit()
            elapsed = round(time.time() - start_t, 1)
            print(f"    [OK] Selesai ({elapsed}s): {len(articles)} pasal dari {len(pages)} halaman.")
        except Exception as e:
            print(f"    [ERR] Gagal: {e}")

    conn.close()
    print("\n=== Re-indexing selesai dengan sukses! ===")

if __name__ == "__main__":
    reindex_all()
