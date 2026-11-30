import re
import html
from typing import List, Dict, Any, Optional
from app.database import get_connection

def clean_fts_query(query: str) -> str:
    """
    Cleans raw user query and turns it into safe and effective FTS5 query syntax.
    Example: 'izin air minum' -> 'izin* AND air* AND minum*'
    """
    # Remove special SQLite FTS syntax characters
    cleaned = re.sub(r'[\"\*\(\)\:\^\-\+]', ' ', query)
    tokens = [t.strip() for t in cleaned.split() if len(t.strip()) > 0]
    if not tokens:
        return ""
    
    # Prefix match for each term for instant as-you-type feel
    formatted_tokens = [f'"{token}"*' for token in tokens]
    return " AND ".join(formatted_tokens)

def highlight_matches(text: str, query_tokens: List[str]) -> str:
    """
    Highlights matching keywords in text with HTML mark tags safely.
    """
    if not query_tokens:
        return html.escape(text)

    # Escape raw text first
    safe_text = html.escape(text)
    
    # Sort tokens by length descending so longer phrases match first
    sorted_tokens = sorted(set(query_tokens), key=len, reverse=True)
    pattern = "|".join([re.escape(html.escape(t)) for t in sorted_tokens if len(t) > 1])
    
    if not pattern:
        return safe_text

    def replace_func(m):
        return f'<mark class="bg-amber-200 text-amber-950 font-semibold px-1 rounded shadow-sm">{m.group(0)}</mark>'

    return re.sub(f"({pattern})", replace_func, safe_text, flags=re.IGNORECASE)

def create_snippet(text: str, query_tokens: List[str], max_chars: int = 240) -> str:
    """
    Creates a smart snippet surrounding the best match.
    """
    if not query_tokens:
        snippet = text[:max_chars].strip()
        return snippet + "..." if len(text) > max_chars else snippet

    # Find the earliest occurrence of any token
    pattern = "|".join([re.escape(t) for t in query_tokens if len(t) > 1])
    if not pattern:
        snippet = text[:max_chars].strip()
        return snippet + "..." if len(text) > max_chars else snippet

    match = re.search(pattern, text, re.IGNORECASE)
    if not match:
        snippet = text[:max_chars].strip()
        return snippet + "..." if len(text) > max_chars else snippet

    match_start = match.start()
    half = max_chars // 2
    start = max(0, match_start - half)
    end = min(len(text), start + max_chars)

    # Adjust start to space if possible
    if start > 0:
        prev_space = text.rfind(" ", 0, start)
        if prev_space != -1 and prev_space > start - 20:
            start = prev_space + 1

    # Adjust end to space if possible
    if end < len(text):
        next_space = text.find(" ", end)
        if next_space != -1 and next_space < end + 20:
            end = next_space

    prefix = "..." if start > 0 else ""
    suffix = "..." if end < len(text) else ""

    raw_snippet = prefix + text[start:end].strip() + suffix
    return highlight_matches(raw_snippet, query_tokens)

