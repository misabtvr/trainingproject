# AI Hiring Assistant (LangGraph Multi-Agent)

Multi-agent AI application that evaluates resumes against a job description and returns structured hiring output. This Ai Application will gives overall scoring of the cv against the given job description candidates weakness and stregth as wll as mathing key words.

## 1) What this project does

- Parses a candidate resume (`PDF/DOCX/TXT`)
- Matches candidate profile with Job Description (JD) using embeddings
- Computes weighted score
- Generates interview questions (exactly 12: 4 Easy + 4 Moderate + 4 Advanced)
- Makes hiring decision (`Shortlist` / `Hold` / `Reject`)
- Stores candidate outcomes in vector memory for similarity-aware retrieval

---

## 2) End-to-end flow diagram

```mermaid
flowchart LR
    A[Resume File + Job Description] --> B[FastAPI: POST /upload-resume]
    B --> C[LangGraph Workflow]

    subgraph G[LangGraph Multi-Agent Pipeline]
      C --> N1[1) Resume Parser Agent]
      N1 --> N2[2) JD Matching Agent]
      N2 --> N3[3) Skill Evaluation Agent]
      N3 --> N4[4) Interview Question Generator Agent]
      N4 --> N5[5) Decision Agent]
    end

    N2 <-- similarity search --> M[(Shared Vector Memory<br/>ChromaDB)]
    N5 --> M

    N5 --> O[Final Structured JSON Output]
    O --> P[In-Memory Result Store]
    P --> Q[GET /results/{id}]
    O --> R[Streamlit UI]
```

---

## 3) Agent architecture and responsibilities

### Agent 1: Resume Parser Agent
- **File**: `agents/resume_parser_agent.py`
- **Role**: Parse resume content into structured JSON
- **Tool used**: `tools/parser_tool.py`
- **Input from state**:
  - `file_name`
  - `resume_bytes`
- **Output to state**:
  - `parsed_resume`

### Agent 2: JD Matching Agent
- **File**: `agents/jd_matching_agent.py`
- **Role**: Semantic and skill-based matching between resume and JD
- **Tools used**:
  - Embedding tool: `tools/embedding_tool.py`
  - Vector retrieval tool: `tools/retrieval_tool.py`
- **Key outputs**:
  - `matched_skills`
  - `missing_skills`
  - `similarity_score`
  - `experience_match`
  - `past_similar_candidates` (from vector memory)

### Agent 3: Skill Evaluation Agent
- **File**: `agents/skill_evaluation_agent.py`
- **Role**: Compute weighted score and qualitative strengths/weaknesses
- **Formula**:
  - `Score = (skills * 0.5) + (experience * 0.3) + (similarity * 0.2)`
- **Output**:
  - `final_score`
  - `strengths`
  - `weaknesses`

### Agent 4: Interview Question Generator Agent
- **File**: `agents/interview_question_agent.py`
- **Role**: Generate interview questions personalized to resume + JD gaps
- **Current behavior**:
  - Exactly **12 questions**
  - **4 Easy**, **4 Moderate**, **4 Advanced**
- **Output keys**:
  - `easy_questions`
  - `moderate_questions`
  - `advanced_questions`
  - `questions` (flattened 12)

### Agent 5: Decision Agent
- **File**: `agents/decision_agent.py`
- **Role**: Final hiring decision and persistence to memory
- **Decision thresholds**:
  - `> 75` => `Shortlist`
  - `50 - 75` => `Hold`
  - `< 50` => `Reject`
- **Also does**:
  - Saves candidate evaluation to vector memory (ChromaDB)

---

## 4) Shared memory design (mandatory memory)

- **Module**: `memory/vector_store.py`
- **Backend**: ChromaDB vector store
- **Collection**: `candidates`
- **Persists**:
  - Candidate id
  - Candidate name
  - Job description
  - Evaluation output
- **Used by**:
  - JD Matching Agent (retrieve similar candidates)
  - Decision Agent (store evaluated candidate)

---

## 5) Tooling layer (mandatory tool calling)

