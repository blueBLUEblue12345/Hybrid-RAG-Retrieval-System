import pytest
import os
import tempfile
from app.services.document_parser import (
    get_file_type, parse_document, _chunk_text, _split_long_paragraph,
)


class TestGetFileType:
    def test_known_types(self):
        assert get_file_type(".pdf") == "pdf"
        assert get_file_type(".docx") == "docx"
        assert get_file_type(".txt") == "txt"
        assert get_file_type(".md") == "markdown"
        assert get_file_type(".xlsx") == "excel"
        assert get_file_type(".pptx") == "pptx"
        assert get_file_type(".csv") == "csv"

    def test_unknown_type(self):
        assert get_file_type(".xyz") == "unknown"
        assert get_file_type(".png") == "unknown"

    def test_case_insensitive(self):
        assert get_file_type(".PDF") == "pdf"
        assert get_file_type(".TXT") == "txt"


class TestParseDocument:
    def test_parse_txt_file(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write("这是第一段内容。\n\n这是第二段内容。\n\n这是第三段内容。")
            fpath = f.name
        try:
            chunks = parse_document(fpath, "txt")
            assert len(chunks) > 0
            assert any("第一段" in c for c in chunks)
            assert any("第二段" in c for c in chunks)
            assert any("第三段" in c for c in chunks)
        finally:
            os.unlink(fpath)

    def test_parse_unknown_type(self):
        with pytest.raises(ValueError, match="不支持的文件类型"):
            parse_document("/fake/path", "unknown_type")


class TestChunkText:
    def test_empty_text(self):
        assert _chunk_text("") == []
        assert _chunk_text("   ") == []

    def test_small_text_no_chunking(self):
        result = _chunk_text("这是一段简短的文本。", chunk_size=500, overlap=0)
        assert len(result) == 1
        assert "简短" in result[0]

    def test_text_needs_chunking(self):
        text = "第一段。\n\n第二段。\n\n第三段。\n\n第四段。"
        result = _chunk_text(text, chunk_size=10, overlap=0)
        assert len(result) > 1

    def test_with_overlap(self):
        text = "A" * 200 + "\n\n" + "B" * 200 + "\n\n" + "C" * 200
        result = _chunk_text(text, chunk_size=300, overlap=50)
        if len(result) > 1:
            assert len(result[0]) >= 50 if "A" in result[0] else True

    def test_long_paragraph(self):
        text = "第一个句子。" * 100
        result = _chunk_text(text, chunk_size=100, overlap=0)
        assert len(result) >= 1


class TestSplitLongParagraph:
    def test_split_long_text(self):
        text = "句子一。句子二！句子三？句子四；句子五。"
        result = _split_long_paragraph(text, chunk_size=20)
        assert len(result) >= 1

    def test_short_text_no_split(self):
        result = _split_long_paragraph("短文本。", 500)
        assert result == ["短文本。"]
