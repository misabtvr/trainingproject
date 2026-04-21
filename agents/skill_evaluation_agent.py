from __future__ import annotations

from typing import Any

from graph.state import HiringState


def skill_evaluation_agent(state: HiringState) -> dict[str, Any]:
    """
    Agent 3: Skill Evaluation Agent
    Role: Compute weighted score and summarize strengths/weaknesses.
    Score = (skills * 0.5) + (experience * 0.3) + (similarity * 0.2)
    """
    jd_match = state["jd_match"]

    matched = jd_match["matched_skills"]
    missing = jd_match["missing_skills"]
    similarity = float(jd_match["similarity_score"])
    experience_match = float(jd_match["experience_match"])

    total_considered = max(len(matched) + len(missing), 1)
    skills_score = (len(matched) / total_considered) * 100.0

    final_score = (skills_score * 0.5) + (experience_match * 0.3) + (similarity * 0.2)

    strengths = []
    weaknesses = []
    if matched:
        strengths.append(f"Matched key skills: {', '.join(matched[:6])}")
    if experience_match >= 70:
        strengths.append("Experience aligns well with JD expectations")
    if similarity >= 65:
        strengths.append("Resume content is semantically aligned with the JD")

    if missing:
        weaknesses.append(f"Missing skills: {', '.join(missing[:6])}")
    if experience_match < 50:
        weaknesses.append("Years of experience are below the preferred range")
    if similarity < 50:
        weaknesses.append("Overall resume context is weakly aligned with JD")

    return {
        "skill_evaluation": {
            "skills_score": round(skills_score, 2),
            "final_score": round(final_score, 2),
            "strengths": strengths,
            "weaknesses": weaknesses,
        }
    }
