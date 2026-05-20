# Do It For Me — Digital Assistant

An AI-powered workflow automation assistant that understands natural language and executes multi-step tasks: scheduling meetings, sending emails, creating documents, setting reminders, and more.

## Architecture

```mermaid
flowchart TB
    subgraph Frontend["React + TypeScript"]
        UI[Dashboard / Chat / Workflows]
        Zustand[Zustand Store]
        UI --> Zustand
    end

    subgraph Backend["FastAPI"]
        API[REST + SSE API]
        Auth[JWT Auth]
        Orchestrator[Workflow Orchestrator]
        subgraph Agents["Multi-Agent System"]
            Planner[Planner Agent]
            Executor[Executor Agent]
            Validator[Validator Agent]
            Comm[Communication Agent]
        end
        TaskEngine[Task Understanding Engine]
        Tools[Tool Integration Layer]
        Memory[Memory Service]
        API --> Auth
        API --> Orchestrator
        Orchestrator --> Planner
        Orchestrator --> Executor
        Orchestrator --> Validator
        Orchestrator --> Comm
        Planner --> TaskEngine
        Executor --> Tools
        Planner --> Memory
    end

    subgraph Data["SQLite / PostgreSQL"]
        DB[(users, workflows, steps, logs, reminders, documents, integrations)]
    end

    subgraph External["Integrations"]
        Google[Google Calendar / Gmail / Docs]
        Notion[Notion API]
        Slack[Slack API]
        Zapier[Zapier Webhooks]
        LLM[Groq / Gemini LLM]
    end

    Frontend -->|HTTP / SSE| API
    Backend --> DB
    Tools --> External
    TaskEngine --> LLM
```

## Tech Stack

| Layer | Technologies |
|-------|-------------|
| Frontend | React 18, TypeScript, Tailwind CSS, ShadCN-style UI, Zustand, Vite |
| Backend | FastAPI, async SQLAlchemy, Pydantic, JWT |
| AI | LangChain, LangGraph-ready agents, Groq/Gemini, structured outputs |
| Database | SQLite (PostgreSQL-ready via `DATABASE_URL`) |
| DevOps | Docker Compose, loguru logging |

## Project Structure

```
project/
├── backend/
│   ├── app/
│   │   ├── api/v1/       # REST routes
│   │   ├── agents/       # Planner, Executor, Validator, Communication
│   │   ├── auth/         # JWT security
│   │   ├── models/       # SQLAlchemy ORM
│   │   ├── services/     # LLM, task engine, memory, encryption
│   │   ├── tools/        # Gmail, Calendar, Docs, Slack, Notion, Zapier
│   │   └── workflows/  # Orchestrator
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   └── src/              # Pages, components, store, services
├── docker/
├── tests/
└── docker-compose.yml
```

## Quick Start (Local)

### Prerequisites

- Python 3.11+
- Node.js 20+
- (Optional) Groq or Gemini API key for live LLM

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
copy .env.example .env          # edit keys as needed
python scripts/seed_demo.py
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173** and sign in with:

- **Email:** `demo@doitforme.app`
- **Password:** `demo12345`

### Docker

```bash
docker compose up --build
```

## Example User Flows

### Flow 1: Schedule + Email

**Prompt:** `Schedule an interview tomorrow and email the candidate.`

1. **Planner** parses intent → `schedule_meeting` + `send_email`
2. **Executor** creates calendar event and drafts/sends email
3. **Validator** checks step outputs
4. **Communication** agent returns user-friendly summary

### Flow 2: Project Report

**Prompt:** `Create a project report from today's meeting notes and export as PDF.`

1. Parses → `create_document` with `format: pdf`
2. Generates PDF via ReportLab in `backend/data/documents/`
3. Stores document metadata in database

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/auth/register` | Register user |
| POST | `/api/v1/auth/login` | JWT login |
| GET | `/api/v1/auth/me` | Current user |
| POST | `/api/v1/chat` | Chat + workflow (SSE stream) |
| GET | `/api/v1/workflows` | Workflow history |
| POST | `/api/v1/workflows` | Create & run workflow |
| GET | `/api/v1/analytics/dashboard` | Dashboard stats |
| GET | `/api/v1/integrations/tools` | Available tools |

## Configuration

Set in `backend/.env`:

| Variable | Purpose |
|----------|---------|
| `GROQ_API_KEY` | Groq LLM (set `LLM_PROVIDER=groq`) |
| `GEMINI_API_KEY` | Google Gemini |
| `LLM_PROVIDER` | `groq`, `gemini`, or `mock` (offline demo) |
| `GOOGLE_CLIENT_ID/SECRET` | OAuth for Calendar/Gmail |
| `SLACK_BOT_TOKEN` | Slack notifications |
| `NOTION_API_KEY` | Notion pages |
| `ZAPIER_WEBHOOK_URL` | Zapier triggers |

Without API keys, the app runs in **mock mode** with rule-based planning and simulated integrations.

## Screenshots

> 1. Login page — glassmorphism dark UI <img width="731" height="428" alt="image" src="https://github.com/user-attachments/assets/7f16d7b1-c0c2-4184-8803-a9607bd63a5a" />

> 2. Chat with workflow plan sidebar and execution timeline <img width="686" height="399" alt="image" src="https://github.com/user-attachments/assets/25192be1-fb79-4d2b-a6f1-62f8f87a8205" />

> 3. Dashboard analytics widgets <img width="731" height="428" alt="image" src="https://github.com/user-attachments/assets/6d6f1067-c30c-4bc4-9a0a-c4ccc935a00b" />

> 4. Integrations — Connected Services & Available Tools
<img width="674" height="388" alt="image" src="https://github.com/user-attachments/assets/64f01225-9e00-4279-9d7b-c16b0de92b8c" />



Placeholder paths: `docs/screenshots/login.png`, `chat.png`, `dashboard.png`

## Testing

```bash
cd backend
pip install -r requirements.txt
pytest ../tests -v
```

## Security

- JWT authentication with refresh tokens
- Bcrypt password hashing
- Fernet encryption for stored integration credentials
- API keys only in backend `.env` — never exposed to frontend
- RBAC-ready (`user` / `admin` roles)

## Presentation Highlights

- **Multi-agent orchestration** (Plan → Execute → Validate → Communicate)
- **Structured workflow JSON** from natural language
- **Modular tool adapters** (SOLID `BaseTool` pattern)
- **Streaming SSE** chat with live execution logs
- **Production patterns**: async-first, typed schemas, Docker, migrations-ready DB

## License

MIT — suitable for internship and portfolio use.
