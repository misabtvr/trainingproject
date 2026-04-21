from __future__ import annotations

import requests
import streamlit as st


API_URL = "http://127.0.0.1:8000"


def main():
    st.set_page_config(page_title="AI Hiring Assistant", layout="wide")
    st.title("AI Hiring Assistant")

    uploaded_file = st.file_uploader("Upload Resume (PDF/DOCX/TXT)", type=["pdf", "doc", "docx", "txt"])
    jd_text = st.text_area("Paste Job Description", height=220)

    if st.button("Evaluate Candidate", type="primary"):
        if not uploaded_file or not jd_text.strip():
            st.error("Please upload a resume and provide a job description.")
            return

        files = {"resume": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
        data = {"job_description": jd_text}

        with st.spinner("Running multi-agent evaluation..."):
            resp = requests.post(f"{API_URL}/upload-resume", files=files, data=data, timeout=120)

        if resp.status_code != 200:
            st.error(f"API error: {resp.text}")
            return

        payload = resp.json()
        result = payload["result"]

        st.subheader("Evaluation Result")
        st.metric("Final Match Score", result["match_score"])
        st.write(f"**Decision:** {result['decision']}")

        c1, c2 = st.columns(2)
        with c1:
            st.write("### Matched Skills")
            st.write(result["matched_skills"])
            st.write("### Strengths")
            st.write(result["strengths"])
        with c2:
            st.write("### Missing Skills")
            st.write(result["missing_skills"])
            st.write("### Weaknesses")
            st.write(result["weaknesses"])

        st.write("### Interview Questions")
        for idx, q in enumerate(result["questions"], start=1):
            st.write(f"{idx}. {q}")

        st.write("### Raw JSON")
        st.json(result)


if __name__ == "__main__":
    main()
