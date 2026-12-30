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


def test_tamil_and_report():
    tamil = client.post("/draft", json=dict(sample, language="ta")).json()
    assert "வெற்றி" in tamil["content_instagram"]
    assert "2–1" in tamil["metadata"]["report"]
    assert client.post("/draft", json=dict(sample, language="ta", ai=True)).status_code == 422
    draw = client.post("/draft", json=dict(sample, h=0, a=0)).json()
    assert "Neither team scored" in draw["metadata"]["report"]


def test_feed(monkeypatch):
    import main
    monkeypatch.setattr(main, "_feed_cache", {})
    monkeypatch.delenv("FOOTBALL_API_KEY", raising=False)
    headers = {"origin":"http://testserver"}
    assert client.post("/live", headers=headers).status_code == 503
    monkeypatch.setenv("FOOTBALL_API_KEY", "test")
    calls = []
    def mock_feed(key):
        calls.append(key)
        return [{"minute":45}]
    monkeypatch.setattr(main, "read_scores", mock_feed)
    assert client.post("/live").status_code == 403
    for _ in range(2):
        assert client.post("/live", headers=headers).json()["rows"][0]["minute"] == 45
    assert calls == ["test"]
