"""Extract plain text from uploaded TXT, PDF, and DOCX files."""

import io
import re
import zipfile
import xml.etree.ElementTree as ET


def extract_text(filename, data):
    """Return extracted text, or raise ValueError with a clear message."""
    name = (filename or "").lower()
    if name.endswith(".txt"):
        return data.decode("utf-8", errors="ignore").strip()
    if name.endswith(".pdf"):
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(data))
        pages = [(page.extract_text() or "") for page in reader.pages]
        return "\n".join(pages).strip()
    if name.endswith(".docx"):
        # DOCX is a zip of XML; read paragraph text with the stdlib.
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            xml = archive.read("word/document.xml")
        root = ET.fromstring(xml)
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        paragraphs = []
        for para in root.findall(".//w:p", ns):
            text = "".join(node.text or "" for node in para.findall(".//w:t", ns))
            if text.strip():
                paragraphs.append(text)
        return "\n".join(paragraphs).strip()
    raise ValueError("Please upload a .txt, .pdf, or .docx file.")
