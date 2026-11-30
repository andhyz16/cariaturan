from pathlib import Path
from app.seed_data import UU_17_2019_ARTICLES, PP_122_2015_ARTICLES, UUD_1945_ARTICLES

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "storage" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

def generate_pdf_from_text(title: str, articles: list, filename: str):
    target = UPLOAD_DIR / filename
    
    lines = [title, ""]
    for art in articles:
        lines.append(f"--- {art['bab']} ---")
        lines.append(f"{art['pasal_number']}")
        for subline in art['content'].split("\n"):
            clean_subline = subline.strip().replace("(", "[").replace(")", "]")
            if clean_subline:
                lines.append(clean_subline[:90])
        lines.append("")

    # Simple standard PDF generator
    stream_lines = []
    stream_lines.append("BT /F1 10 Tf 50 760 Td 14 TL")
    for l in lines[:45]: # First page contents
        # Escape parenthesis
        safe = l.replace("\\", "\\\\").replace("(", "[").replace(")", "]")
        stream_lines.append(f"({safe}) '")
    stream_lines.append("ET")
    content_stream = "\n".join(stream_lines)
    stream_len = len(content_stream.encode("latin1", "replace"))

    pdf_text = f"""%PDF-1.4
1 0 obj <</Type /Catalog /Pages 2 0 R>> endobj
2 0 obj <</Type /Pages /Kids [3 0 R] /Count 1>> endobj
3 0 obj <</Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources <</Font <</F1 5 0 R>>>>>> endobj
4 0 obj <</Length {stream_len}>>
stream
{content_stream}
endstream
endobj
5 0 obj <</Type /Font /Subtype /Type1 /BaseFont /Helvetica>> endobj
xref
0 6
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000224 00000 n 
0000000300 00000 n 
trailer <</Size 6 /Root 1 0 R>>
startxref
380
%%EOF"""
    with open(target, "wb") as f:
        f.write(pdf_text.encode("latin1", "replace"))
    print(f"Created: {filename}")

if __name__ == "__main__":
    generate_pdf_from_text("UNDANG-UNDANG NO 17 TAHUN 2019 TENTANG SUMBER DAYA AIR", UU_17_2019_ARTICLES, "UU_Nomor_17_Tahun_2019.pdf")
    generate_pdf_from_text("PERATURAN PEMERINTAH NO 122 TAHUN 2015 TENTANG SPAM", PP_122_2015_ARTICLES, "PP_Nomor_122_Tahun_2015.pdf")
    generate_pdf_from_text("UNDANG-UNDANG DASAR NEGARA REPUBLIK INDONESIA TAHUN 1945", UUD_1945_ARTICLES, "UUD_1945.pdf")
