from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from api.store import result_store
from graph.workflow import build_hiring_graph

router = APIRouter()
graph = build_hiring_graph()


@router.post("/upload-resume")
async def upload_resume(resume: UploadFile = File(...), job_description: str = Form(...)) -> dict[str, Any]:
    if not job_description.strip():
        raise HTTPException(status_code=400, detail="job_description is required")

    file_bytes = await resume.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded resume is empty")

    candidate_id = str(uuid.uuid4())
    result = graph.invoke(
        {
            "candidate_id": candidate_id,
            "file_name": resume.filename or "resume.pdf",
            "resume_bytes": file_bytes,
            "job_description": job_description,
        }
    )

    final_output = result["final_output"]
    result_store.set(candidate_id, final_output)
    return {"id": candidate_id, "result": final_output}


@router.get("/results/{candidate_id}")
async def get_result(candidate_id: str) -> dict[str, Any]:
    item = result_store.get(candidate_id)
    if not item:
        raise HTTPException(status_code=404, detail="Candidate result not found")
    return {"id": candidate_id, "result": item}
