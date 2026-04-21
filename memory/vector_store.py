from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

from langchain_community.vectorstores import Chroma

from tools.embedding_tool import get_embedding_model


class CandidateMemory:
    """
    Shared memory for all agents using ChromaDB.
    Stores and retrieves past candidate evaluations.
    """

    def __init__(self, persist_directory: str = "memory/chroma_db"):
        Path(persist_directory).mkdir(parents=True, exist_ok=True)
        self.persist_directory = persist_directory
        self.embeddings = get_embedding_model()
        self.vector_store = Chroma(
            collection_name="candidates",
            embedding_function=self.embeddings,
            persist_directory=persist_directory,
        )

    def save_candidate(self, candidate_payload: dict[str, Any]) -> str:
        candidate_id = candidate_payload.get("id", str(uuid.uuid4()))
        text = json.dumps(candidate_payload, ensure_ascii=True)
        self.vector_store.add_texts(
            texts=[text],
            metadatas=[{"candidate_id": candidate_id, "name": candidate_payload.get("name", "")}],
            ids=[candidate_id],
        )
        return candidate_id

    def search_similar(self, query_text: str, k: int = 3) -> list[dict[str, Any]]:
        docs = self.vector_store.similarity_search(query_text, k=k)
        results: list[dict[str, Any]] = []
        for doc in docs:
            try:
                data = json.loads(doc.page_content)
            except json.JSONDecodeError:
                data = {"raw": doc.page_content}
            data["_meta"] = doc.metadata
            results.append(data)
        return results
