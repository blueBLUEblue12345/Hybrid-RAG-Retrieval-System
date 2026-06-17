import os
import re
from typing import List
from app.core.config import CHUNK_SIZE, CHUNK_OVERLAP

_FILE_TYPE_MAP = {
    ".pdf": "pdf", ".docx": "docx", ".txt": "txt", ".md": "markdown",
    ".xlsx": "excel", ".pptx": "pptx", ".csv": "csv",
}


def get_file_type(ext: str) -> str:
    return _FILE_TYPE_MAP.get(ext.lower(), "unknown")


def parse_document(file_path: str, file_type: str) -> List[str]:
    parsers = {
        "pdf": _parse_pdf, "docx": _parse_docx, "txt": _parse_txt,
        "markdown": _parse_markdown, "excel": _parse_excel,
        "pptx": _parse_pptx, "csv": _parse_csv,
    }
    parser = parsers.get(file_type)
    if not parser:
        raise ValueError(f"不支持的文件类型: {file_type}")
    content = parser(file_path)
    return _chunk_text(content)


def _parse_pdf(file_path: str) -> str:
    try:
        import fitz
        doc = fitz.open(file_path)
        text = "".join(page.get_text() for page in doc)
        doc.close()
        return text
    except ImportError:
        try:
            from pdfminer.high_level import extract_text
            return extract_text(file_path)
        except ImportError:
            raise ImportError("需要安装 PyMuPDF 或 pdfminer-six 来解析PDF")


def _parse_docx(file_path: str) -> str:
    try:
        from docx import Document
        doc = Document(file_path)
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    except ImportError:
        raise ImportError("需要安装 python-docx 来解析DOCX文件")


def _parse_txt(file_path: str) -> str:
    encodings = ["utf-8", "gbk", "gb2312", "latin-1"]
    for enc in encodings:
        try:
            with open(file_path, "r", encoding=enc) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    raise ValueError("无法解析文本文件编码")


def _parse_markdown(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    content = re.sub(r'#{1,6}\s+', '', content)
    content = re.sub(r'\*\*(.+?)\*\*', r'\1', content)
    content = re.sub(r'\*(.+?)\*', r'\1', content)
    content = re.sub(r'\[(.+?)\]\(.+?\)', r'\1', content)
    content = re.sub(r'`{1,3}.+?`{1,3}', '', content)
    return content


def _parse_excel(file_path: str) -> str:
    try:
        import openpyxl
        wb = openpyxl.load_workbook(file_path, read_only=True, data_only=True)
        text_parts = []
        for sheet in wb.sheetnames:
            ws = wb[sheet]
            text_parts.append(f"工作表: {sheet}")
            for row in ws.iter_rows(values_only=True):
                text_parts.append(" | ".join(str(c) for c in row if c is not None))
        wb.close()
        return "\n".join(text_parts)
    except ImportError:
        raise ImportError("需要安装 openpyxl 来解析Excel文件")


def _parse_pptx(file_path: str) -> str:
    try:
        from pptx import Presentation
        prs = Presentation(file_path)
        text_parts = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if shape.has_text_frame:
                    for para in shape.text_frame.paragraphs:
                        if para.text.strip():
                            text_parts.append(para.text)
        return "\n".join(text_parts)
    except ImportError:
        raise ImportError("需要安装 python-pptx 来解析PPTX文件")


def _parse_csv(file_path: str) -> str:
    import csv
    text_parts = []
    with open(file_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            text_parts.append(" | ".join(row))
    return "\n".join(text_parts)


def _chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    if not text.strip():
        return []

    paragraphs = text.split("\n\n")
    chunks = []
    current_chunk = ""

    for para in paragraphs:
        para = para.strip()
        if not para:
            continue

        if len(current_chunk) + len(para) <= chunk_size:
            current_chunk += ("\n\n" if current_chunk else "") + para
        else:
            if current_chunk:
                chunks.append(current_chunk)
            if len(para) > chunk_size:
                sub_chunks = _split_long_paragraph(para, chunk_size)
                chunks.extend(sub_chunks[:-1])
                current_chunk = sub_chunks[-1]
            else:
                current_chunk = para

    if current_chunk:
        chunks.append(current_chunk)

    if overlap > 0 and len(chunks) > 1:
        overlapped = [chunks[0]]
        for i in range(1, len(chunks)):
            prev = chunks[i - 1]
            overlap_text = prev[-overlap:] if len(prev) > overlap else prev
            overlapped.append(overlap_text + chunks[i])
        chunks = overlapped

    return chunks


def _split_long_paragraph(text: str, chunk_size: int) -> List[str]:
    sentences = re.split(r'([。！？；.!?;]+)', text)
    chunks = []
    current = ""

    for i in range(0, len(sentences), 2):
        sentence = sentences[i]
        punct = sentences[i + 1] if i + 1 < len(sentences) else ""
        segment = sentence + punct

        if len(current) + len(segment) <= chunk_size:
            current += segment
        else:
            if current:
                chunks.append(current)
            current = segment

    if current:
        chunks.append(current)

    return chunks if chunks else [text]
