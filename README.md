# BuildWise AI — Intelligent Home & Industrial Construction Planner

> *"From Your Dream to Your Blueprint. From Your Budget to Your Building."*

BuildWise AI is a full-stack planning, architectural concepting, cost estimation, Vastu/Panchanga, GIS location intelligence, financial analysis, and construction project management platform.

## Architecture

- **Frontend**: Next.js 14 (TypeScript), Tailwind CSS, Framer Motion, Recharts, React Hook Form + Zod
- **Backend**: Python 3.12 + FastAPI, SQLAlchemy 2.0, Pydantic v2, PyJWT + bcrypt, SlowAPI rate limiting, ReportLab (PDF), OpenPyXL (Excel)
- **Database**: PostgreSQL + PostGIS (Docker/Production) with automatic SQLite local fallback for instant local development
- **AI / Integrations**: Optional Gemini API (`GEMINI_API_KEY`), OpenAI (`OPENAI_API_KEY`), and Google Maps Platform (`GOOGLE_MAPS_API_KEY`), with transparent local/fallback engines when keys are unset

## Quick Local Run

### 1. Backend
```bash
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 2. Frontend
```bash
cd frontend
npm run dev
```

Open `http://localhost:3000` and click **Instant Demo Workspace** (`demo@buildwise.ai` / `BuildWise@2026`).

## Docker Compose (PostgreSQL + PostGIS + Redis + FastAPI + Next.js)
```bash
cp .env.example .env
docker compose up --build
```

## Important Engineering & Cultural Disclaimer
BuildWise AI is a planning and decision-support tool—not a substitute for licensed architectural, structural, geotechnical, electrical, fire-safety, or legal services. AI-generated designs are conceptual only. Vastu and Panchanga outputs are cultural guidance and must never compromise structural safety, sanitation, ventilation, fire exits, or building codes.
