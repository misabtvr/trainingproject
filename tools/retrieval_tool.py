from __future__ import annotations

import json

from memory.vector_store import CandidateMemory


def vector_retrieval_tool(query_text: str, k: int = 3) -> str:
    """
    Tool wrapper around shared vector memory retrieval.
    """
    memory = CandidateMemory()
    results = memory.search_similar(query_text=query_text, k=k)
    return json.dumps(results)
