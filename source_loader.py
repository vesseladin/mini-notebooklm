"""Load, inspect and clean one source, then split it into sections."""
import html
import re
from dataclasses import dataclass
from pathlib import Path

MIN_USABLE_CHARS = 50
MAX_SECTION_CHARS = 2500


class SourceError(Exception):
    """Base class for source problems."""


class SourceMissingError(SourceError):
    """The source file does not exist."""


class SourceEmptyError(SourceError):
    """The source has no usable text."""


@dataclass
class Section:
    id: str
    title: str
    text: str


def load_source(path) -> str:
    """Read a .txt, .md or .html file and return cleaned text."""
    p = Path(path)
    if not p.is_file():
        raise SourceMissingError(f"Source file not found: {p}. Check the path or put the file in data/.")
    suffix = p.suffix.lower()
    if suffix == ".pdf":
        raw = _read_pdf(p)
    else:
        raw = p.read_text(encoding="utf-8", errors="replace")
        if suffix in {".html", ".htm"}:
            raw = _strip_html(raw)
    text = clean_text(raw)
    if len(text.strip()) < MIN_USABLE_CHARS:
        raise SourceEmptyError(
            f"Source {p.name} has no usable text (found {len(text.strip())} characters). "
            "If it is a scanned PDF, run OCR or use a text/markdown version."
        )
    return text


def _read_pdf(p: Path) -> str:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise SourceError("PDF support needs the 'pypdf' package (pip install pypdf), or use a .md/.txt version.") from exc
    reader = PdfReader(str(p))
    return "\n\n".join((page.extract_text() or "") for page in reader.pages)


def _strip_html(raw: str) -> str:
    raw = re.sub(r"(?is)<(script|style|nav|footer).*?</\1>", " ", raw)
    raw = re.sub(r"(?i)</(p|div|h[1-6]|li|tr)>", "\n", raw)
    raw = re.sub(r"(?s)<[^>]+>", " ", raw)
    return html.unescape(raw)


def clean_text(text: str) -> str:
    """Normalise line endings, drop control characters, collapse blank lines."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    text = "\n".join(line.rstrip() for line in text.split("\n"))
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def inspect_source(text: str) -> dict:
    """Basic facts for the README and the demo: size, structure, rough token count."""
    headings = re.findall(r"(?m)^#{1,6}\s+.+$", text)
    return {
        "characters": len(text),
        "words": len(text.split()),
        "approx_tokens": len(text) // 4,
        "headings": len(headings),
    }


def split_sections(text: str) -> list:
    """Split on markdown headings; split oversized sections by paragraph."""
    parts = re.split(r"(?m)^(?=#{1,6}\s)", text)
    raw_sections = []
    for part in parts:
        part = part.strip()
        if not part:
            continue
        first, _, _ = part.partition("\n")
        title = first.lstrip("#").strip() if first.startswith("#") else "Untitled"
        raw_sections.append((title, part))

    sections = []
    for title, body in raw_sections:
        for chunk in _split_long(body):
            sections.append(Section(id=f"S{len(sections) + 1:02d}", title=title, text=chunk))
    return sections


def _split_long(body: str) -> list:
    if len(body) <= MAX_SECTION_CHARS:
        return [body]
    chunks, current = [], ""
    for para in body.split("\n\n"):
        if current and len(current) + len(para) > MAX_SECTION_CHARS:
            chunks.append(current.strip())
            current = ""
        current += para + "\n\n"
    if current.strip():
        chunks.append(current.strip())
    return chunks
