# LLM Monitoring Platform — Build Checklist

Use this to verify a clean setup on a new machine or after cloning from GitHub.

---

## Infrastructure

- [ ] Docker Desktop is running
- [ ] `docker-compose up -d` starts without errors
- [ ] PostgreSQL reachable: `psql postgresql://postgres:postgres@localhost:5433/llm_monitoring -c '\dt'`
- [ ] Redis reachable: `redis-cli -p 6379 ping` → `PONG`

## Backend

- [ ] Python 3.13+ installed: `python --version`
- [ ] Virtual environment created: `cd backend && python -m venv venv`
- [ ] Dependencies installed: `pip install -r requirements.txt` (no errors)
- [ ] `.env` file present with all required keys (see `.env.example`)
- [ ] Alembic migrations run: `alembic upgrade head`
- [ ] Server starts: `uvicorn app.main:app --reload --port 8000`
- [ ] Health check: `curl http://localhost:8000/health` → `{"status":"healthy"}`
- [ ] Proxy test (Anthropic): `curl -X POST http://localhost:8000/v1/chat/completions ...`
- [ ] Analytics endpoint: `curl http://localhost:8000/api/analytics/cost/summary`

## Frontend

- [ ] Node 18+ installed: `node --version`
- [ ] Dependencies installed: `cd frontend && npm install`
- [ ] Dev server starts: `npm run dev` → opens on `http://localhost:5173`
- [ ] Cost dashboard loads with data (or empty state if no requests yet)
- [ ] Performance panel loads with latency metrics
- [ ] Export PDF button generates a downloadable PDF

## Demo Data

- [ ] Seeder runs: `python scripts/seed_demo_data.py` (inserts 2,000 requests)
- [ ] Dashboard shows 30-day cost trends after seeding
- [ ] Provider breakdown shows Anthropic / OpenAI / Google bars

## GitHub

- [ ] `git init` run in project root
- [ ] `.gitignore` excludes `venv/`, `node_modules/`, `.env`, `*.log`
- [ ] `backend/.env.example` committed (no real API keys)
- [ ] Repository created on GitHub
- [ ] `git remote add origin https://github.com/likhiththondamanati/llm-monitoring-platform.git`
- [ ] `git push -u origin main`
- [ ] README renders correctly on GitHub (images, badges, tables)
- [ ] License shows as MIT on repository page

## Portfolio Polish

- [ ] Screenshots added to `assets/` folder
- [ ] README badges link to correct URLs
- [ ] Footer GitHub/LinkedIn links point to correct profiles
- [ ] Resume bullets updated with project URL
