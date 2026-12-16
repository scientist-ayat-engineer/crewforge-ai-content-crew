import json

from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def run_events(topic: str) -> list[dict]:
    res = client.post("/api/run", json={"topic": topic})
    assert res.status_code == 200
    assert res.headers["content-type"].startswith("application/x-ndjson")
    return [json.loads(line) for line in res.text.splitlines() if line.strip()]


def test_health():
    body = client.get("/api/health").json()
    assert body["status"] == "ok"
    assert body["mode"] == "demo"


def test_stream_runs_all_five_agents_in_order():
    events = run_events("Impact of Artificial Intelligence in Healthcare")
    assert events[0]["type"] == "meta" and len(events[0]["steps"]) == 5
    starts = [e["index"] for e in events if e["type"] == "start"]
    dones = [e["index"] for e in events if e["type"] == "done"]
    assert starts == dones == [0, 1, 2, 3, 4]
    assert events[-1]["type"] == "complete"


def test_stream_returns_article_and_seo():
    events = run_events("Quantum computing basics")
    editor = next(e for e in events if e["type"] == "done" and e["index"] == 3)
    assert editor["output"].startswith("#")
    seo = next(e for e in events if e["type"] == "seo")["seo"]
    assert seo["title"] and len(seo["keywords"]) >= 3


def test_topic_validation():
    assert client.post("/api/run", json={"topic": "ab"}).status_code == 422
    assert client.post("/api/run", json={}).status_code == 422
