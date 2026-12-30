from fastapi.testclient import TestClient
from main import app
from src.agent.generator import FootballAIAgent

client = TestClient(app)
sample = dict(home="North City", away="Port Athletic", league="Metro Cup", ground="City Park", h=2, a=1)


def test_outcomes(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "unused")
    for score, phrase in [(1, "North City win"), (2, "All square"), (3, "Port Athletic win")]:
        data = client.post("/draft", json=dict(sample, a=score)).json()
        assert phrase in data["content_instagram"]
        assert f"2-{score}" in data["content_x"]
        assert not data["metadata"]["ai"]
        assert "Who wins this" not in data["content_x"]


def test_bad_inputs():
    for change in [dict(h=-1), dict(a=100), dict(away="north city"), dict(home=" ")]:
        assert client.post("/draft", json={**sample, **change}).status_code == 422
    assert client.post("/draft", json=sample, headers={"Origin":"https://example.org"}).status_code == 403


def test_model_opt_in(monkeypatch):
    monkeypatch.setattr(FootballAIAgent, "_call_gemini", lambda *args: dict(
        headline="FT", content_x="North City 2-1 Port Athletic", content_instagram="Recap"))
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert client.post("/draft", json=dict(sample, ai=True)).json()["metadata"]["ai"]
