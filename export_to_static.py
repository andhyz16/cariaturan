import json
from pathlib import Path
from app.database import get_connection

BASE_DIR = Path(__file__).resolve().parent
STATIC_JSON = BASE_DIR / "static" / "data.json"
INDEX_HTML = BASE_DIR / "index.html"

def export_database_to_json():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, title, short_title, doc_type, filename, page_count, pasal_count
        FROM documents
        ORDER BY id ASC
    """)
    doc_rows = cursor.fetchall()

    export_docs = []
    for d in doc_rows:
        cursor.execute("""
            SELECT bab, pasal_number, content, page_start
            FROM articles
            WHERE doc_id = ?
            ORDER BY id ASC
        """, (d["id"],))
        articles_rows = cursor.fetchall()

        export_docs.append({
            "id": d["id"],
            "title": d["title"],
            "short_title": d["short_title"],
            "doc_type": d["doc_type"],
            "filename": d["filename"],
            "articles": [
                {
                    "bab": a["bab"],
                    "pasal_number": a["pasal_number"],
                    "page": a["page_start"],
                    "content": a["content"]
                }
                for a in articles_rows
            ]
        })

    conn.close()

    # Save to data.json
    with open(STATIC_JSON, "w", encoding="utf-8") as f:
        json.dump(export_docs, f, ensure_ascii=False)
    print(f"Exported {len(export_docs)} documents to {STATIC_JSON}")

    # Also update index.html to fetch data.json asynchronously with fallback!
    # Let's inspect index.html to make sure it loads static/data.json
    return export_docs

if __name__ == "__main__":
    export_database_to_json()
