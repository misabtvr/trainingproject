from __future__ import annotations

from typing import Any

from graph.state import HiringState


def interview_question_generator_agent(state: HiringState) -> dict[str, Any]:
    """
    Agent 4: Interview Question Generator Agent
    Role: Produce technical + scenario questions based on missing skills.
    """
    parsed_resume = state["parsed_resume"]
    jd_match = state["jd_match"]

    missing_skills = jd_match.get("missing_skills", [])
    matched_skills = jd_match.get("matched_skills", [])
    projects = parsed_resume.get("projects", [])
    candidate_name = parsed_resume.get("name", "Candidate")

    easy_pool: list[str] = []
    moderate_pool: list[str] = []
    advanced_pool: list[str] = []

    for skill in (matched_skills[:4] or ["python", "sql"]):
        easy_pool.append(f"What is {skill}, and where have you used it in your recent work?")
    easy_pool.extend(
        [
            f"{candidate_name}, briefly explain one project you are most proud of.",
            "How do you ensure your code is readable and maintainable?",
            "What steps do you follow before submitting a feature for review?",
        ]
    )

    for skill in (missing_skills[:4] or ["docker", "machine learning"]):
        moderate_pool.append(f"If asked to work with {skill} next sprint, how would you ramp up quickly?")
        moderate_pool.append(
            f"Describe a practical implementation plan for introducing {skill} into an existing backend system."
        )
    for project in projects[:2]:
        moderate_pool.append(f"In project '{project}', what trade-offs did you make and why?")
    moderate_pool.append("How do you debug intermittent API failures that are hard to reproduce locally?")

    for skill in (missing_skills[:3] or ["langgraph", "chromadb", "nlp"]):
        advanced_pool.append(
            f"Design a production-grade architecture using {skill} with observability, scaling, and rollback strategy."
        )
    advanced_pool.extend(
        [
            "How would you evaluate and mitigate bias in an AI hiring recommendation pipeline?",
            "Describe a strategy to optimize semantic search latency at scale while maintaining result quality.",
            "How would you design failure handling and idempotency for distributed resume processing workflows?",
            "How do you define and monitor SLOs for an AI-driven decision service?",
        ]
    )

    easy_questions = _pick_unique(easy_pool, count=4)
    moderate_questions = _pick_unique(moderate_pool, count=4)
    advanced_questions = _pick_unique(advanced_pool, count=4)
    questions = easy_questions + moderate_questions + advanced_questions

    return {
        "interview_questions": {
            "easy_questions": easy_questions,
            "moderate_questions": moderate_questions,
            "advanced_questions": advanced_questions,
            "technical_questions": moderate_questions + advanced_questions,
            "scenario_questions": moderate_questions,
            "questions": questions,
        }
    }


def _pick_unique(pool: list[str], count: int) -> list[str]:
    picked: list[str] = []
    seen = set()
    for item in pool:
        cleaned = item.strip()
        if not cleaned or cleaned in seen:
            continue
        picked.append(cleaned)
        seen.add(cleaned)
        if len(picked) == count:
            break
    # Safety fallback to guarantee fixed counts.
    while len(picked) < count:
        picked.append(f"Additional interview question {len(picked) + 1}")
    return picked
