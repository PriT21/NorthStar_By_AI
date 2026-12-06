from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from northstar_assistant.cli import create_chat_service
from northstar_assistant.config import settings
from northstar_assistant.ingestion.indexer import ingest_file
from northstar_assistant.schemas.api_schemas import (
    AskRequest,
    AskResponse,
    ClearResponse,
    PolicyInfo,
    PolicyListResponse,
    PolicyUploadResponse,
)

ALLOWED_POLICY_EXTENSIONS = {".md", ".txt"}

router = APIRouter()
_chat_service = None


def get_chat_service():
    global _chat_service
    if _chat_service is None:
        _chat_service = create_chat_service()
    return _chat_service


def _format_policy_title(filename: str) -> str:
    stem = Path(filename).stem
    parts = stem.split("_", 1)
    raw_name = parts[1] if len(parts) == 2 and parts[0].isdigit() else stem
    return raw_name.replace("_", " ").title()


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/policies", response_model=PolicyListResponse)
def list_policies():
    kb_dir = Path(settings.knowledge_base_dir)
    if not kb_dir.exists():
        return PolicyListResponse(policies=[])
    files = sorted(
        p.name
        for p in kb_dir.iterdir()
        if p.is_file() and p.suffix.lower() in ALLOWED_POLICY_EXTENSIONS
    )
    policies = [
        PolicyInfo(filename=name, title=_format_policy_title(name))
        for name in files
    ]
    return PolicyListResponse(policies=policies)


@router.post("/policies/upload", response_model=PolicyUploadResponse)
async def upload_policy(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required.")

    safe_name = Path(file.filename).name
    if Path(safe_name).suffix.lower() not in ALLOWED_POLICY_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only .md and .txt policy files are supported.",
        )

    raw_bytes = await file.read()
    try:
        content = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise HTTPException(
            status_code=400,
            detail="Policy file must be valid UTF-8 text.",
        ) from exc

    if not content.strip():
        raise HTTPException(status_code=400, detail="Policy file cannot be empty.")

    kb_dir = Path(settings.knowledge_base_dir)
    kb_dir.mkdir(parents=True, exist_ok=True)
    target_path = kb_dir / safe_name
    target_path.write_text(content, encoding="utf-8")

    chunks_added = ingest_file(target_path)
    return PolicyUploadResponse(
        filename=safe_name,
        title=_format_policy_title(safe_name),
        chunks_added=chunks_added,
        status="appended",
    )


@router.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    answer = get_chat_service().ask(req.conversation_id, req.question)
    return AskResponse(answer=answer)


@router.post("/conversations/{conversation_id}/clear", response_model=ClearResponse)
def clear_conversation(conversation_id: str):
    get_chat_service().clear_conversation(conversation_id)
    return ClearResponse(status="cleared", conversation_id=conversation_id)
