import re
from pathlib import Path
from typing import List, Dict, Any, Tuple
import pypdf

def extract_text_from_pdf(pdf_path: str) -> List[Tuple[int, str]]:
    reader = pypdf.PdfReader(pdf_path)
    pages = []
    for idx, page in enumerate(reader.pages):
        try:
            text = page.extract_text() or ""
            pages.append((idx + 1, text))
        except Exception:
            pages.append((idx + 1, ""))
    return pages

def detect_metadata_from_text(all_text: str, filename: str) -> Dict[str, Any]:
    first_pages_text = all_text[:4000]

    doc_type = "Lainnya"
    if re.search(r"UNDANG-UNDANG\s+REPUBLIK\s+INDONESIA\s+NOMOR", first_pages_text, re.IGNORECASE) or \
       re.search(r"\bUU\b", filename, re.IGNORECASE):
        doc_type = "UU"
    elif re.search(r"PERATURAN\s+PEMERINTAH\s+REPUBLIK\s+INDONESIA\s+NOMOR", first_pages_text, re.IGNORECASE) or \
         re.search(r"\bPP\b", filename, re.IGNORECASE):
        doc_type = "PP"
    elif re.search(r"PERATURAN\s+PRESIDEN\s+REPUBLIK\s+INDONESIA\s+NOMOR", first_pages_text, re.IGNORECASE) or \
         re.search(r"\bPERPRES\b", filename, re.IGNORECASE):
        doc_type = "Perpres"
    elif re.search(r"PERATURAN\s+MENTERI", first_pages_text, re.IGNORECASE) or \
         re.search(r"\bPERMEN\b", filename, re.IGNORECASE):
        doc_type = "Permen"
    elif re.search(r"PERATURAN\s+DAERAH", first_pages_text, re.IGNORECASE) or \
         re.search(r"\bPERDA\b", filename, re.IGNORECASE):
        doc_type = "Perda"

    num_year_match = re.search(r"NOMOR\s+([0-9A-Za-z\/\.\-]+)\s+TAHUN\s+(\d{4})", first_pages_text, re.IGNORECASE)
    if num_year_match:
        nomor = num_year_match.group(1).strip()
        tahun = num_year_match.group(2).strip()
        number_year = f"{nomor}/{tahun}"
        short_title = f"{doc_type} No. {nomor}/{tahun}"
    else:
        clean_name = Path(filename).stem
        number_year = ""
        short_title = clean_name.replace("_", " ").title()

    tentang_match = re.search(r"TENTANG\s+([\s\S]+?)(?=(DENGAN\s+RAHMAT|MENIMBANG|MEMUTUSKAN|BAB\s+I|\n\n\n))", first_pages_text, re.IGNORECASE)
    if tentang_match:
        raw_topic = tentang_match.group(1).strip()
        topic = " ".join(raw_topic.split()).title()
        if number_year:
            title = f"{doc_type} No. {number_year} tentang {topic}"
        else:
            title = f"{doc_type} tentang {topic}"
    else:
        title = short_title

    return {
        "title": title,
        "short_title": short_title,
        "doc_type": doc_type,
        "number_year": number_year,
    }

def clean_pasal_number(raw_num: str) -> str:
    """Cleans OCR artifacts like '1 1' -> '11', '2O' -> '20'"""
    cleaned = raw_num.replace(" ", "")
    # replace letter O with 0 if surrounded by digits
    cleaned = re.sub(r'(\d)O', r'\g<1>0', cleaned)
    cleaned = re.sub(r'O(\d)', r'0\g<1>', cleaned)
    if cleaned.endswith("O") and len(cleaned) > 1 and cleaned[:-1].isdigit():
        cleaned = cleaned[:-1] + "0"
    return cleaned