def search_articles(
    query: str, 
    doc_type: Optional[str] = None, 
    doc_id: Optional[int] = None,
    limit: int = 50,
    offset: int = 0
) -> Dict[str, Any]:
    """
    Searches articles table via FTS5 index.
    Supports filtering by doc_type and doc_id.
    """
    query = (query or "").strip()
    conn = get_connection()
    cursor = conn.cursor()

    tokens = [t.lower() for t in re.sub(r'[^a-zA-Z0-9\s]', ' ', query).split() if len(t) > 0]
    
    if not query:
        # If no query, return recent or first articles
        where_clauses = []
        params = []
        if doc_type and doc_type != "Semua":
            where_clauses.append("d.doc_type = ?")
            params.append(doc_type)
        if doc_id:
            where_clauses.append("d.id = ?")
            params.append(doc_id)

        where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

        sql = f"""
            SELECT 
                a.id, a.doc_id, a.bab, a.pasal_number, a.content, 
                a.page_start, a.page_end,
                d.title AS doc_title, d.short_title, d.doc_type, d.number_year, d.filename
            FROM articles a
            JOIN documents d ON a.doc_id = d.id
            {where_sql}
            ORDER BY a.doc_id ASC, a.id ASC
            LIMIT ? OFFSET ?
        """
        params.extend([limit, offset])
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        
        # Count total
        count_sql = f"""
            SELECT COUNT(*) FROM articles a
            JOIN documents d ON a.doc_id = d.id
            {where_sql}
        """
        cursor.execute(count_sql, params[:-2])
        total_count = cursor.fetchone()[0]

        results = []
        for r in rows:
            results.append({
                "id": r["id"],
                "doc_id": r["doc_id"],
                "bab": r["bab"],
                "pasal_number": r["pasal_number"],
                "full_content": r["content"],
                "snippet": html.escape(r["content"][:200] + ("..." if len(r["content"]) > 200 else "")),
                "page_start": r["page_start"],
                "page_end": r["page_end"],
                "doc_title": r["doc_title"],
                "short_title": r["short_title"],
                "doc_type": r["doc_type"],
                "number_year": r["number_year"],
                "filename": r["filename"]
            })

        conn.close()
        return {"total": total_count, "results": results, "query": query}

    # FTS query execution
    fts_query_str = clean_fts_query(query)
    if not fts_query_str:
        conn.close()
        return {"total": 0, "results": [], "query": query}

    where_clauses = ["articles_fts MATCH ?"]
    params = [fts_query_str]

    if doc_type and doc_type != "Semua":
        where_clauses.append("d.doc_type = ?")
        params.append(doc_type)
    if doc_id:
        where_clauses.append("d.id = ?")
        params.append(doc_id)

    where_sql = "WHERE " + " AND ".join(where_clauses)

    sql = f"""
        SELECT 
            a.id, a.doc_id, a.bab, a.pasal_number, a.content, 
            a.page_start, a.page_end,
            d.title AS doc_title, d.short_title, d.doc_type, d.number_year, d.filename,
            bm25(articles_fts) AS rank
        FROM articles_fts fts
        JOIN articles a ON fts.article_id = a.id
        JOIN documents d ON a.doc_id = d.id
        {where_sql}
        ORDER BY rank
        LIMIT ? OFFSET ?
    """
    params.extend([limit, offset])
    
    try:
        cursor.execute(sql, params)
        rows = cursor.fetchall()

        # Count total matches
        count_sql = f"""
            SELECT COUNT(*) 
            FROM articles_fts fts
            JOIN articles a ON fts.article_id = a.id
            JOIN documents d ON a.doc_id = d.id
            {where_sql}
        """
        cursor.execute(count_sql, params[:-2])
        total_count = cursor.fetchone()[0]

    except Exception as e:
        # If FTS syntax error occurs, fallback to simple LIKE
        like_term = f"%{query}%"
        fallback_sql = f"""
            SELECT 
                a.id, a.doc_id, a.bab, a.pasal_number, a.content, 
                a.page_start, a.page_end,
                d.title AS doc_title, d.short_title, d.doc_type, d.number_year, d.filename,
                0 AS rank
            FROM articles a
            JOIN documents d ON a.doc_id = d.id
            WHERE (a.content LIKE ? OR a.pasal_number LIKE ? OR a.bab LIKE ? OR d.title LIKE ?)
            LIMIT ? OFFSET ?
        """
        cursor.execute(fallback_sql, (like_term, like_term, like_term, like_term, limit, offset))
        rows = cursor.fetchall()
        total_count = len(rows)

    results = []
    for r in rows:
        content = r["content"]
        snippet = create_snippet(content, tokens, max_chars=260)
        highlighted_full = highlight_matches(content, tokens)

        results.append({
            "id": r["id"],
            "doc_id": r["doc_id"],
            "bab": r["bab"],
            "pasal_number": r["pasal_number"],
            "full_content": content,
            "highlighted_content": highlighted_full,
            "snippet": snippet,
            "page_start": r["page_start"],
            "page_end": r["page_end"],
            "doc_title": r["doc_title"],
            "short_title": r["short_title"],
            "doc_type": r["doc_type"],
            "number_year": r["number_year"],
            "filename": r["filename"]
        })

    conn.close()
    return {"total": total_count, "results": results, "query": query}
