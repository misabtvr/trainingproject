from __future__ import annotations

import os
import subprocess
import sys

import uvicorn


def main() -> None:
    """
    Entry point:
    - Starts FastAPI backend
    - Optionally starts Streamlit UI in parallel
    """
    run_ui = os.getenv("RUN_UI", "true").lower() == "true"

    if run_ui:
        streamlit_cmd = [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "ui/streamlit_app.py",
            "--server.port",
            "8501",
            "--server.address",
            "0.0.0.0",
            "--server.headless",
            "true",
            "--browser.gatherUsageStats",
            "false",
        ]
        streamlit_env = os.environ.copy()
        streamlit_env["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
        subprocess.Popen(streamlit_cmd, env=streamlit_env)

    uvicorn.run("api.app:app", host="0.0.0.0", port=8000, reload=False)


if __name__ == "__main__":
    main()
