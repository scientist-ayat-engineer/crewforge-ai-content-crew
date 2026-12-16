"""Run the crew in a worker thread and stream progress events as they happen.

Serverless platforms such as Vercel cannot keep run state between requests, so the API streams
newline-delimited JSON (NDJSON) events on the same HTTP request that starts the run.
"""
import json
import queue
import threading
from collections.abc import Iterator

from .config import settings
from .crew import parse_seo, run_crew, run_demo
from .pipeline import PIPELINE

KEEPALIVE_SECONDS = 15


def _line(event: dict) -> str:
    return json.dumps(event) + "\n"


def event_stream(topic: str) -> Iterator[str]:
    events: queue.Queue = queue.Queue()

    def on_start(i: int) -> None:
        events.put({"type": "start", "index": i})

    def on_done(i: int, text: str) -> None:
        events.put({"type": "done", "index": i, "output": text})
        if PIPELINE[i]["key"] == "seo":
            events.put({"type": "seo", "seo": parse_seo(text, topic)})

    def worker() -> None:
        try:
            (run_demo if settings.demo_mode else run_crew)(topic, on_start, on_done)
            events.put({"type": "complete"})
        except Exception as exc:  # noqa: BLE001 - report any crew failure to the client
            events.put({"type": "error", "message": f"{type(exc).__name__}: {exc}"[:400]})
        finally:
            events.put(None)

    threading.Thread(target=worker, daemon=True).start()
    yield _line({"type": "meta", "mode": "demo" if settings.demo_mode else "live", "steps": PIPELINE})
    while True:
        try:
            event = events.get(timeout=KEEPALIVE_SECONDS)
        except queue.Empty:
            yield "\n"  # keep the connection open during long LLM calls
            continue
        if event is None:
            return
        yield _line(event)
