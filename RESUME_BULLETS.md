# Resume Bullets — LLM Monitoring Platform

Choose the option that best fits the role you're targeting.

---

## Option A — Engineering-focused (Backend / Full-Stack)

- Built a **production-grade LLM observability platform** (FastAPI + React) that proxies requests to Anthropic, OpenAI, and Google Gemini, tracking per-request cost and latency with sub-millisecond overhead via Redis SHA-256 caching
- Designed an **async Python backend** (SQLAlchemy 2.0 + asyncpg + Alembic) exposing 6 analytics endpoints with PostgreSQL window functions (`PERCENTILE_CONT`) for real-time P50/P95/P99 latency percentiles across 2,000+ tracked requests
- Implemented **model name normalization** with regex date-suffix stripping and longest-prefix matching to accurately resolve versioned model IDs (e.g., `claude-sonnet-4-20250514`) to pricing entries, fixing silent $0-cost calculation bugs
- Engineered a **React dashboard** (Vite + Tailwind CSS v4 + Recharts) with 30-day cost trends, provider/model breakdown, and one-click PDF export via html2canvas + jsPDF

---

## Option B — Product/Impact-focused (Senior / Leadership)

- Shipped an **end-to-end LLM cost observability tool** from zero to production in a single sprint, enabling engineering teams to track, attribute, and optimize API spend across three major AI providers (Anthropic, OpenAI, Google)
- Reduced redundant LLM API calls by implementing a **Redis response cache** keyed on SHA-256 prompt hashes, with configurable TTL — directly translating to API cost savings at scale
- Built a **realistic demo data pipeline** seeding 2,000 requests with business-hour weighting, weekend patterns, and synthetic traffic spikes, enabling confident stakeholder demos without production data exposure
- Delivered a **polished analytics dashboard** with real-time refresh, PDF export, and responsive design — reducing time-to-insight for LLM cost reviews from hours (manual log parsing) to seconds

---

## Option C — Concise one-liner (for skills section or project list)

**LLM Monitoring Platform** — Full-stack observability tool (FastAPI · React · PostgreSQL · Redis) tracking cost and latency across Anthropic, OpenAI, and Gemini APIs in real time; features P50/P95/P99 analytics, Redis caching, and one-click PDF export. [[GitHub](https://github.com/likhiththondamanati/llm-monitoring-platform)]

---

## Skills demonstrated (for ATS / keyword matching)

`Python` `FastAPI` `SQLAlchemy` `asyncpg` `Alembic` `PostgreSQL` `Redis` `React` `Vite` `Tailwind CSS` `Recharts` `Docker` `REST API design` `async/await` `LLM APIs` `Anthropic` `OpenAI` `Google Gemini` `observability` `cost analytics` `PDF generation`
