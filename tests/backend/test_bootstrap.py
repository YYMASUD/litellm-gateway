import asyncio
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from uuid import uuid4

import httpx
import pytest
from redis import Redis
from sqlalchemy import create_engine, text


@pytest.fixture
def mock_provider():
    """A loopback HTTP peer, not a monkeypatch of the SDK call."""
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if self.path != "/v1/chat/completions" or body["model"] != "gpt-4.1-mini":
                self.send_error(400)
                return
            payload = json.dumps({
                "id": "chatcmpl-fixture", "object": "chat.completion", "created": 1,
                "model": body["model"],
                "choices": [{"index": 0, "finish_reason": "stop",
                             "message": {"role": "assistant", "content": "fixture reply"}}],
                "usage": {"prompt_tokens": 3, "completion_tokens": 2, "total_tokens": 5},
            }).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/v1"
        finally:
            server.shutdown()
            thread.join()


def test_live_dependencies():
    with httpx.Client(base_url=os.environ["GATEWAY_URL"], timeout=5) as api:
        for path, expected in [("/healthz", "ok"), ("/readyz", "ready")]:
            response = api.get(path)
            assert response.status_code == 200
            assert response.json()["status"] == expected
    engine = create_engine(os.environ["DATABASE_URL"])
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT id, name FROM teams LIMIT 0"))
    finally:
        engine.dispose()
    with Redis.from_url(os.environ["REDIS_URL"]) as redis:
        key = f"bootstrap-smoke:{uuid4()}"
        assert redis.set(key, "ok", ex=30)
        assert redis.getdel(key) == b"ok"


def test_sdk_http_fixture(mock_provider, monkeypatch):
    monkeypatch.setenv("LITELLM_LOCAL_MODEL_COST_MAP", "True")
    from litellm import acompletion

    result = asyncio.run(acompletion(
        model="openai/gpt-4.1-mini", api_base=mock_provider, api_key="fixture-only",
        messages=[{"role": "user", "content": "hello"}], num_retries=0, timeout=5,
    ))
    assert result.choices[0].message.content == "fixture reply"
    assert result.usage.total_tokens == 5
