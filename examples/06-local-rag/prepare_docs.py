"""只处理自己的小样本。输出到新文件，便于先检查再上传。"""
import argparse
from pathlib import Path


def sections(path):
    suffix = path.suffix.lower()
    if suffix == ".docx":
        from docx import Document
        doc = Document(path)
        yield "正文", "\n".join(p.text for p in doc.paragraphs)
        for i, table in enumerate(doc.tables, 1):
            yield f"表 {i}", "\n".join(" | ".join(c.text for c in r.cells) for r in table.rows)
    elif suffix == ".xlsx":
        from openpyxl import load_workbook
        book = load_workbook(path, read_only=True, data_only=True)
        try:
            for sheet in book:
                if sheet.sheet_state == "visible":
                    yield sheet.title, "\n".join(" | ".join("" if c is None else str(c) for c in row)
                                                for row in sheet.values)
        finally:
            book.close()
    elif suffix == ".pptx":
        from pptx import Presentation
        for i, slide in enumerate(Presentation(path).slides, 1):
            yield f"幻灯片 {i}", "\n".join(s.text for s in slide.shapes if s.has_text_frame)
    elif suffix == ".pdf":
        from pypdf import PdfReader
        for i, page in enumerate(PdfReader(path).pages, 1):
            yield f"第 {i} 页", page.extract_text() or ""
    else:
        raise ValueError("仅支持 PDF、DOCX、XLSX、PPTX")


def convert(path, docling=False):
    if docling:
        from docling.document_converter import DocumentConverter
        rows = [("转换结果", DocumentConverter().convert(path).document.export_to_markdown())]
    else:
        rows = sections(path)
    blocks = []
    for name, body in rows:
        if body.strip():
            blocks.append(f"## {path.name} · {name}\n\n{body.strip()}")
        elif path.suffix.lower() == ".pdf":
            raise ValueError(f"{name} 没有文本，请检查空白页或扫描页")
    if not blocks:
        raise ValueError("没有可用文本")
    target = path.with_name(path.name + ".md")
    with target.open("x", encoding="utf-8") as out:
        out.write("\n\n".join(blocks) + "\n")
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--docling", action="store_true", help="可选，首次可能下载权重")
    args = parser.parse_args()
    print(convert(args.file.resolve(strict=True), args.docling))