### Resume parser tool
- **File**: `tools/parser_tool.py`
- Uses:
  - `pdfplumber` (primary)
  - `PyMuPDF` fallback
  - `docx2txt` for DOCX
- Extracts:
  - `name`, `skills`, `experience`, `projects`, `raw_text`

### Embedding tool
- **File**: `tools/embedding_tool.py`
- Uses:
  - `sentence-transformers/all-MiniLM-L6-v2` via HuggingFace embeddings

### Retrieval tool
- **File**: `tools/retrieval_tool.py`
- Wraps vector similarity search against shared memory

---

## 6) LangGraph workflow wiring

- **Graph file**: `graph/workflow.py`
- Pipeline sequence:
  1. `resume_parser`
  2. `jd_matching`
  3. `skill_evaluation`
  4. `question_generator`
  5. `decision`

State contract is defined in:
- `graph/state.py` (`HiringState`)

---

## 7) API documentation

### POST `/upload-resume`
- **Type**: multipart/form-data
- **Fields**:
  - `resume` (file)
  - `job_description` (text)
- **Response**:
```json
{
  "id": "candidate-uuid",
  "result": {
    "candidate_name": "Alex Johnson",
    "match_score": 82.4,
    "decision": "Shortlist",
    "matched_skills": ["python", "fastapi"],
    "missing_skills": ["langgraph"],
    "strengths": ["..."],
    "weaknesses": ["..."],
    "questions": ["... 12 total ..."]
  }
}
```

### GET `/results/{id}`
- Fetches previously computed output from API result store

---

## 8) Final output JSON contract

The final output follows this strict structure:

```json
{
  "candidate_name": "",
  "match_score": 0,
  "decision": "",
  "matched_skills": [],
  "missing_skills": [],
  "strengths": [],
  "weaknesses": [],
  "questions": []
}
```

---

## 9) UI documentation (Streamlit)

- **File**: `ui/streamlit_app.py`
- Features:
  - Upload resume
  - Paste JD
  - Trigger evaluation
  - Display:
    - score
    - decision
    - matched/missing skills
    - strengths/weaknesses
    - interview questions
    - raw JSON

---

## 10) Project structure

```text
resumeapp/
├── agents/
├── api/
├── graph/
├── memory/
├── tools/
├── ui/
├── sample_data/
├── main.py
├── requirements.txt
└── README.md
```

---

## 11) Local setup and run

```bash
cd /home/misab.k@dc.thinkpalm.info/Projects/Training/miniproject/resumeapp
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Open:
- FastAPI docs: `http://127.0.0.1:8000/docs`
- Streamlit UI: `http://127.0.0.1:8501`

---

## 12) Quick test using sample files

Use:
- `sample_data/sample_resume.txt`
- `sample_data/sample_jd.txt`

From UI:
1. Upload `sample_resume.txt`
2. Paste content of `sample_jd.txt`
3. Click **Evaluate Candidate**

---

## 13) Decision logic summary

1. Skill match ratio -> skill score
2. Experience alignment -> experience score
3. Embedding similarity -> similarity score
4. Weighted total -> final score
5. Threshold decision:
   - `> 75`: Shortlist
   - `50-75`: Hold
   - `< 50`: Reject

---

## 14) Production-readiness notes

- Uses modular agent separation (single responsibility per node)
- Structured state passing between nodes
- Tool wrappers for parsing/embedding/retrieval
- Persistent vector memory for candidate context
- API/UI decoupled by HTTP interface
- Easy to extend with:
  - LLM-backed question quality improvements
  - auth + database persistence
  - asynchronous job queue
  - observability (metrics/traces/log correlation)

---

## 15) Troubleshooting

- If UI is not opening:
  - Ensure `python main.py` is running
  - Visit `http://127.0.0.1:8501`
- If `8501` refused:
  - restart app and verify Streamlit startup logs
- If embeddings are slow first time:
  - initial model download may take time
- If unsupported resume type:
  - use `pdf`, `docx`, `doc`, or `txt`

