import io
import logging
from templates.manual_template import FILE_TYPE_KEYWORDS

logger = logging.getLogger(__name__)

def detect_file_type(filename: str) -> str:
    name_lower = filename.lower().replace(" ","_").replace("-","_")
    for ftype, keywords in FILE_TYPE_KEYWORDS.items():
        if any(kw in name_lower for kw in keywords):
            return ftype
    return "unknown"

def extract_text_from_pdf(file_bytes: bytes) -> str:
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(file_bytes))
    texts = []
    for i, page in enumerate(reader.pages):
        t = page.extract_text()
        if t:
            texts.append(f"[Page {i+1}]\n{t}")
    return "\n\n".join(texts)

def extract_text_from_xlsx(file_bytes: bytes) -> str:
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(file_bytes), read_only=True, data_only=True)
    texts = []
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        sheet_text = [f"## Sheet: {sheet_name}"]
        for row in ws.iter_rows(values_only=True):
            row_vals = [str(c).strip() if c is not None else "" for c in row]
            if any(v for v in row_vals):
                sheet_text.append("\t".join(row_vals))
        texts.append("\n".join(sheet_text))
    return "\n\n".join(texts)

def extract_text(file_bytes: bytes, filename: str) -> str:
    ext = filename.lower().split(".")[-1]
    if ext == "pdf":
        return extract_text_from_pdf(file_bytes)
    elif ext in ("xlsx","xlsm","xls"):
        return extract_text_from_xlsx(file_bytes)
    elif ext in ("jpg","jpeg","png","gif","webp","bmp"):
        return f"[IMAGE FILE: {filename}] Visual document — electronic diagram or photo. Extract relevant technical specifications visible in this image."
    elif ext in ("txt","md","csv"):
        return file_bytes.decode("utf-8", errors="replace")
    else:
        return f"[Unsupported file type: {ext}]"

def chunk_text(text: str, chunk_size: int = 600, overlap: int = 100) -> list:
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i:i + chunk_size])
        if chunk.strip():
            chunks.append(chunk)
        i += chunk_size - overlap
    return chunks