def parse_articles_from_pages(pages: List[Tuple[int, str]]) -> List[Dict[str, Any]]:
    articles = []
    current_bab = "KETENTUAN UMUM"
    current_pasal = None
    current_content = []
    pasal_page_start = 1
    
    seen_memutuskan = False
    is_penjelasan = False

    # Regex patterns
    bab_regex = re.compile(r"^\s*(BAB\s+[IVXLCDM\d]+[^\n]*)", re.IGNORECASE)
    pasal_alone_regex = re.compile(r"^\s*Pasal\s+([0-9O]+(?:\s+[0-9O]+)*[A-Za-z]?)\s*$", re.IGNORECASE)
    pasal_inline_regex = re.compile(
        r"^\s*Pasal\s+([0-9O]+(?:\s+[0-9O]+)*[A-Za-z]?)\s+(Dalam\s+(?:Undang|Peraturan)|\([0-9]+\)|(?:Setiap|Pemerintah|Pelaku|Menteri|Gubernur|Bupati|Pengelolaan|Pengaturan|Ruang|Sumber|[A-Z][a-z]+)\s+)", 
        re.IGNORECASE
    )

    for page_num, text in pages:
        lines = text.split("\n")
        i = 0
        while i < len(lines):
            raw_line = lines[i]
            line = raw_line.strip()
            
            # Detect MEMUTUSKAN: Articles of the law strictly start after MEMUTUSKAN
            if "MEMUTUSKAN" in line.upper():
                seen_memutuskan = True
                i += 1
                continue

            # Detect transition to PENJELASAN
            if "PENJELASAN ATAS" in line.upper() or line.upper().startswith("PENJELASAN"):
                if len(line) < 120:
                    is_penjelasan = True
                    current_bab = "PENJELASAN"

            # If before MEMUTUSKAN, skip looking for articles (avoids "Mengingat Pasal 5 UUD", etc.)
            if not seen_memutuskan and not is_penjelasan:
                i += 1
                continue

            # Detect BAB
            bab_match = bab_regex.match(line)
            if bab_match and not is_penjelasan:
                bab_title = bab_match.group(1).strip()
                if i + 1 < len(lines) and lines[i+1].isupper() and len(lines[i+1].strip()) < 80:
                    bab_title += " - " + lines[i+1].strip()
                    i += 1
                current_bab = bab_title
                i += 1
                continue

            # Check if this line is a true Pasal header
            m_alone = pasal_alone_regex.match(line)
            m_inline = pasal_inline_regex.match(line) if not m_alone else None

            is_valid = False
            raw_num = None
            remainder = ""

            if m_alone:
                raw_num = m_alone.group(1)
                is_valid = True
            elif m_inline:
                # Disqualify if it's a cross-reference line (e.g. "Pasal 2 ayat (2) sebagaimana...")
                prev_line = lines[i-1].strip().lower() if i > 0 else ""
                if not any(prev_line.endswith(w) for w in (",", "dan", "atau", "dalam", "pada", "sebagaimana", "dimaksud")):
                    raw_num = m_inline.group(1)
                    remainder = line[m_inline.end(1):].strip()
                    # Check it's not starting with comma or citation
                    if not remainder.startswith(",") and not remainder.lower().startswith("ayat") and not remainder.lower().startswith("huruf"):
                        is_valid = True

            if is_valid and raw_num:
                cleaned_num = clean_pasal_number(raw_num)
                
                # Save previous pasal
                if current_pasal is not None:
                    pasal_text = "\n".join(current_content).strip()
                    if pasal_text:
                        articles.append({
                            "bab": current_bab,
                            "pasal_number": current_pasal,
                            "content": pasal_text,
                            "page_start": pasal_page_start,
                            "page_end": page_num
                        })
                
                prefix = "Penjelasan " if is_penjelasan else ""
                current_pasal = f"{prefix}Pasal {cleaned_num}"
                pasal_page_start = page_num
                current_content = [remainder] if remainder else []
                i += 1
                continue

            if current_pasal is not None:
                current_content.append(line)
            
            i += 1

    # Save last pasal
    if current_pasal is not None and current_content:
        pasal_text = "\n".join(current_content).strip()
        if pasal_text:
            articles.append({
                "bab": current_bab,
                "pasal_number": current_pasal,
                "content": pasal_text,
                "page_start": pasal_page_start,
                "page_end": pages[-1][0] if pages else pasal_page_start
            })

    # Fallback if no structured articles found (e.g. non-statutory circular)
    if not articles:
        for page_num, text in pages:
            clean_text = text.strip()
            if clean_text:
                articles.append({
                    "bab": f"Halaman {page_num}",
                    "pasal_number": f"Hal. {page_num}",
                    "content": clean_text,
                    "page_start": page_num,
                    "page_end": page_num
                })

    return articles
