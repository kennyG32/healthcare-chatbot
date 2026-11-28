from fastapi.testclient import TestClient

import app as app_module

client = TestClient(app_module.app)


def ask(text):
    return client.post("/api/chat", json={"messages": [{"role": "user", "content": text}]}).json()


def test_emergency_is_detected(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    data = ask("I have chest pain and my arm hurts")
    assert data["emergency"] is True
    assert "emergency" in data["reply"].lower()


def test_demo_mode_without_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    data = ask("I have a headache")
    assert data["demo_mode"] is True
    assert "headache" in data["reply"].lower()


def test_uses_ai_when_key_set(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(app_module, "ask_ai", lambda messages: "AI answer")
    data = ask("What is a healthy diet?")
    assert data == {"reply": "AI answer", "emergency": False, "demo_mode": False}


def test_home_page():
    assert "Health Assistant" in client.get("/").text
