import pytest
import httpx
import json
import asyncio
import sys

# Enforce UTF-8 encoding on Windows to prevent UnicodeEncodeError in console output
if sys.platform.startswith('win'):
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

BASE_URL = "http://localhost:8000"

# ── Health Check ────────────────────────────────────────
def test_health_endpoint():
    response = httpx.get(f"{BASE_URL}/health")
    assert response.status_code == 200, f"Health check failed: {response.status_code}"
    data = response.json()
    assert "status" in data, "Health response should have 'status' key"
    print("Health:", data)

# ── CORS Headers ────────────────────────────────────────
def test_cors_headers_present():
    response = httpx.options(f"{BASE_URL}/chat",
        headers={"Origin": "http://localhost:5173",
                 "Access-Control-Request-Method": "POST",
                 "Access-Control-Request-Headers": "Content-Type"})
    assert "access-control-allow-origin" in response.headers, \
        "CORS headers missing — frontend will be blocked"

# ── Chat Endpoint — Basic ────────────────────────────────
def test_chat_endpoint_returns_200():
    response = httpx.post(f"{BASE_URL}/chat",
        json={"message": "Hello, who are you?", "history": []},
        timeout=60.0)
    assert response.status_code == 200, f"Chat returned {response.status_code}: {response.text}"

# ── Chat Endpoint — Streaming ────────────────────────────
def test_chat_endpoint_streams():
    collected = []
    with httpx.stream("POST", f"{BASE_URL}/chat",
        json={"message": "I was born on March 15 1999 in Delhi", "history": []},
        timeout=90.0) as response:
        assert response.status_code == 200
        for line in response.iter_lines():
            if line.startswith("data: ") and line != "data: [DONE]":
                try:
                    chunk = json.loads(line.replace("data: ", ""))
                    collected.append(chunk.get("content", ""))
                except json.JSONDecodeError:
                    pass

    full_response = "".join(collected)
    assert len(full_response) > 50, \
        f"Streamed response too short: {len(full_response)} chars"
    print(f"\nStreamed {len(collected)} chunks, total {len(full_response)} chars")

# ── Chat Endpoint — With History ────────────────────────
def test_chat_endpoint_with_history():
    history = [
        {"role": "user", "content": "I was born on July 4 1995 in Mumbai"},
        {"role": "assistant", "content": "You are a Cancer! Here is your reading..."}
    ]
    response = httpx.post(f"{BASE_URL}/chat",
        json={"message": "What is my moon sign?", "history": history},
        timeout=60.0)
    assert response.status_code == 200

# ── Chat Endpoint — Empty Message ───────────────────────
def test_chat_endpoint_empty_message():
    response = httpx.post(f"{BASE_URL}/chat",
        json={"message": "", "history": []},
        timeout=30.0)
    # Empty message should be processed or fail gracefully
    assert response.status_code != 500, \
        f"Empty message caused server crash (500): {response.text}"

# ── Chat Endpoint — Very Long Message ───────────────────
def test_chat_endpoint_long_message():
    long_msg = "I was born on March 15 1999 at 10:30pm in Delhi India. " * 10
    response = httpx.post(f"{BASE_URL}/chat",
        json={"message": long_msg, "history": []},
        timeout=60.0)
    assert response.status_code == 200, "Long message should not crash server"

# ── 404 for Unknown Routes ──────────────────────────────
def test_unknown_route_returns_404():
    response = httpx.get(f"{BASE_URL}/nonexistent")
    assert response.status_code == 404
