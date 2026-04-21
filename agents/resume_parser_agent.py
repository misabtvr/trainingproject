from __future__ import annotations

import json
from typing import Any

from graph.state import HiringState
from tools.parser_tool import resume_parser_tool


def resume_parser_agent(state: HiringState) -> dict[str, Any]:
    """
    Agent 1: Resume Parser Agent
    Role: Parse resume file into structured candidate profile.
    """
    parsed = json.loads(resume_parser_tool(state["file_name"], state["resume_bytes"]))
    return {"parsed_resume": parsed}
