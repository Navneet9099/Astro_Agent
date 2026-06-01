import pytest
import asyncio
import os
import sys
import time
from pathlib import Path

# Resolve root path robustly
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

# Enforce UTF-8 encoding on Windows to prevent UnicodeEncodeError in console output
if sys.platform.startswith('win'):
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from agent.graph import graph

api_key = os.getenv("ANTHROPIC_API_KEY", "")
HAS_API_KEY = bool(api_key) and "your_anthropic_api_key" not in api_key and api_key.startswith("sk-ant-")

@pytest.mark.asyncio
async def test_agent_with_full_birth_details():
    """Agent should return a complete reading when given all details."""
    if not HAS_API_KEY:
        pytest.skip("Skipping live agent test: ANTHROPIC_API_KEY not found in environment.")

    state = {
        "messages": [HumanMessage(content=
            "I was born on March 15, 1999 at 10:30pm in Delhi, India. "
            "Please give me my full astrology reading."
        )]
    }
    result = await graph.ainvoke(state)
    response = result["messages"][-1].content

    assert len(response) > 100,         "Response too short — agent not generating content"
    assert "Pisces" in response,        "Should identify Pisces for March 15"
    assert response.strip() != "",      "Response should not be empty"
    print("\nFULL RESPONSE PREVIEW:", response[:300])

@pytest.mark.asyncio
async def test_agent_asks_for_missing_details():
    """Agent should ask for birth details when none are provided."""
    if not HAS_API_KEY:
        pytest.skip("Skipping live agent test: ANTHROPIC_API_KEY not found in environment.")

    state = {
        "messages": [HumanMessage(content="Tell me my horoscope")]
    }
    result = await graph.ainvoke(state)
    response = result["messages"][-1].content.lower()

    # Agent should ask for birth date since none was given
    has_question = any(word in response for word in
        ["born", "birth", "date", "when", "where", "details"])
    assert has_question, f"Agent should ask for birth details. Got: {response[:200]}"

@pytest.mark.asyncio
async def test_agent_calls_tools():
    """Agent must call tools — not just respond from training data."""
    if not HAS_API_KEY:
        pytest.skip("Skipping live agent test: ANTHROPIC_API_KEY not found in environment.")

    state = {
        "messages": [HumanMessage(content=
            "My birthday is July 4, 1995 and I was born in Mumbai."
        )]
    }
    result = await graph.ainvoke(state)
    all_messages = result["messages"]

    # Check that at least one ToolMessage exists (proves tools were called)
    tool_messages = [m for m in all_messages if isinstance(m, ToolMessage) or (isinstance(m, AIMessage) and getattr(m, "tool_calls", []))]
    assert len(tool_messages) > 0, \
        "Agent should have called at least one tool. Zero tool calls found."
    print(f"\nTools called: {len(tool_messages)}")

@pytest.mark.asyncio
async def test_agent_handles_follow_up():
    """Agent should handle multi-turn conversation."""
    if not HAS_API_KEY:
        pytest.skip("Skipping live agent test: ANTHROPIC_API_KEY not found in environment.")

    # First message
    state = {
        "messages": [
            HumanMessage(content="I was born on November 28, 1998 in New York."),
            AIMessage(content="You are a Sagittarius! Here is your reading..."),
            HumanMessage(content="What does my Mars placement mean?")
        ]
    }
    result = await graph.ainvoke(state)
    response = result["messages"][-1].content

    assert len(response) > 50, "Follow-up response too short"
    assert isinstance(response, str), "Response should be a string"

@pytest.mark.asyncio
async def test_agent_response_time():
    """Agent should respond in reasonable time (under 60 seconds)."""
    if not HAS_API_KEY:
        pytest.skip("Skipping live agent test: ANTHROPIC_API_KEY not found in environment.")

    state = {
        "messages": [HumanMessage(content=
            "I was born on April 1, 2000 in London."
        )]
    }
    start = time.time()
    result = await graph.ainvoke(state)
    elapsed = time.time() - start

    assert elapsed < 60, f"Agent took too long: {elapsed:.1f}s (limit: 60s)"
    print(f"\nResponse time: {elapsed:.1f}s")
