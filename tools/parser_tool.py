from __future__ import annotations

import io
import json
import re
from pathlib import Path
from typing import Any

import docx2txt
import fitz
import pdfplumber


KNOWN_SKILLS = {
    "python",
    "java",
    "c++",
    "javascript",
    "typescript",
    "sql",
    "fastapi",
    "django",
    "flask",
    "streamlit",
    "langchain",
    "langgraph",
    "pytorch",
    "tensorflow",
    "docker",
    "kubernetes",
    "aws",
    "gcp",
    "azure",
    "git",
    "faiss",
    "chromadb",
    "nlp",
    "machine learning",
    "deep learning",
    "rest",
    "api",
}


def parse_resume_file(file_name: str, file_bytes: bytes) -> dict[str, Any]:
    """
    Parse PDF/DOCX/TXT resume and return structured JSON.
    """
    ext = Path(file_name).suffix.lower()
    if ext == ".pdf":
        text = _extract_pdf_text(file_bytes)
    elif ext in {".docx", ".doc"}:
        text = _extract_docx_text(file_bytes)
    elif ext in {".txt", ".md"}:
        text = file_bytes.decode("utf-8", errors="ignore")
    else:
        raise ValueError("Unsupported resume format. Use PDF, DOCX, DOC, or TXT.")

    return extract_resume_fields(text)


def extract_resume_fields(text: str) -> dict[str, Any]:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    lower_text = text.lower()

    name = _extract_name(lines)
    skills = sorted({skill for skill in KNOWN_SKILLS if skill in lower_text})
    experience_years = _extract_experience_years(lower_text)
    projects = _extract_projects(lines)

    return {
        "name": name,
        "skills": skills,
        "experience": {"years": experience_years},
        "projects": projects,
        "raw_text": text,
    }


def resume_parser_tool(file_name: str, file_bytes: bytes) -> str:
    """
    Tool wrapper returning JSON string for consistent agent I/O.
    """
    parsed = parse_resume_file(file_name, file_bytes)
    return json.dumps(parsed)


def _extract_pdf_text(file_bytes: bytes) -> str:
    text_chunks: list[str] = []
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                text_chunks.append(page_text)
    except Exception:
        # Fallback parser for difficult PDFs.
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        for page in doc:
            text_chunks.append(page.get_text("text"))
        doc.close()
    return "\n".join(text_chunks)


def _extract_docx_text(file_bytes: bytes) -> str:
    # docx2txt expects a path; write to a temporary file-like path.
    temp_path = Path("temp_resume_upload.docx")
    temp_path.write_bytes(file_bytes)
    try:
        return docx2txt.process(str(temp_path)) or ""
    finally:
        if temp_path.exists():
            temp_path.unlink()


def _extract_name(lines: list[str]) -> str:
    if not lines:
        return "Unknown Candidate"
    first_line = lines[0]
    if "@" in first_line or len(first_line.split()) > 5:
        # Likely contact details; look at next lines.
        for ln in lines[1:5]:
            if len(ln.split()) <= 4 and "@" not in ln and not re.search(r"\d", ln):
                return ln
    return first_line


def _extract_experience_years(lower_text: str) -> float:
    patterns = [
        r"(\d+(?:\.\d+)?)\+?\s+years",
        r"experience\s*[:\-]?\s*(\d+(?:\.\d+)?)",
    ]
    for pattern in patterns:
        match = re.search(pattern, lower_text)
        if match:
            return float(match.group(1))
    return 0.0


def _extract_projects(lines: list[str]) -> list[str]:
    projects: list[str] = []
    capture = False
    for ln in lines:
        ll = ln.lower()
        if "project" in ll:
            capture = True
            continue
        if capture:
            if any(section in ll for section in ["experience", "education", "skills"]):
                break
            projects.append(ln)
            if len(projects) >= 5:
                break
    return projects
