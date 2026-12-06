import os
import subprocess
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from northstar_assistant.routes.rag_routes import router as rag_router
from northstar_assistant.routes.tool_routes import router as tool_router

STREAMLIT_HOST = os.getenv("STREAMLIT_HOST", "127.0.0.1")
STREAMLIT_PORT = int(os.getenv("STREAMLIT_PORT", "8501"))
STREAMLIT_URL = os.getenv("STREAMLIT_URL", f"http://{STREAMLIT_HOST}:{STREAMLIT_PORT}")


def _terminate_process(proc: subprocess.Popen | None) -> None:
    if proc is None or proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    attach_disabled = os.getenv("NORTHSTAR_ATTACH_FRONTEND", "1") == "0"
    running_tests = "pytest" in sys.modules

    ui_proc = None
    if not attach_disabled and not running_tests:
        frontend_path = Path(__file__).parent / "frontend.py"
        env = os.environ.copy()
        env.setdefault("NORTHSTAR_API_URL", "http://127.0.0.1:8000")
        ui_proc = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                str(frontend_path),
                "--server.address",
                STREAMLIT_HOST,
                "--server.port",
                str(STREAMLIT_PORT),
                "--server.headless",
                "true",
                "--browser.gatherUsageStats",
                "false",
            ],
            env=env,
            stdin=subprocess.DEVNULL,
        )

    try:
        yield
    finally:
        _terminate_process(ui_proc)


app = FastAPI(title="Northstar RAG Assistant", lifespan=lifespan)
app.include_router(rag_router)
app.include_router(tool_router)


@app.get("/")
def serve_frontend():
    return RedirectResponse(url=STREAMLIT_URL)
