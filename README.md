# Water AI 🌊
An intelligent, modular, and database-backed AI assistant powered by Groq and FastAPI.

## Architecture
- **API (FastAPI):** High-performance gateway.
- **Orchestrator:** The brain that handles intent detection, security, and context.
- **SQL Memory (v1 source of truth):** Persistent storage for users, sessions, messages, and high-signal knowledge.
- **Mem0 (optional semantic layer):** Reserved for future semantic recall once the v1 core is fully stabilized.
- **AI Service:** Communicates with Groq for intelligent responses.

## Key Features
- **Persistent Memory:** Remembers up to 50 interactions per session.
- **Human-in-the-Loop:** Safety checks before any actions are executed.
- **Modular Design:** Easy to swap AI models or databases without breaking the core system.

## Current Memory Strategy
- `Water AI v1` is intentionally **SQL-first**.
- The main chat flow uses SQLAlchemy models in the orchestrator.
- `Mem0` is treated as an optional helper and should not be considered the production memory path yet.
- This keeps startup, testing, and debugging simpler while the core contract is being stabilized.

## Setup
1. Clone the repository.
2. Install dependencies: `pip install -r requirements.txt`
3. Set your `GROQ_API_KEY` in your `.env` file.
4. Run the server: `uvicorn app.main:app --reload`
