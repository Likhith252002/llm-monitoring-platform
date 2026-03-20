"""
Seed 2000 realistic LLM requests over the last 30 days.
Run from project root:  python scripts/seed_demo_data.py
"""

import asyncio
import random
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

# ── make app importable ──────────────────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.database import AsyncSessionLocal, init_db          # noqa: E402
from app.models.llm_request import LLMRequest               # noqa: E402
from app.services.cost_calculator import calculate_cost     # noqa: E402

# ── configuration ────────────────────────────────────────────────────────────
TOTAL_REQUESTS = 2000
DAYS = 30
SEED = 42

random.seed(SEED)

# Provider weights  (sums to 1)
PROVIDERS = [
    ("anthropic", 0.60),
    ("openai",    0.30),
    ("google",    0.10),
]

# Models per provider with relative weights
MODELS = {
    "anthropic": [
        ("claude-sonnet-4-20250514", 0.90),
        ("claude-opus-4-20250514",   0.10),
    ],
    "openai": [
        ("gpt-4-turbo", 0.80),
        ("gpt-4o",      0.20),
    ],
    "google": [
        ("gemini-1.5-pro",   0.70),
        ("gemini-1.5-flash", 0.30),
    ],
}

# Base latency (ms): mean, std
LATENCY = {
    "anthropic": (1800, 600),
    "openai":    (2200, 700),
    "google":    (1500, 500),
}

ENDPOINTS = [
    ("/chat/completions", 0.60),
    ("/summarize",        0.20),
    ("/analyze",          0.15),
    ("/translate",        0.05),
]


# ── helpers ──────────────────────────────────────────────────────────────────
def weighted_choice(options):
    items, weights = zip(*options)
    return random.choices(items, weights=weights, k=1)[0]


def clamp(value, lo, hi):
    return max(lo, min(hi, int(value)))


def generate_tokens(long_output=False):
    tokens_in = clamp(random.gauss(500, 300), 50, 3000)
    if long_output:
        tokens_out = clamp(random.gauss(5000, 1500), 3000, 8000)
    else:
        tokens_out = clamp(random.gauss(800, 400), 100, 4000)
    return tokens_in, tokens_out


def generate_latency(provider, tokens_out):
    mean, std = LATENCY[provider]
    # Slightly longer for more output tokens
    adjusted_mean = mean + tokens_out * 0.2
    lat = clamp(random.gauss(adjusted_mean, std), 200, 20000)
    # 2% spike
    if random.random() < 0.02:
        lat = clamp(random.uniform(8000, 15000), 8000, 15000)
    return lat


def hour_weight(hour):
    """Business-hours bell curve (EST, i.e. UTC-5 → peak 14-22 UTC)."""
    if 14 <= hour <= 22:   # 9am-5pm EST
        return 3.0
    if 9 <= hour <= 23:
        return 1.5
    return 0.4


def day_weight(ts):
    """Weekend dip + day-15 spike."""
    weekday = ts.weekday()   # 0=Mon, 6=Sun
    w = 0.70 if weekday >= 5 else 1.0
    # Day 15 from start = feature-launch spike
    start = NOW - timedelta(days=DAYS)
    if abs((ts - start).days - 15) == 0:
        w *= 3.0
    return w


def random_timestamp(day_offset):
    """Return a timezone-aware UTC timestamp within the given day offset."""
    base = NOW - timedelta(days=DAYS - day_offset)
    base = base.replace(hour=0, minute=0, second=0, microsecond=0)
    # Rejection-sample to respect hour weights
    for _ in range(50):
        hour = random.randint(0, 23)
        if random.random() < hour_weight(hour) / 3.0:
            minute = random.randint(0, 59)
            second = random.randint(0, 59)
            return base.replace(hour=hour, minute=minute, second=second)
    return base.replace(hour=14)   # fallback to noon EST


# ── main ─────────────────────────────────────────────────────────────────────
NOW = datetime.now(timezone.utc)


async def seed():
    print(f"Seeding {TOTAL_REQUESTS} requests over {DAYS} days …\n")

    # Build weighted day list respecting weekend-dip + spike
    days = list(range(DAYS))
    day_weights = []
    for d in days:
        ts = NOW - timedelta(days=DAYS - d)
        day_weights.append(day_weight(ts))

    # Pre-sample all day offsets at once
    sampled_days = random.choices(days, weights=day_weights, k=TOTAL_REQUESTS)
    sampled_days.sort()   # roughly chronological

    counters   = defaultdict(int)
    costs      = defaultdict(float)
    total_tokens_in  = 0
    total_tokens_out = 0
    total_latency    = 0

    async with AsyncSessionLocal() as session:
        batch = []
        for i, day_offset in enumerate(sampled_days):
            provider = weighted_choice(PROVIDERS)
            model    = weighted_choice(MODELS[provider])
            long_out = random.random() < 0.05
            tokens_in, tokens_out = generate_tokens(long_out)
            latency   = generate_latency(provider, tokens_out)
            cost      = calculate_cost(provider, model, tokens_in, tokens_out)
            ts        = random_timestamp(day_offset)

            record = LLMRequest(
                timestamp   = ts,
                provider    = provider,
                model       = model,
                tokens_in   = tokens_in,
                tokens_out  = tokens_out,
                cost_usd    = cost,
                latency_ms  = latency,
                created_at  = ts,
            )
            batch.append(record)

            counters[provider]  += 1
            costs[provider]     += cost
            total_tokens_in     += tokens_in
            total_tokens_out    += tokens_out
            total_latency       += latency

            if (i + 1) % 100 == 0:
                session.add_all(batch)
                await session.commit()
                batch.clear()
                print(f"  [{i + 1:>4}/{TOTAL_REQUESTS}] inserted …")

        if batch:
            session.add_all(batch)
            await session.commit()

    # ── summary ──────────────────────────────────────────────────────────────
    total = sum(counters.values())
    total_cost = sum(costs.values())
    start_date = (NOW - timedelta(days=DAYS)).strftime("%Y-%m-%d")
    end_date   = NOW.strftime("%Y-%m-%d")

    print(f"\n{'─' * 55}")
    print(f"  Seed complete: {total} requests  ({start_date} → {end_date})")
    print(f"{'─' * 55}")
    print(f"  {'Provider':<12} {'Requests':>9}  {'Cost':>12}  {'%':>6}")
    print(f"  {'─'*12}  {'─'*9}  {'─'*12}  {'─'*6}")
    for prov in ("anthropic", "openai", "google"):
        n = counters[prov]
        c = costs[prov]
        pct = n / total * 100
        print(f"  {prov:<12} {n:>9,}  ${c:>11.4f}  {pct:>5.1f}%")
    print(f"  {'─'*12}  {'─'*9}  {'─'*12}  {'─'*6}")
    print(f"  {'TOTAL':<12} {total:>9,}  ${total_cost:>11.4f}")
    print(f"\n  Avg tokens in : {total_tokens_in  / total:,.0f}")
    print(f"  Avg tokens out: {total_tokens_out / total:,.0f}")
    print(f"  Avg latency   : {total_latency    / total:,.0f} ms")
    print(f"  Avg cost      : ${total_cost      / total:.6f}")
    print(f"{'─' * 55}\n")


async def main():
    await init_db()
    await seed()


if __name__ == "__main__":
    asyncio.run(main())
