"""Tests for file parser module (T1.1–T1.10)."""

import io
import json

import pytest


class TestParseTxt:
    """T1.1: parse_file dispatches to txt parser."""

    def test_extracts_text_content_from_bytes(self):
        from scripts.core.knowledge.file_parser import parse_file

        content = b"Hello world\nSecond line"
        result = parse_file("document.txt", content)

        assert result == "Hello world\nSecond line"


class TestParseCsv:
    """T1.2: parse_file dispatches to csv parser."""

    def test_extracts_rows_as_formatted_text(self):
        from scripts.core.knowledge.file_parser import parse_file

        content = b"name,age\nAlice,30\nBob,25"
        result = parse_file("data.csv", content)

        assert "name" in result
        assert "age" in result
        assert "Alice" in result
        assert "30" in result
        assert "Bob" in result
        assert "25" in result


class TestParseJson:
    """T1.3: parse_file dispatches to json parser."""

    def test_returns_pretty_printed_json_string(self):
        from scripts.core.knowledge.file_parser import parse_file

        content = b'{"key": "value", "count": 42}'
        result = parse_file("config.json", content)

        assert "key" in result
        assert "value" in result
        assert "count" in result
        assert "42" in result
        # Output should be valid JSON
        parsed = json.loads(result)
        assert parsed["key"] == "value"
        assert parsed["count"] == 42


class TestParseDocx:
    """T1.4: parse_file dispatches to docx parser."""

    def test_extracts_paragraph_text(self):
        from docx import Document
        from scripts.core.knowledge.file_parser import parse_file

        doc = Document()
        doc.add_paragraph("First paragraph")
        doc.add_paragraph("Second paragraph")

        buf = io.BytesIO()
        doc.save(buf)
        content = buf.getvalue()

        result = parse_file("report.docx", content)

        assert "First paragraph" in result
        assert "Second paragraph" in result


class TestParsePdf:
    """T1.5: parse_file dispatches to pdf parser."""

    def test_extracts_page_text(self):
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        from scripts.core.knowledge.file_parser import parse_file

        buf = io.BytesIO()
        c = canvas.Canvas(buf, pagesize=A4)
        c.drawString(72, 720, "Test PDF content")
        c.save()
        content = buf.getvalue()

        result = parse_file("manual.pdf", content)

        assert "Test PDF content" in result


class TestParseFileUnsupported:
    """T1.6: parse_file raises ValueError for unsupported extension."""

    def test_raises_value_error_for_unsupported_extension(self):
        from scripts.core.knowledge.file_parser import parse_file

        with pytest.raises(ValueError, match="Unsupported file type"):
            parse_file("malware.exe", b"some content")


class TestParseFileEmpty:
    """T1.7: parse_file raises ValueError for empty content."""

    def test_raises_value_error_for_empty_content(self):
        from scripts.core.knowledge.file_parser import parse_file

        with pytest.raises(ValueError, match="(?i)empty"):
            parse_file("empty.txt", b"")


class TestParseFileCaseInsensitive:
    """T1.8: parse_file handles extensions case-insensitively."""

    def test_handles_uppercase_extension(self):
        from scripts.core.knowledge.file_parser import parse_file

        result = parse_file("DOCUMENT.TXT", b"Hello")

        assert result == "Hello"


class TestParseCsvNoHeader:
    """T1.9: parse_csv handles CSV with no header row."""

    def test_parses_csv_without_header(self):
        from scripts.core.knowledge.file_parser import parse_file

        content = b"Alice,30\nBob,25"
        result = parse_file("data.csv", content)

        assert "Alice" in result
        assert "30" in result
        assert "Bob" in result
        assert "25" in result


class TestParseJsonInvalid:
    """T1.10: parse_json raises ValueError for invalid JSON."""

    def test_raises_value_error_for_invalid_json(self):
        from scripts.core.knowledge.file_parser import parse_file

        with pytest.raises(ValueError, match="(?i)json"):
            parse_file("bad.json", b"{invalid json}")
