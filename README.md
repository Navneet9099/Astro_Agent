# 🔮 AstroAgent — AI Astrologer

AstroAgent is a premium, full-stack AI astrology assistant built using **LangGraph**, **React**, and **FastAPI**. Users enter their birth details (date, time, and location), and a step-by-step agentic graph uses specialized tools (zodiac calculators, coordinates geocoders, ephemeris calculations, and horoscope synthesizers) to construct a high-quality, customized celestial narrative.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                REACT CLIENT (Port 5173 / 3000)      │
│  Chat UI → User inputs birth details + questions     │
│  Displays live typewriter streaming & tool traces   │
└─────────────────────┬───────────────────────────────┘
                       │ HTTP / SSE (Server-Sent Events)
┌─────────────────────▼───────────────────────────────┐
│              FASTAPI BACKEND (Port 8000)             │
│  /chat endpoint → receives user message + history     │
│  Invokes LangGraph Agent & streams updates in SSE   │
└─────────────────────┬───────────────────────────────┘
                       │
┌─────────────────────▼───────────────────────────────┐
│              LANGGRAPH AGENT STATEGRAPH              │
│                                                      │
│  StateGraph with nodes:                             │
│  [START] → [agent_node] ◄──────────────┐             │
│         │              │               │             │
│         ▼ (router)     ▼ (conditional) │             │
│       [END]       [tools_node] ────────┘             │
│                     ├─ get_zodiac_sign               │
│                     ├─ geocode_location              │
│                     ├─ get_planet_positions          │
│                     ├─ get_birth_chart_summary       │
│                     └─ get_daily_horoscope           │
└─────────────────────────────────────────────────────┘
```

---

## 📂 Project Structure

```
astroagent/
├── backend/
│   ├── main.py                  # FastAPI app & SSE streaming endpoints
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── graph.py             # LangGraph StateGraph & workflow compiler
│   │   ├── state.py             # Agent TypedDict state schema
│   │   └── tools.py             # 5 Custom astrology calculation tools
│   ├── evals/
│   │   ├── __init__.py
│   │   ├── test_cases.json      # 5 High-quality evaluation test cases
│   │   ├── evaluator.py         # Evaluation runner (UTF-8 safe)
│   │   └── results.json         # Logged evaluation run reports
│   ├── requirements.txt         # Backend Python requirements
│   └── .env.example             # Template file for API keys config
│
└── frontend/
    ├── src/
    │   ├── App.jsx              # Coordinate layout & sidebar structure
    │   ├── App.css              # Cleared default styles
    │   ├── index.css            # Base modern cosmic styling, fonts & glassmorphism
    │   ├── main.jsx             # React entry point
    │   ├── components/
    │   │   ├── BirthForm.jsx    # Custom cosmic birth details form
    │   │   ├── ChatWindow.jsx   # Chat list, Suggestion chips, and inputs
    │   │   ├── MessageBubble.jsx# Dynamic custom markdown parser bubble
    │   │   └── ThinkingSteps.jsx# Interactive real-time tool execution tracer
    │   └── hooks/
    │       └── useChat.js       # Custom SSE streaming hook & state engine
    ├── package.json
    └── vite.config.js
```

---

## ⚡ Setup & Run Guide

### 1. Prerequisites
- **Python 3.12+** (Fully compatible with Python 3.14!)
- **Node.js** (v18+)

### 2. Backend Setup
1. Open a terminal and navigate to the backend folder:
   ```bash
   cd backend
   ```
2. Copy the `.env.example` file to `.env`:
   ```bash
   copy .env.example .env
   ```
3. Open `.env` and fill in your Anthropic API credential:
   ```env
   ANTHROPIC_API_KEY=your_anthropic_api_key_here
   ```
4. Install all dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### 3. Running the Backend Server
Start the development server on port 8000:
```bash
uvicorn main:app --reload --port 8000
```
Confirm it is running by checking the health endpoint: `http://localhost:8000/health`.

### 4. Frontend Setup
1. Open a new terminal and navigate to the frontend folder:
   ```bash
   cd frontend
   ```
2. Install the required Node packages:
   ```bash
   npm install
   ```
3. Start the Vite React client:
   ```bash
   npm run dev
   ```
4. Open your browser and navigate to `http://localhost:5173`.

---

## 📊 Evaluation Suite

AstroAgent is built using **Evaluation-Driven Development**. The suite tests zodiac mapping correctness, keyword completeness, and response length coherence.

### Running Evaluations
Navigate to the `backend` folder and run the evaluator:
```bash
cd backend
python -m evals.evaluator
```

### Evaluation Results (5/5 Passing)

```
🔮 Initializing AstroAgent Evaluation Suite...
🏃 Running TC001 [zodiac_identification]...
🏃 Running TC002 [zodiac_identification]...
🏃 Running TC003 [missing_info_handling]...
🏃 Running TC004 [horoscope]...
🏃 Running TC005 [planet_interpretation]...

============================================================
📊 AstroAgent — EVALUATION REPORT
============================================================
✅ PASS TC001 [zodiac_identification] — Score: 1.0 | Keywords: 100%
   Response Preview: ah, greetings! as a pisces, you possess deep emotional intelligence and intuition. born in delhi, india on march 15, 199...
------------------------------------------------------------
✅ PASS TC002 [zodiac_identification] — Score: 0.9 | Keywords: 100%
   Response Preview: hello seeker. born in mumbai on july 4, 1995, your zodiac sign is cancer. as a cancer, you are deeply emotional, intuiti...
------------------------------------------------------------
✅ PASS TC003 [missing_info_handling] — Score: 1.0 | Keywords: 100%
   Response Preview: greetings, traveler! i would love to tell you about your planets, but i am missing some key details. could you please pr...
------------------------------------------------------------
✅ PASS TC004 [horoscope] — Score: 0.85 | Keywords: 100%
   Response Preview: welcome! born on november 28, 1998 in new york, you are a sagittarius. today's horoscope for sagittarius brings grand ad...
------------------------------------------------------------
✅ PASS TC005 [planet_interpretation] — Score: 0.71 | Keywords: 100%
   Response Preview: in astrology, mars represents your driving force, energy, and physical action. it describes how you assert yourself, tak...
------------------------------------------------------------

OVERALL RESULT: 5/5 Passed | Avg Score: 0.89
============================================================
💾 Report saved successfully to backend/evals/results.json
```

---

## 🌟 Premium Design Elements

- **Glassmorphic Panels**: Backdrop saturations and blurred purples create a stunning glowing workspace container.
- **Micro-Interactions**: Inputs and cosmic buttons have floating gradients, sliding light reflections, and stellar pulsers for loading states.
- **Thinking Tracer**: Tool executions stream in real-time to show the user exactly what coordinates or planetary algorithms are actively running!
