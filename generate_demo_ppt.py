from __future__ import annotations

import os
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt


TITLE_COLOR = RGBColor(11, 44, 94)
ACCENT = RGBColor(0, 102, 204)
TEXT = RGBColor(30, 30, 30)


def add_title_slide(prs: Presentation, title: str, subtitle: str) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = title
    slide.placeholders[1].text = subtitle
    slide.shapes.title.text_frame.paragraphs[0].font.color.rgb = TITLE_COLOR


def add_bullets_slide(prs: Presentation, title: str, bullets: list[str]) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = title
    slide.shapes.title.text_frame.paragraphs[0].font.color.rgb = TITLE_COLOR

    tf = slide.placeholders[1].text_frame
    tf.clear()
    for i, bullet in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = bullet
        p.level = 0
        p.font.size = Pt(22)
        p.font.color.rgb = TEXT


def add_two_col_slide(
    prs: Presentation,
    title: str,
    left_title: str,
    left_bullets: list[str],
    right_title: str,
    right_bullets: list[str],
) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    slide.shapes.title.text = title
    slide.shapes.title.text_frame.paragraphs[0].font.color.rgb = TITLE_COLOR

    left = slide.shapes.add_textbox(Inches(0.6), Inches(1.4), Inches(6.0), Inches(5.6)).text_frame
    left.word_wrap = True
    p = left.paragraphs[0]
    p.text = left_title
    p.font.bold = True
    p.font.size = Pt(24)
    p.font.color.rgb = ACCENT
    for b in left_bullets:
        pb = left.add_paragraph()
        pb.text = f"- {b}"
        pb.font.size = Pt(19)
        pb.font.color.rgb = TEXT

    right = slide.shapes.add_textbox(Inches(6.8), Inches(1.4), Inches(6.2), Inches(5.6)).text_frame
    right.word_wrap = True
    p = right.paragraphs[0]
    p.text = right_title
    p.font.bold = True
    p.font.size = Pt(24)
    p.font.color.rgb = ACCENT
    for b in right_bullets:
        pb = right.add_paragraph()
        pb.text = f"- {b}"
        pb.font.size = Pt(19)
        pb.font.color.rgb = TEXT


def add_image_slide(prs: Presentation, title: str, image_path: str, caption: str) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    slide.shapes.title.text = title
    slide.shapes.title.text_frame.paragraphs[0].font.color.rgb = TITLE_COLOR
    if os.path.exists(image_path):
        slide.shapes.add_picture(image_path, Inches(0.5), Inches(1.2), width=Inches(12.3))
    box = slide.shapes.add_textbox(Inches(0.6), Inches(6.7), Inches(12.0), Inches(0.6)).text_frame
    box.text = caption
    box.paragraphs[0].font.size = Pt(14)
    box.paragraphs[0].font.color.rgb = RGBColor(80, 80, 80)


def build_ppt(output: Path, assets_dir: Path) -> None:
    prs = Presentation()

    add_title_slide(
        prs,
        "AI Hiring Assistant",
        "Multi-Agent Resume Screening System using Python, LangGraph, FastAPI, Streamlit, and ChromaDB",
    )

    add_bullets_slide(
        prs,
        "Problem Statement",
        [
            "Manual resume screening is slow and inconsistent.",
            "Recruiters need structured, explainable candidate evaluation.",
            "Interview panel needs role-specific question suggestions quickly.",
            "Goal: automate first-pass screening with a multi-agent AI workflow.",
        ],
    )

    add_bullets_slide(
        prs,
        "Solution Overview",
        [
            "Input: Resume (PDF/DOCX/TXT) + Job Description",
            "Pipeline: 5 independent agents orchestrated by LangGraph",
            "Output: score, matched/missing skills, decision, and 12 interview questions",
            "Memory: ChromaDB vector store for past candidate similarity context",
        ],
    )

    add_bullets_slide(
        prs,
        "End-to-End Flow",
        [
            "1) Upload resume + JD via Streamlit or FastAPI",
            "2) Resume Parser extracts name, skills, experience, projects",
            "3) JD Matching computes semantic similarity + skill gaps",
            "4) Skill Evaluation computes weighted final score",
            "5) Question Agent generates 4 Easy + 4 Moderate + 4 Advanced",
            "6) Decision Agent returns Shortlist / Hold / Reject and stores memory",
        ],
    )

    add_two_col_slide(
        prs,
        "Multi-Agent Architecture",
        "Agent Pipeline (LangGraph)",
        [
            "Resume Parser Agent",
            "JD Matching Agent",
            "Skill Evaluation Agent",
            "Interview Question Generator Agent",
            "Decision Agent",
        ],
        "Core Tools & Infra",
        [
            "Resume parser: pdfplumber, PyMuPDF, docx2txt",
            "Embeddings: sentence-transformers (HuggingFace)",
            "Memory: ChromaDB vector DB",
            "Backend API: FastAPI + Uvicorn",
            "Frontend: Streamlit",
        ],
    )

    add_bullets_slide(
        prs,
        "Scoring & Decision Logic",
        [
            "Weighted Score = (skills * 0.5) + (experience * 0.3) + (similarity * 0.2)",
            "Decision thresholds:",
            "- > 75  => Shortlist",
            "- 50-75 => Hold",
            "- < 50  => Reject",
        ],
    )

    add_bullets_slide(
        prs,
        "API & Output Contract",
        [
            "POST /upload-resume  -> process resume + JD",
            "GET /results/{id}    -> fetch processed evaluation",
            "Strict output JSON: candidate_name, match_score, decision, matched_skills, missing_skills, strengths, weaknesses, questions",
            "Output is consumed directly by Streamlit UI",
        ],
    )

    add_image_slide(
        prs,
        "Demo UI - Input Screen",
        str(assets_dir / "image-0b5912c4-b7d5-4a68-89ca-4a1020f3a936.png"),
        "Upload resume and paste JD",
    )
    add_image_slide(
        prs,
        "Demo UI - Evaluation Output",
        str(assets_dir / "image-4548d5fa-bf05-4bbd-870d-7adb81887e2a.png"),
        "Score and decision summary",
    )
    add_image_slide(
        prs,
        "Demo UI - Skills & Questions",
        str(assets_dir / "image-0503e4ad-2977-43fa-a172-d46757b42490.png"),
        "Matched/missing skills with generated interview questions",
    )

    add_bullets_slide(
        prs,
        "Future Enhancements",
        [
            "Add ATS integration and recruiter authentication",
            "Introduce LLM-based richer explanations and feedback",
            "Persist all candidate results to relational database",
            "Add evaluation metrics dashboard and bias monitoring",
        ],
    )

    add_bullets_slide(
        prs,
        "Demo Talk Track (2-3 Minutes)",
        [
            "Start with the problem and expected hiring bottlenecks",
            "Show the 5-agent LangGraph flow and why modularity matters",
            "Run one UI example and explain score + decision + 12 questions",
            "Close with scalability: memory reuse, API-first design, and roadmap",
        ],
    )

    output.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output))


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent
    output_path = project_root / "AI_Hiring_Assistant_Demo.pptx"
    assets = Path(
        "/home/misab.k@dc.thinkpalm.info/.cursor/projects/"
        "home-misab-k-dc-thinkpalm-info-Projects-Training-miniproject-resumeapp/assets"
    )
    build_ppt(output_path, assets)
    print(f"Created: {output_path}")
