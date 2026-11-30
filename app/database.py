import sqlite3
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "storage" / "database.sqlite"

def get_connection():
    os.makedirs(DB_PATH.parent, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Documents table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS documents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        short_title TEXT NOT NULL,
        doc_type TEXT NOT NULL,
        number_year TEXT,
        filename TEXT NOT NULL,
        file_path TEXT NOT NULL,
        page_count INTEGER DEFAULT 0,
        pasal_count INTEGER DEFAULT 0,
        description TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Articles table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS articles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        doc_id INTEGER NOT NULL,
        bab TEXT,
        pasal_number TEXT NOT NULL,
        content TEXT NOT NULL,
        page_start INTEGER DEFAULT 1,
        page_end INTEGER DEFAULT 1,
        FOREIGN KEY (doc_id) REFERENCES documents(id) ON DELETE CASCADE
    )
    """)

    # FTS5 Virtual Table for full-text search
    cursor.execute("""
    CREATE VIRTUAL TABLE IF NOT EXISTS articles_fts USING fts5(
        article_id UNINDEXED,
        doc_id UNINDEXED,
        doc_title,
        short_title,
        doc_type,
        bab,
        pasal_number,
        content,
        tokenize = 'unicode61 remove_diacritics 2'
    )
    """)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")
