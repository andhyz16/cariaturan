import re
from pathlib import Path
from typing import List, Dict, Any, Tuple
import pypdf

def extract_text_from_pdf(pdf_path: str) -> List[Tuple[int, str]]:
    """
    Extracts text page-by-page from a PDF file.
    Returns a list of tuples: (page_number, text) where page_number is 1-indexed.
    """
    reader = pypdf.PdfReader(pdf_path)
    pages = []
    for idx, page in enumerate(reader.pages):
        try:
            text = page.extract_text() or ""
            pages.append((idx + 1, text))
        except Exception as e:
            pages.append((idx + 1, f""))
    return pages

def detect_metadata_from_text(all_text: str, filename: str) -> Dict[str, Any]:
    """
    Detects Document Type, Number, Year, Title, and Short Title from first few pages or filename.
    """
    first_pages_text = all_text[:4000]

    # Type detection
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

    # Number and Year detection
    num_year_match = re.search(r"NOMOR\s+([0-9A-Za-z\/\.\-]+)\s+TAHUN\s+(\d{4})", first_pages_text, re.IGNORECASE)
    if num_year_match:
        nomor = num_year_match.group(1).strip()
        tahun = num_year_match.group(2).strip()
        number_year = f"{nomor}/{tahun}"
        short_title = f"{doc_type} No. {nomor}/{tahun}"
    else:
        # Fallback to filename
        clean_name = Path(filename).stem
        number_year = ""
        short_title = clean_name.replace("_", " ").title()

    # Topic / Title detection ("TENTANG ...")
    tentang_match = re.search(r"TENTANG\s+([\s\S]+?)(?=(DENGAN\s+RAHMAT|MENIMBANG|MEMUTUSKAN|BAB\s+I|\n\n\n))", first_pages_text, re.IGNORECASE)
    if tentang_match:
        raw_topic = tentang_match.group(1).strip()
        # Clean up line breaks and multiple spaces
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

def parse_articles_from_pages(pages: List[Tuple[int, str]]) -> List[Dict[str, Any]]:
    """
    Parses law pages into structured Pasal (Articles).
    Identifies: bab, pasal_number, content, page_start, page_end.
    """
    articles = []
    current_bab = "KETENTUAN UMUM"
    current_pasal = None
    current_content = []
    pasal_page_start = 1

    # Regex for BAB (e.g. BAB I, BAB II KETENTUAN UMUM)
    bab_regex = re.compile(r"^(BAB\s+[IVXLCDM\d]+[^\n]*)", re.IGNORECASE | re.MULTILINE)
    # Regex for Pasal header (e.g. Pasal 1, Pasal 2A)
    pasal_header_regex = re.compile(r"^Pasal\s+(\d+[A-Za-z]?)\b", re.IGNORECASE)

    for page_num, text in pages:
        lines = text.split("\n")
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            
            # Detect BAB
            bab_match = bab_regex.match(line)
            if bab_match:
                # Often the bab title is on the next line (e.g. BAB I \n KETENTUAN UMUM)
                bab_title = bab_match.group(1).strip()
                if i + 1 < len(lines) and lines[i+1].isupper() and len(lines[i+1].strip()) < 80:
                    bab_title += " - " + lines[i+1].strip()
                    i += 1
                current_bab = bab_title
                i += 1
                continue

            # Detect Pasal
            pasal_match = pasal_header_regex.match(line)
            if pasal_match:
                # Save previous pasal if any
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
                
                current_pasal = f"Pasal {pasal_match.group(1)}"
                pasal_page_start = page_num
                
                # The rest of this line might contain content (e.g. "Pasal 1 Dalam Undang-Undang ini...")
                remainder = line[pasal_match.end():].strip()
                current_content = [remainder] if remainder else []
                i += 1
                continue

            if current_pasal is not None:
                # Stop if we hit explanation boundary (e.g. PENJELASAN ATAS UNDANG-UNDANG)
                if "PENJELASAN ATAS" in line.upper():
                    pasal_text = "\n".join(current_content).strip()
                    if pasal_text:
                        articles.append({
                            "bab": current_bab,
                            "pasal_number": current_pasal,
                            "content": pasal_text,
                            "page_start": pasal_page_start,
                            "page_end": page_num
                        })
                    current_pasal = "PENJELASAN"
                    current_bab = "PENJELASAN"
                    current_content = [line]
                else:
                    current_content.append(line)
            
            i += 1

    # Don't forget to add the last pasal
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

    # Fallback: if no articles were found with 'Pasal' regex (e.g. general doc/circular),
    # chunk by pages so text can still be searched cleanly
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
