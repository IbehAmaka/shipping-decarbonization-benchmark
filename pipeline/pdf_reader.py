"""Per-page PDF text extraction with page numbers preserved for citations.

Uses pdfplumber (layout-aware). Every page keeps its 1-based page number so
that any value extracted downstream can cite report + page and the citation
can be verified against the exact page text.

When a report has little or no extractable text (scanned/image PDFs, or broken
font encodings), extract_pages falls back to OCR: it renders the sparse pages
with PyMuPDF and reads them with Tesseract, rebuilding a text layer so the rest
of the pipeline (keyword selection, extraction, citation verification) works
unchanged. OCR is only attempted when needed and degrades gracefully with an
install hint if the OCR libraries/engine aren't present.
"""
from __future__ import annotations

import re
from pathlib import Path


def _extract_text_layer(pdf_path: str | Path) -> list[dict]:
    import pdfplumber

    pages: list[dict] = []
    with pdfplumber.open(str(pdf_path)) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            pages.append({"page": i, "text": text})
    return pages


def _ocr_sparse_pages(pdf_path: str | Path, text_pages: list[dict],
                      min_chars: int, dpi: int = 200) -> list[dict] | None:
    """OCR only the pages whose text layer is sparse. Returns updated pages, or
    None (with a printed hint) if the OCR toolchain isn't available."""
    try:
        import io
        import fitz  # PyMuPDF — pip install pymupdf (renders pages, no poppler needed)
        import pytesseract
        from PIL import Image
    except ImportError as e:
        print(f"  OCR needed but '{getattr(e, 'name', 'a library')}' is missing. "
              f"Install: pip install pymupdf pytesseract pillow")
        return None
    try:
        pytesseract.get_tesseract_version()
    except Exception:
        print("  OCR needed but the Tesseract engine isn't installed / not on PATH. "
              "Windows: install from https://github.com/UB-Mannheim/tesseract/wiki, "
              "then reopen the terminal.")
        return None

    doc = fitz.open(str(pdf_path))
    out, ocred = [], 0
    for i, page in enumerate(doc, start=1):
        existing = text_pages[i - 1]["text"] if i - 1 < len(text_pages) else ""
        if len(existing) >= min_chars:
            out.append({"page": i, "text": existing})
            continue
        pix = page.get_pixmap(dpi=dpi)
        img = Image.open(io.BytesIO(pix.tobytes("png")))
        text = pytesseract.image_to_string(img) or existing
        out.append({"page": i, "text": text})
        ocred += 1
    print(f"  OCR: rebuilt text for {ocred} sparse page(s) at {dpi} DPI.")
    return out


def extract_pages(pdf_path: str | Path, ocr_if_sparse: bool = True,
                  min_avg_chars: int = 200) -> list[dict]:
    """Return [{'page': int (1-based), 'text': str}, ...] for a report PDF.

    If the document's average text per page is below min_avg_chars (i.e. it's
    scanned/image-based or has broken fonts), OCR the sparse pages so downstream
    steps still have text to work with.
    """
    pages = _extract_text_layer(pdf_path)
    if ocr_if_sparse and pages:
        avg = sum(len(p["text"]) for p in pages) / len(pages)
        if avg < min_avg_chars:
            print(f"  text layer is sparse (avg {avg:.0f} chars/page) — attempting OCR…")
            ocr_pages = _ocr_sparse_pages(pdf_path, pages, min_avg_chars)
            if ocr_pages is not None:
                pages = ocr_pages
    return pages


def find_report_pdf(reports_dir: Path, peer: dict) -> Path | None:
    """Match a report file to a peer by filename against the peer's aliases."""
    if not reports_dir.exists():
        return None
    candidates = list(reports_dir.glob("*.pdf"))
    for alias in [peer["id"], *peer.get("aliases", [])]:
        needle = alias.replace(" ", "").replace("-", "").replace(".", "").lower()
        for pdf in candidates:
            stem = pdf.stem.replace(" ", "").replace("-", "").replace(".", "").lower()
            if needle and needle in stem:
                return pdf
    return None


def select_candidate_pages(pages: list[dict], keywords: list[str], top_n: int) -> list[dict]:
    """Rank pages by keyword-hit count and return the top N (keeps page numbers)."""
    scored = []
    for pg in pages:
        low = pg["text"].lower()
        hits = sum(len(re.findall(re.escape(kw.lower()), low)) for kw in keywords)
        if hits:
            scored.append((hits, pg))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [pg for _, pg in scored[:top_n]]


def count_data_points(pages: list[dict]) -> int:
    """Rough count of numeric data points across the report (for D4 density)."""
    number_re = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?(?:\s?(?:%|t|tonnes|TEU|MJ|gCO2|kt|Mt))?", re.I)
    return sum(len(number_re.findall(pg["text"])) for pg in pages)
