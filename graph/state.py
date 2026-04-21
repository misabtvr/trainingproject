from __future__ import annotations

from typing import Any, TypedDict


class HiringState(TypedDict, total=False):
    candidate_id: str
    file_name: str
    resume_bytes: bytes
    job_description: str

    parsed_resume: dict[str, Any]
    jd_match: dict[str, Any]
    skill_evaluation: dict[str, Any]
    interview_questions: dict[str, Any]
    decision: dict[str, Any]
    final_output: dict[str, Any]
