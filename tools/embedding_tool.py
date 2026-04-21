from __future__ import annotations

import os

from langchain_huggingface import HuggingFaceEmbeddings


def get_embedding_model():
    """
    Tool: returns embedding model object.
    Defaults to HuggingFace for local/offline-friendly usage.
    """
    provider = os.getenv("EMBEDDING_PROVIDER", "huggingface").lower()
    # OpenAI can be added here if desired; keeping single provider for stable local run.
    if provider != "huggingface":
        provider = "huggingface"
    return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
