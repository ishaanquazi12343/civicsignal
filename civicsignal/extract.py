"""PDF -> pages of text. This is EXTRACTION: it reports what the PDF's text layer contains, nothing more.

Scanned PDFs (images with no text layer) yield empty pages; OCR is not implemented.
"""
import re
from dataclasses import dataclass

from pypdf import PdfReader


@dataclass
class Passage:
    doc: str
    page: int      # 1-based page number in the source PDF
    index: int     # passage number within the page
    text: str

    @property
    def ref(self):
        return f"{self.doc}, p.{self.page}, passage {self.index}"


def clean(t):
    t = t.replace("­", "")
    t = re.sub(r"-\n(?=[a-z])", "", t)       # rejoin words hyphenated at line ends
    t = re.sub(r"[ \t]+", " ", t)
    return t.strip()


def split_passages(page_text, min_chars=40):
    """Split on blank lines; if a page has none, group sentences into ~400 character passages."""
    # Split on blank lines, and before legislative headings such as "SECTION 3." or "Sec. 3." so each section is its own passage.
    chunks = re.split(r"\n\s*\n|(?=\bSECTION\s+\d+\.)|(?=\bSec\.\s+\d+\.)", page_text)
    parts = [clean(p).replace("\n", " ") for p in chunks if p and clean(p)]
    if len(parts) <= 1 and parts and len(parts[0]) > 600:
        sents, parts, cur = re.split(r"(?<=[.!?])\s+", parts[0]), [], ""
        for s in sents:
            if len(cur) + len(s) > 400 and cur:
                parts.append(cur.strip())
                cur = ""
            cur += s + " "
        if cur.strip():
            parts.append(cur.strip())
    return [p for p in parts if len(p) >= min_chars]


def extract_pdf(source, name):
    """source: path or file-like. Returns (passages, warnings)."""
    reader = PdfReader(source)
    passages, warnings = [], []
    for pno, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if not text.strip():
            warnings.append(f"{name} page {pno}: no extractable text (scanned image?)")
            continue
        for i, p in enumerate(split_passages(text), start=1):
            passages.append(Passage(name, pno, i, p))
    return passages, warnings
