from __future__ import annotations

import json
import re
from typing import Any

from graph.state import HiringState
from tools.embedding_tool import get_embedding_model
from tools.retrieval_tool import vector_retrieval_tool


def jd_matching_agent(state: HiringState) -> dict[str, Any]:
    """
    Agent 2: JD Matching Agent
    Role: Match parsed resume against job description using embeddings and memory retrieval.
    """
    parsed_resume = state["parsed_resume"]
    jd_text = state["job_description"]

    jd_skills = _extract_jd_skills(jd_text)
    candidate_skills = set(parsed_resume.get("skills", []))

    matched_skills = sorted(candidate_skills.intersection(jd_skills))
    missing_skills = sorted(jd_skills.difference(candidate_skills))

    similarity = _semantic_similarity(parsed_resume.get("raw_text", ""), jd_text)
    experience_years = float(parsed_resume.get("experience", {}).get("years", 0.0))
    required_experience = _extract_required_experience(jd_text)
    experience_match = min(100.0, (experience_years / max(required_experience, 1.0)) * 100.0)

    similar_candidates = json.loads(vector_retrieval_tool(jd_text, k=3))

    return {
        "jd_match": {
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "similarity_score": round(similarity, 2),
            "experience_match": round(experience_match, 2),
            "required_experience": required_experience,
            "past_similar_candidates": similar_candidates,
        }
    }


def _extract_jd_skills(jd_text: str) -> set[str]:
    tokens = set(re.findall(r"[a-zA-Z\+\#\.]{2,}", jd_text.lower()))
    skill_bank = {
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
        "docker",
        "kubernetes",
        "aws",
        "gcp",
        "azure",
        "git",
        "faiss",
        "chromadb",
        "nlp",
        "machine",
        "learning",
        "tensorflow",
        "pytorch",
        "api",
    }
    normalized = set()
    if "machine" in tokens and "learning" in tokens:
        normalized.add("machine learning")
    return normalized.union(tokens.intersection(skill_bank))


def _semantic_similarity(resume_text: str, jd_text: str) -> float:
    emb = get_embedding_model()
    vecs = emb.embed_documents([resume_text[:5000], jd_text[:5000]])
    v1, v2 = vecs[0], vecs[1]
    dot = sum(a * b for a, b in zip(v1, v2))
    n1 = sum(a * a for a in v1) ** 0.5
    n2 = sum(b * b for b in v2) ** 0.5
    if n1 == 0 or n2 == 0:
        return 0.0
    return (dot / (n1 * n2)) * 100.0


def _extract_required_experience(jd_text: str) -> float:
    match = re.search(r"(\d+(?:\.\d+)?)\+?\s+years", jd_text.lower())
    if match:
        return float(match.group(1))
    return 2.0
