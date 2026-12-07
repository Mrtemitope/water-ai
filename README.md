# Water AI

Water AI is a modular, human-in-the-loop executive assistant built with FastAPI, React, PostgreSQL, and Groq. It combines conversational AI, structured memory, tool routing, audit logging, and explicit approval controls in a command-center interface.

The project is under active development. Capabilities described here reflect the current codebase; some integrations are implemented as mock or prototype tools.

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Prerequisites](#prerequisites)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [Running the Application](#running-the-application)
- [API Overview](#api-overview)
- [Project Structure](#project-structure)
- [Development and Testing](#development-and-testing)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

## Features

- **Intent-aware orchestration** - Routes user messages through intent detection and model-based reasoning.
- **Dynamic model selection** - Uses Groq's `openai/gpt-oss-20b` model for routine requests and `openai/gpt-oss-120b` for longer or more complex requests.
- **Human approval workflow** - Consequential tool proposals can be presented to the user for approval or rejection before execution.
- **Structured memory** - Stores chat history and extracted user facts in PostgreSQL.
- **Audit trail** - Records proposals, intent routing, tool calls, and related action status.
- **Voice transcription** - Sends browser-recorded audio to a Groq-powered transcription endpoint.
- **MCP gateway** - Provides a JSON-RPC gateway for discovering and calling registered tools.
- **React command center** - Provides chat, loading states, voice controls, and action approval feedback.
- **Extensible tools** - Tools implement a shared `BaseTool` interface and are registered with an `ActionRouter`.

## Architecture

```text
React / TypeScript Frontend
        |
        | HTTP or WebSocket
        v
FastAPI Backend
        |
        +--> Orchestrator
        |      +--> Intent Detector
        |      +--> Groq AI Service
        |      +--> Memory and Knowledge Store
        |
        +--> Human Approval Endpoint
        |
        +--> Action Router
        |      +--> Get Time Tool
        |      +--> Reminder Tool
        |      +--> Device Control Tool (prototype)
        |
        +--> MCP Gateway
        |
        +--> PostgreSQL / SQLAlchemy
```

Requests enter through the FastAPI chat endpoint or WebSocket. The orchestrator retrieves session context and long-term facts, sends the request to the AI service, and returns either a normal response or an approval proposal. Approved actions are routed through the tool registry.

## Technology Stack

### Backend

- Python 3.10+
- FastAPI
- SQLAlchemy
- PostgreSQL
- Groq API
- Pydantic
- WebSockets

### Frontend

- React 19
- TypeScript
- React Scripts
- Tailwind CSS
- Lucide React

## Prerequisites

Install the following before setup:

- Python 3.10 or later
- Node.js 18 or later
- npm
- A PostgreSQL database, such as Neon or a local PostgreSQL instance
- A Groq API key

## Getting Started

### 1. Clone the repository

```powershell
git clone https://github.com/Mrtemitope/water-ai.git
cd water-ai
```

### 2. Create a Python environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell script execution is disabled, activate the environment with:

```powershell
.\venv\Scripts\activate.bat
```

### 3. Configure environment variables

Create a `.env` file in the repository root:

```dotenv
DATABASE_URL=postgresql://username:password@host:5432/database
GROQ_API_KEY=your_groq_api_key
MCP_API_KEY=your_mcp_api_key
```

Keep `.env` out of source control. `DATABASE_URL` is required because the database module exits during startup if it is missing.

### 4. Initialize the database

```powershell
python init_db.py
```

This creates the SQLAlchemy models in the configured PostgreSQL database.

### 5. Install frontend dependencies

```powershell
cd water-ai-frontend
npm install
cd ..
```

## Running the Application

Start the backend in the repository root:

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend health check is available at <http://localhost:8000/>.

Open a second terminal and start the frontend:

```powershell
cd water-ai-frontend
npm start
```

The frontend runs at <http://localhost:3000>.

You can also explore the interactive FastAPI documentation at <http://localhost:8000/docs>.

## Environment Variables

| Variable | Required | Purpose |
| --- | --- | --- |
| `DATABASE_URL` | Yes | PostgreSQL SQLAlchemy connection URL |
| `GROQ_API_KEY` | Yes for AI and voice features | Authentication for Groq chat and transcription requests |
| `MCP_API_KEY` | Yes for MCP gateway access | Bearer token used to authorize MCP JSON-RPC requests |

## API Overview

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/` | Backend health check |
| `POST` | `/chat/{session_uuid}` | Send a chat message and receive an orchestrator response |
| `WS` | `/ws/chat/{session_uuid}` | Send and receive chat messages over WebSocket |
| `POST` | `/approve/{session_uuid}` | Approve or reject a pending tool action |
| `POST` | `/voice/transcribe` | Transcribe an uploaded audio file |
| `POST` | `/mcp/` | Discover or execute tools through the MCP JSON-RPC gateway |

Example chat request:

```powershell
Invoke-RestMethod -Method Post `
  -Uri "http://localhost:8000/chat/demo-session?message=What%20time%20is%20it?"
```

Example MCP discovery request:

```powershell
$headers = @{ Authorization = "Bearer $env:MCP_API_KEY" }
$body = @{
  jsonrpc = "2.0"
  id = 1
  method = "tools/list"
} | ConvertTo-Json

Invoke-RestMethod -Method Post `
  -Uri "http://localhost:8000/mcp/" `
  -Headers $headers `
  -ContentType "application/json" `
  -Body $body
```

## Project Structure

```text
water-ai/
├── app/
│   ├── agents/          # Intent detection, orchestration, and action routing
│   ├── ai/              # Prompt construction and model-facing logic
│   ├── api/             # Additional API modules
│   ├── mcp_gateway/     # MCP JSON-RPC gateway
│   ├── security/        # Audit logging, consent, and permissions
│   ├── services/        # AI, memory, and voice integrations
│   ├── tools/           # Tool implementations
│   ├── database.py      # SQLAlchemy database setup
│   ├── main.py          # FastAPI application entry point
│   ├── models.py        # Database models
│   └── schemas.py       # Pydantic schemas
├── static/              # Backend static assets
├── water-ai-frontend/   # React and TypeScript client
├── init_db.py           # Database initialization script
├── requirements.txt     # Python dependencies
├── stress_test.py       # Backend stress test script
├── test_limit.py        # API limit test script
└── LICENSE
```

## Development and Testing

Run the frontend tests:

```powershell
cd water-ai-frontend
npm test
```

Create a production frontend build:

```powershell
npm run build
```

Run available backend test scripts from the repository root:

```powershell
python app/agents/test_orchestrator.py
python test_limit.py
python stress_test.py
```

Use `pytest` for additional FastAPI or Python test modules as they are introduced.

## Roadmap

- Complete and verify tool implementations for reminders and device control
- Add browser automation and external service integrations
- Expand local-model support
- Improve persistent memory with vector search
- Add configurable frontend API URLs for development and deployment
- Strengthen approval-state handling and end-to-end integration tests
- Add Docker-based local development and deployment configuration

## Contributing

1. Create a feature branch from `main`.
2. Keep backend and frontend changes aligned.
3. Implement new tools through `BaseTool` and register them with `ActionRouter`.
4. Add deterministic verification to tools when introducing execution behavior.
5. Run relevant frontend and backend tests before opening a pull request.
6. Do not commit API keys, database credentials, `.env`, or generated dependency folders.

## License

This project is licensed under the [MIT License](LICENSE).
