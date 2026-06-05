# Interview Forge ⚡

AI-powered technical interview question generator. Built for hiring managers and tech leads who want questions that reveal *how candidates think*, not what they've memorized.

\---

## What it does

* Generates role-specific questions across three types: **technical**, **behavioral**, **system-design**
* Difficulty calibration: easy / medium / hard
* Tech-stack awareness — questions are grounded in your actual tooling
* Focus area targeting (e.g. "emphasize concurrency and database internals")
* Caches identical requests via Redis — instant on repeat hits
* Persists all question sets to PostgreSQL for history and reuse
* 50+ unique variants per role to prevent candidate memorization

\---

## Stack

|Layer|Tech|
|-|-|
|LLM|Claude (Anthropic) via `anthropic` SDK|
|Backend|FastAPI + SQLAlchemy async + Alembic|
|Cache|Redis|
|Database|PostgreSQL|
|Frontend|React 18 + Vite + TypeScript|
|Infra|Docker + Docker Compose|

\---

## Project structure

```
interview-forge/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/   # questions.py, health.py
│   │   ├── core/               # config, database, cache
│   │   ├── models/             # SQLAlchemy ORM models
│   │   ├── prompts/            # LLM prompt templates
│   │   ├── schemas/            # Pydantic request/response models
│   │   ├── services/           # llm\_service, question\_service
│   │   └── main.py
│   ├── alembic/                # DB migrations
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/         # GeneratorForm, QuestionCard, Loader
│   │   ├── lib/api.ts          # Axios API client
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── styles.css
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── docker-compose.yml
└── .github/workflows/ci.yml
```

\---

## Getting started

### Step 1 — Prerequisites (one-time setup)

You need three things installed on your computer:

1. **Docker Desktop** — [Download here](https://www.docker.com/products/docker-desktop/)

   * After installing, open it and leave it running in the background
2. **Git** — [Download here](https://git-scm.com/downloads)
3. **An Anthropic API key** — [Get one here](https://console.anthropic.com/)

> Think of Docker like a magic box that sets up the entire app — Python, Node.js, PostgreSQL, Redis — automatically. You don't install any of those manually.

\---

### Step 2 — Download the project

Open a terminal (on Mac: press `Cmd+Space`, type "Terminal", hit Enter. On Windows: search "Command Prompt"):

```bash
# Navigate to wherever you keep projects
cd \~/Desktop

# Clone the repo (or just copy the folder here)
git clone https://github.com/YOUR\_USERNAME/interview-forge.git
cd interview-forge
```

\---

### Step 3 — Add your API key

```bash
# Copy the example env file
cp backend/.env.example backend/.env
```

Now open `backend/.env` in any text editor (Notepad, VS Code, anything) and replace `sk-ant-your-key-here` with your actual Anthropic API key:

```
ANTHROPIC\_API\_KEY=sk-ant-api03-xxxxxxxxxxxxxxxx
```

Save the file.

\---

### Step 4 — Start everything

```bash
docker compose up --build
```

This will:

1. Download all dependencies (first run takes \~3–5 minutes)
2. Start PostgreSQL and Redis
3. Run database migrations automatically
4. Start the backend API on port 8000
5. Build and serve the frontend on port 3000

\---

### Step 5 — Open the app

Go to **http://localhost:3000** in your browser. That's it.

The API docs (Swagger UI) are at **http://localhost:8000/docs**.

\---

## Stopping the app

```bash
# Stop everything (keeps your database data)
docker compose down

# Stop everything AND delete all saved data
docker compose down -v
```

\---

## Running locally without Docker (development)

**Backend:**

```bash
cd backend

# Create a virtual environment
python -m venv venv
source venv/bin/activate        # Mac/Linux
# venv\\Scripts\\activate         # Windows

pip install -r requirements.txt

# You need PostgreSQL and Redis running locally for this path
# Easiest: just run db and redis via docker, backend locally:
docker compose up db redis -d

export ANTHROPIC\_API\_KEY=sk-ant-...
export DATABASE\_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/interviewforge
export REDIS\_URL=redis://localhost:6379/0

alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

**Frontend:**

```bash
cd frontend
npm install
npm run dev
# Opens at http://localhost:5173
```

\---

## Running tests

```bash
cd backend
pip install pytest pytest-asyncio
pytest
```

\---

## Deploying to production

### Option A — Any VPS (DigitalOcean, Hetzner, AWS EC2)

```bash
# On your server
git clone https://github.com/YOUR\_USERNAME/interview-forge.git
cd interview-forge
cp backend/.env.example backend/.env
# Edit .env with your real API key and a strong DB password

# Add this to docker-compose.yml under backend → environment:
# CORS\_ORIGINS=\["https://yourdomain.com"]

docker compose -f docker-compose.yml up -d --build
```

Point your domain's DNS A record to the server IP. Add Nginx or Caddy in front for HTTPS.

### Option B — Railway.app (easiest, free tier available)

1. Push the repo to GitHub
2. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub
3. Add `ANTHROPIC\_API\_KEY` in the environment variables panel
4. Railway auto-detects Docker and deploys

### Option C — Render.com

1. Create a Web Service pointing to `/backend` with Dockerfile
2. Create a Static Site pointing to `/frontend` with build command `npm run build` and publish dir `dist`
3. Add PostgreSQL and Redis from Render's add-ons
4. Set environment variables

\---

## API reference

### `POST /api/v1/questions/generate`

```json
{
  "role": "Senior Backend Engineer",
  "difficulty": "hard",
  "tech\_stack": "Python, FastAPI, PostgreSQL",
  "count": 10,
  "focus\_areas": \["system design", "concurrency"]
}
```

Returns a `QuestionSet` with `id`, `questions\[]`, `created\_at`.

### `GET /api/v1/questions/?role=Backend`

Returns paginated history of generated question sets, optionally filtered by role.

### `GET /api/v1/health`

Returns `{"status": "ok"}`.

\---

## Architecture decisions

**Why cache question sets in Redis?**
LLM calls take 3–8 seconds and cost money. The same role+difficulty+stack combination generates near-identical questions. MD5 hash of the request params as cache key gives 1-hour TTL for free repeat hits.

**Why JSONB for questions in Postgres?**
The question schema is intentionally flexible — follow\_ups, tags, type all vary by role. A flat JSONB column with a typed Pydantic layer above it is simpler than 4 normalized tables and performs fine at this scale.

**Why sync Anthropic client in async FastAPI?**
The `anthropic` SDK's sync client runs fine in FastAPI's threadpool via `asyncio.to\_thread` (or directly — FastAPI handles it). The async client would be cleaner for high concurrency; swap it in if you're running >50 concurrent generation requests.

\---

## Environment variables

|Variable|Required|Default|Description|
|-|-|-|-|
|`ANTHROPIC\_API\_KEY`|✅|—|Your Claude API key|
|`DATABASE\_URL`|✅|—|Postgres async URL|
|`REDIS\_URL`|✅|—|Redis connection URL|
|`CORS\_ORIGINS`|❌|localhost origins|Allowed frontend origins|
|`CACHE\_TTL`|❌|3600|Redis TTL in seconds|

\---

Built by [Harsh Thanki](https://linkedin.com/in/harsh-thanki-60ba41317)

