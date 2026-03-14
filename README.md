# Water AI 🌊
An intelligent, modular, and database-backed AI assistant powered by Groq and FastAPI.

## Architecture
- **API (FastAPI):** High-performance gateway.
- **Orchestrator:** The brain that handles intent detection, security, and context.
- **Memory Service:** Persistent storage for short-term chat history and long-term user knowledge.
- **AI Service:** Communicates with Groq for intelligent responses.

## Key Features
- **Persistent Memory:** Remembers up to 50 interactions per session.
- **Human-in-the-Loop:** Safety checks before any actions are executed.
- **Modular Design:** Easy to swap AI models or databases without breaking the core system.

## Setup
1. Clone the repository.
2. Install dependencies: `pip install -r requirements.txt`
3. Set your `GROQ_API_KEY` in your `.env` file.
4. Run the server: `uvicorn app.main:app --reload`