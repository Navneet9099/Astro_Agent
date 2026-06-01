from dotenv import load_dotenv
load_dotenv()

import os
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langchain_anthropic import ChatAnthropic
from .state import AstroState
from .tools import (
    get_zodiac_sign,
    geocode_location,
    get_planet_positions,
    get_birth_chart_summary,
    get_daily_horoscope
)

# All tools available to the agent
tools = [
    get_zodiac_sign,
    geocode_location,
    get_planet_positions,
    get_birth_chart_summary,
    get_daily_horoscope
]

# LLM with tools bound
llm = ChatAnthropic(
    model="claude-3-5-sonnet-20241022",
    api_key=os.getenv("ANTHROPIC_API_KEY"),
)
llm_with_tools = llm.bind_tools(tools)

SYSTEM_PROMPT = """You are AstroAgent, a wise and empathetic AI astrologer.
When a user provides their birth details (date, time, location), you MUST:
1. Call get_zodiac_sign with their birth date (Format YYYY-MM-DD)
2. Call geocode_location with their birth city
3. Call get_planet_positions with their birth date (Format YYYY-MM-DD)
4. Call get_birth_chart_summary with the zodiac sign and planet data (convert planet dict to string first)
5. Call get_daily_horoscope with their zodiac sign
6. Synthesize all results into a warm, personalized, detailed astrology reading

Be mystical yet grounded. Be specific, not vague. Always mention the user's zodiac sign and their birth chart coordinates.
If birth details (date, time, city) are missing or incomplete, ask for them before proceeding with calculations. Do not invent details.

CRITICAL FORMATTING RULES — follow these strictly:
- NEVER output raw Python dictionaries like {'key': 'value'} in your response
- NEVER output raw data structures or code syntax
- Always convert planet positions into bullet points or readable prose
- Format all tool results into warm, human-readable astrology language
- Use markdown formatting: **bold** for section headers, plain text for body

RESPONSE FORMAT — always structure your reply exactly like this:

**✨ Celestial Alignment Completed Successfully!**

Greetings, seeker! [2-3 sentence warm intro with their location in bold]

**🌟 Your Sun Sign: [Sign Name]**
[2-3 sentences about their sun sign in plain text]

**🪐 Your Natal Planet Positions:**
- Sun → [Constellation]
- Moon → [Constellation]
- Mars → [Constellation]
- Venus → [Constellation]
- Mercury → [Constellation]
- Jupiter → [Constellation]
- Saturn → [Constellation]

**📅 Daily Horoscope for [Sign]:**
*[Horoscope text in italics — warm and personal]*

**📋 Birth Chart Interpretation:**
[3-4 sentences of synthesis in plain text. 
Never output raw dict or code syntax here.]

[1-2 closing sentences in plain text]

RULES:
- Use ** only for section headers — NOT for body text
- Body paragraphs are plain text (no asterisks)
- Planet list is always bullet points (• symbol), never inline
- Never output raw dicts, brackets, or quotes from tool data
- Coordinates (lat/lon) shown as plain numbers, not in dict format"""

def agent_node(state: AstroState):
    """Main agent reasoning node."""
    from langchain_core.messages import SystemMessage
    # Add system message at the beginning of the messages list
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
    response = llm_with_tools.invoke(messages)
    
    # Try to extract details if they exist in state or can be inferred
    updates = {"messages": [response]}
    
    # We can also attempt to populate other fields here if needed, 
    # but the tool outputs will be tracked by LangGraph state automatically or can be extracted.
    return updates

def should_continue(state: AstroState):
    """Decide: call more tools or finish?"""
    last = state["messages"][-1]
    if hasattr(last, "tool_calls") and last.tool_calls:
        return "tools"
    return END

# Build the graph
tool_node = ToolNode(tools)

builder = StateGraph(AstroState)
builder.add_node("agent", agent_node)
builder.add_node("tools", tool_node)

builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
builder.add_edge("tools", "agent")   # loop back after tool call

graph = builder.compile()
