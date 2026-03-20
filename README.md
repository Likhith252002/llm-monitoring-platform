# LLM Monitoring Platform

> **Production-grade observability for LLM APIs** — track cost, latency, and usage across Anthropic, OpenAI, and Google Gemini in real time.

![Dashboard Preview](assets/dashboard-cost.png)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.13-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61dafb)](https://react.dev)

---

## Features

| Feature | Details |
|---------|---------|
| **Multi-provider proxy** | Drop-in `/v1/chat/completions` endpoint routing to Anthropic, OpenAI, or Google Gemini |
| **Real-time cost tracking** | Per-request USD cost with token-level pricing for 12+ models |
| **Redis caching** | SHA-256 prompt hashing; identical requests served from cache |
| **Latency analytics** | P50/P95/P99 percentiles via PostgreSQL window functions |
| **Interactive dashboard** | React + Recharts with 30-day trends, model/provider breakdown |
| **PDF export** | One-click dashboard export via html2canvas + jsPDF |
| **Demo data seeder** | 2,000 realistic requests with business-hour patterns and spike simulation |

---

## Architecture

```
┌─────────────┐     POST /v1/chat/completions      ┌──────────────────┐
│   Client    │ ─────────────────────────────────► │  FastAPI Proxy   │
└─────────────┘                                     └────────┬─────────┘
                                                             │
                              ┌──────────────────────────────┼──────────────────────────┐
                              │                              │                           │
                         ┌────▼─────┐              ┌────────▼───────┐         ┌─────────▼──────┐
                         │  Redis   │              │  Anthropic /   │         │   PostgreSQL   │
                         │  Cache   │              │  OpenAI /      │         │   (metrics)    │
                         └──────────┘              │  Google Gemini │         └────────────────┘
                                                   └────────────────┘

┌─────────────────────────────────────────────┐
│           React Dashboard (Vite)            │
│  Cost Trends · Model Breakdown · Latency    │
│  P50/P95/P99 · Request Volume · PDF Export  │
└─────────────────────────────────────────────┘
```

---

## Tech Stack

**Backend**
- Python 3.13, FastAPI 0.115, Uvicorn
- SQLAlchemy 2.0 (async) + asyncpg + Alembic
- Redis (redis.asyncio) for response caching
- Anthropic SDK, OpenAI SDK, google-generativeai

**Frontend**
- React 18, Vite, Tailwind CSS v4
- Recharts (LineChart, BarChart, PieChart)
- lucide-react, html2canvas, jsPDF, axios

**Infrastructure**
- Docker Compose (PostgreSQL 16 + Redis 7.2)

---

## Quick Start

### Prerequisites

- Python 3.13+
- Node.js 18+
- Docker Desktop

### 1. Clone & configure

```bash
git clone https://github.com/likhiththondamanati/llm-monitoring-platform.git
cd llm-monitoring-platform
cp backend/.env.example backend/.env
# Edit backend/.env — add your API keys
```

### 2. Start infrastructure

```bash
docker-compose up -d
```

### 3. Backend

```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### 4. Frontend

```bash
cd frontend
npm install
npm run dev          # http://localhost:5173
```

### 5. Seed demo data (optional)

```bash
cd backend
python ../scripts/seed_demo_data.py
```

---

## API Reference

### Proxy endpoint

```bash
POST /v1/chat/completions
Content-Type: application/json

{
  "model": "claude-sonnet-4-20250514",   # or gpt-4o, gemini-2.5-flash
  "messages": [{"role": "user", "content": "Hello!"}],
  "provider": "anthropic"                # anthropic | openai | google
}
```

Response includes `cached: true/false`, `cost_usd`, `latency_ms`, and the full model response.

### Analytics endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /api/analytics/cost/summary` | 30-day totals and averages |
| `GET /api/analytics/cost/trends?days=30` | Daily cost time series |
| `GET /api/analytics/cost/by-model` | Cost breakdown by model |
| `GET /api/analytics/cost/by-provider` | Cost + request % by provider |
| `GET /api/analytics/performance/latency` | P50/P95/P99 + min/avg/max |
| `GET /api/analytics/requests/volume?hours=24` | Hourly request volume |
| `GET /health` | Health check |

---

## Configuration

`backend/.env`:

```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5433/llm_monitoring
REDIS_URL=redis://localhost:6379
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-proj-...      # optional
GOOGLE_API_KEY=AIzaSy...        # optional
```

---

## Project Structure

```
llm-monitoring-platform/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── analytics.py     # 6 analytics endpoints
│   │   │   └── proxy.py         # LLM proxy + caching
│   │   ├── models/
│   │   │   └── llm_request.py   # SQLAlchemy model
│   │   ├── services/
│   │   │   ├── cache_manager.py
│   │   │   ├── cost_calculator.py
│   │   │   └── llm_client.py
│   │   ├── config.py
│   │   ├── database.py
│   │   └── main.py
│   ├── alembic/                 # DB migrations
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── CostDashboard.jsx
│   │   │   ├── Footer.jsx
│   │   │   ├── Navigation.jsx
│   │   │   └── PerformancePanel.jsx
│   │   ├── hooks/
│   │   │   └── useMetrics.js
│   │   ├── utils/
│   │   │   ├── exportDashboard.js
│   │   │   └── formatters.js
│   │   ├── App.jsx
│   │   └── index.css
│   ├── package.json
│   └── vite.config.js
├── scripts/
│   └── seed_demo_data.py
├── docker-compose.yml
└── README.md
```

---

## Screenshots

| Cost Dashboard | Performance Panel |
|---|---|
| ![Cost](assets/dashboard-cost.png) | ![Performance](assets/dashboard-performance.png) |

---

## License

MIT © 2026 [Likhith Thondamanati](https://github.com/likhiththondamanati)
