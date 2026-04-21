from __future__ import annotations

from threading import Lock
from typing import Any


class ResultStore:
    def __init__(self):
        self._data: dict[str, dict[str, Any]] = {}
        self._lock = Lock()

    def set(self, key: str, value: dict[str, Any]) -> None:
        with self._lock:
            self._data[key] = value

    def get(self, key: str) -> dict[str, Any] | None:
        with self._lock:
            return self._data.get(key)


result_store = ResultStore()
