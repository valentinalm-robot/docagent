import io
import os
import logging
from templates.manual_template import FILE_TYPE_KEYWORDS

logger = logging.getLogger(__name__)

OCR_MODEL = "gemini-flash-lite-latest"
MIN_TEXT_CHARS = 80          # below this, a PDF is treated as image-based
OCR_MAX_PAGES = 15           # cap vision calls per document


def detect_file_type(filename: str) -> str:
    name_lower = filename.lower().replace(" ", "_").replace("-", "_")
    for ftype, keywords in FILE_TYPE_KEYWORDS.items():
        if any(kw in name_lower for kw in keywords):
            return ftype
    return "unknown"


def _gemini_ocr(image_bytes: bytes, hint: str = "") -> str:
    """Transcribe text/specs from an image using Gemini Vision. Returns '' on failure."""
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key:
        return ""
    try:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=key)
        prompt = (
            "Transcribe ALL text, specifications, numeric values, dimensions, weights, "
            "voltages, capacities, part numbers and table data visible in this technical "
            "document image. Preserve labels and units exactly. Output plain text only, "
            "no commentary."
        )
        if hint:
            prompt += f" Context: {hint}."
        resp = client.models.generate_content(
            model=OCR_MODEL,
            contents=[types.Part.from_bytes(data=image_bytes, mime_type="image/png"), prompt],
        )
        return (resp.text or "").strip()
    except Exception as e:
        logger.warning(f"Gemini OCR failed: {e}")
        return ""


def _to_png(image_bytes: bytes) -> bytes:
    """Normalize any image to PNG bytes so Gemini accepts it."""
    from PIL import Image
    im = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()


def _pdf_pages_to_png(file_bytes: bytes, max_pages: int = OCR_MAX_PAGES, zoom: float = 2.0):
    """Rasterize PDF pages to PNG bytes using PyMuPDF."""
    import fitz
    images = []
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    try:
        for i, page in enumerate(doc):
            if i >= max_pages:
                break
            pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
            images.append(pix.tobytes("png"))
    finally:
        doc.close()
    return images


def _looks_garbled(text: str) -> bool:
    """Detect PDFs whose text layer has per-character spacing (e.g. exported
    from Figma/Illustrator/Canva), which makes 'Total weight 50 kg' come out as
    'T o t a l  w e i g h t  5 0  k g' — useless for extraction. Such text has an
    abnormally high ratio of single-character tokens."""
    tokens = text.split()
    if len(tokens) < 20:
        return False
    single = sum(1 for t in tokens if len(t) == 1)
    return single / len(tokens) > 0.4


def extract_text_from_pdf(file_bytes: bytes) -> str:
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(file_bytes))
    texts = []
    for i, page in enumerate(reader.pages):
        t = page.extract_text()
        if t:
            texts.append(f"[Page {i+1}]\n{t}")
    combined = "\n\n".join(texts)

    # OCR fallback when: no text layer (image PDF) OR the text layer is garbled
    # (per-character spacing from a design-tool export).
    if len(combined.strip()) < MIN_TEXT_CHARS or _looks_garbled(combined):
        try:
            images = _pdf_pages_to_png(file_bytes)
            ocr_texts = []
            for idx, img in enumerate(images):
                t = _gemini_ocr(img, hint="datasheet / technical document page")
                if t:
                    ocr_texts.append(f"[Page {idx+1} (OCR)]\n{t}")
            if ocr_texts:
                return "\n\n".join(ocr_texts)
        except Exception as e:
            logger.warning(f"PDF OCR fallback failed: {e}")
    return combined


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
    elif ext in ("xlsx", "xlsm", "xls"):
        return extract_text_from_xlsx(file_bytes)
    elif ext in ("jpg", "jpeg", "png", "gif", "webp", "bmp"):
        # OCR the image with Gemini Vision instead of a static placeholder
        try:
            png = _to_png(file_bytes)
            ocr = _gemini_ocr(png, hint=f"image file {filename}")
            if ocr:
                return f"[IMAGE: {filename}]\n{ocr}"
        except Exception as e:
            logger.warning(f"Image OCR failed for {filename}: {e}")
        return f"[IMAGE FILE: {filename}] No se pudo extraer texto de la imagen."
    elif ext in ("txt", "md", "csv"):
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
