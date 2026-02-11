"""File format parsers — extract text content from uploaded files."""

import csv
import io
import json
from pathlib import PurePosixPath

SUPPORTED_EXTENSIONS = {".txt", ".csv", ".json", ".docx", ".pdf"}


def parse_file(filename: str, content: bytes) -> str:
    """Parse file content based on extension and return extracted text.

    Raises ValueError for unsupported extensions or empty content.
    """
    if not content:
        raise ValueError("File is empty")

    ext = PurePosixPath(filename).suffix.lower()

    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {ext}")

    parsers = {
        ".txt": _parse_txt,
        ".csv": _parse_csv,
        ".json": _parse_json,
        ".docx": _parse_docx,
        ".pdf": _parse_pdf,
    }

    return parsers[ext](content)


def _parse_txt(content: bytes) -> str:
    """Decode UTF-8 bytes to text string."""
    return content.decode("utf-8")


def _parse_csv(content: bytes) -> str:
    """Read CSV content and return rows as formatted text."""
    text = content.decode("utf-8")
    reader = csv.reader(io.StringIO(text))
    rows = [", ".join(row) for row in reader]
    return "\n".join(rows)


def _parse_json(content: bytes) -> str:
    """Parse JSON bytes and return pretty-printed string."""
    text = content.decode("utf-8")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON: {exc}") from exc
    return json.dumps(data, indent=2)


def _parse_docx(content: bytes) -> str:
    """Extract paragraph text from a Word document."""
    from docx import Document  # type: ignore[import-untyped]

    doc = Document(io.BytesIO(content))
    paragraphs = [p.text for p in doc.paragraphs if p.text]
    return "\n".join(paragraphs)


def _parse_pdf(content: bytes) -> str:
    """Extract page text from a PDF document."""
    from PyPDF2 import PdfReader  # type: ignore[import-untyped]

    reader = PdfReader(io.BytesIO(content))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages).strip()
