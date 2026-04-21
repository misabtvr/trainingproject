from __future__ import annotations

from typing import Any

from graph.state import HiringState
from memory.vector_store import CandidateMemory


def decision_agent(state: HiringState) -> dict[str, Any]:
    """
    Agent 5: Decision Agent
    Role: Produce final hiring decision using score thresholds and memory context.
    """
    parsed = state["parsed_resume"]
    match = state["jd_match"]
    evaluation = state["skill_evaluation"]
    questions = state["interview_questions"]

    final_score = float(evaluation["final_score"])
    if final_score > 75:
        decision = "Shortlist"
    elif final_score >= 50:
        decision = "Hold"
    else:
        decision = "Reject"

    explanation = (
        f"Decision based on weighted score {final_score:.2f}. "
        f"Matched skills: {len(match['matched_skills'])}, missing skills: {len(match['missing_skills'])}."
    )

    output = {
        "candidate_name": parsed.get("name", ""),
        "match_score": round(final_score, 2),
        "decision": decision,
        "matched_skills": match.get("matched_skills", []),
        "missing_skills": match.get("missing_skills", []),
        "strengths": evaluation.get("strengths", []),
        "weaknesses": evaluation.get("weaknesses", []),
        "questions": questions.get("questions", []),
    }

    memory = CandidateMemory()
    memory.save_candidate(
        {
            "id": state.get("candidate_id"),
            "name": output["candidate_name"],
            "job_description": state.get("job_description", ""),
            "evaluation": output,
        }
    )

    return {"decision": {"label": decision, "explanation": explanation}, "final_output": output}
