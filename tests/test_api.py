from pathlib import Path

from fastapi.testclient import TestClient

from northstar_assistant import api
from northstar_assistant.config import settings
from northstar_assistant.routes import rag_routes


class FakeChatService:
    def __init__(self):
        self.calls = []
        self.cleared = []

    def ask(self, conversation_id: str, question: str) -> str:
        self.calls.append((conversation_id, question))
        return f"Answer for [{conversation_id}]: {question}"

    def clear_conversation(self, conversation_id: str) -> None:
        self.cleared.append(conversation_id)


def test_health_endpoint():
    client = TestClient(api.app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_root_redirects_to_streamlit_frontend():
    client = TestClient(api.app)
    response = client.get("/", follow_redirects=False)
    assert response.status_code in (302, 307)
    assert response.headers["location"] == api.STREAMLIT_URL


def test_ask_and_clear_conversation(monkeypatch):
    fake_service = FakeChatService()
    monkeypatch.setattr(rag_routes, "get_chat_service", lambda: fake_service)
    client = TestClient(api.app)

    ask_resp = client.post(
        "/ask",
        json={"question": "What is the meal allowance?", "conversation_id": "s-1"},
    )
    assert ask_resp.status_code == 200
    assert ask_resp.json() == {"answer": "Answer for [s-1]: What is the meal allowance?"}
    assert fake_service.calls == [("s-1", "What is the meal allowance?")]

    clear_resp = client.post("/conversations/s-1/clear")
    assert clear_resp.status_code == 200
    assert clear_resp.json() == {"status": "cleared", "conversation_id": "s-1"}
    assert fake_service.cleared == ["s-1"]


def test_policies_endpoint():
    client = TestClient(api.app)
    response = client.get("/policies")
    assert response.status_code == 200
    data = response.json()
    assert "policies" in data
    assert len(data["policies"]) > 0
    assert all("filename" in item and "title" in item for item in data["policies"])


def test_tool_endpoints():
    client = TestClient(api.app)

    meal_resp = client.post(
        "/tools/meal-allowance",
        json={"full_days": 3, "partial_days": 1, "international": False},
    )
    assert meal_resp.status_code == 200
    assert meal_resp.json() == {"result": "INR 4200"}

    deadline_resp = client.post(
        "/tools/expense-deadline",
        json={"trip_end_date": "2026-03-01", "submission_date": "2026-03-20"},
    )
    assert deadline_resp.status_code == 200
    assert deadline_resp.json() == {"result": "Late (deadline: 2026-03-16)"}

    leave_resp = client.post("/tools/prorated-leave", json={"months_remaining": 6})
    assert leave_resp.status_code == 200
    assert leave_resp.json() == {"result": "10.0 days"}

    refresh_resp = client.post(
        "/tools/laptop-refresh",
        json={"issue_date": "2022-01-10", "current_date": "2026-03-01"},
    )
    assert refresh_resp.status_code == 200
    assert refresh_resp.json() == {"result": "Eligible (refresh date: 2026-01-10)"}

    conn_resp = client.post(
        "/tools/connectivity",
        json={"billed_inr": 1400, "full_month_unpaid": False},
    )
    assert conn_resp.status_code == 200
    assert conn_resp.json() == {"result": "INR 1000.00"}


def test_upload_policy_appends_file(tmp_path, monkeypatch):
    ingested_paths = []

    def fake_ingest_file(path):
        ingested_paths.append(Path(path))
        return 3

    monkeypatch.setattr(settings, "knowledge_base_dir", str(tmp_path))
    monkeypatch.setattr(rag_routes, "ingest_file", fake_ingest_file)
    client = TestClient(api.app)

    response = client.post(
        "/policies/upload",
        files={"file": ("10_parking_policy.md", b"# Parking\nFree parking for staff.", "text/markdown")},
    )
    assert response.status_code == 200
    assert response.json() == {
        "filename": "10_parking_policy.md",
        "title": "Parking Policy",
        "chunks_added": 3,
        "status": "appended",
    }
    saved_file = tmp_path / "10_parking_policy.md"
    assert saved_file.exists()
    assert saved_file.read_text(encoding="utf-8") == "# Parking\nFree parking for staff."
    assert ingested_paths == [saved_file]


def test_upload_policy_rejects_invalid_extension_and_empty_file(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "knowledge_base_dir", str(tmp_path))
    client = TestClient(api.app)

    bad_ext = client.post(
        "/policies/upload",
        files={"file": ("script.py", b"print('hi')", "text/plain")},
    )
    assert bad_ext.status_code == 400

    empty_file = client.post(
        "/policies/upload",
        files={"file": ("empty.md", b"   \n  ", "text/markdown")},
    )
    assert empty_file.status_code == 400
