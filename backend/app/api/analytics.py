from datetime import date, datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.llm_request import LLMRequest

router = APIRouter(prefix="/api/analytics")


# ---------------------------------------------------------------------------
# GET /api/analytics/cost/summary
# ---------------------------------------------------------------------------
@router.get("/cost/summary")
async def cost_summary(
    start_date: date | None = None,
    end_date: date | None = None,
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    start = datetime(start_date.year, start_date.month, start_date.day, tzinfo=timezone.utc) if start_date else now - timedelta(days=30)
    end = datetime(end_date.year, end_date.month, end_date.day, 23, 59, 59, tzinfo=timezone.utc) if end_date else now

    result = await db.execute(
        text("""
            SELECT
                COALESCE(SUM(cost_usd), 0)   AS total_cost,
                COUNT(*)                      AS total_requests
            FROM llm_requests
            WHERE timestamp BETWEEN :start AND :end
        """),
        {"start": start, "end": end},
    )
    row = result.mappings().one()
    total_cost = float(row["total_cost"])
    total_requests = int(row["total_requests"])
    avg = round(total_cost / total_requests, 6) if total_requests else 0.0

    return {
        "total_cost": round(total_cost, 6),
        "total_requests": total_requests,
        "avg_cost_per_request": avg,
    }


# ---------------------------------------------------------------------------
# GET /api/analytics/cost/trends?days=30
# ---------------------------------------------------------------------------
@router.get("/cost/trends")
async def cost_trends(
    days: int = 30,
    db: AsyncSession = Depends(get_db),
):
    since = datetime.now(timezone.utc) - timedelta(days=days)

    result = await db.execute(
        text("""
            SELECT
                (timestamp AT TIME ZONE 'UTC')::date AS day,
                COALESCE(SUM(cost_usd), 0)           AS cost,
                COUNT(*)                             AS requests
            FROM llm_requests
            WHERE timestamp >= :since
            GROUP BY day
            ORDER BY day ASC
        """),
        {"since": since},
    )
    rows = result.mappings().all()
    return [
        {
            "date": str(r["day"]),
            "cost": round(float(r["cost"]), 6),
            "requests": int(r["requests"]),
        }
        for r in rows
    ]


# ---------------------------------------------------------------------------
# GET /api/analytics/cost/by-model
# ---------------------------------------------------------------------------
@router.get("/cost/by-model")
async def cost_by_model(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        text("""
            SELECT
                provider,
                model,
                COALESCE(SUM(cost_usd), 0) AS cost,
                COUNT(*)                   AS requests
            FROM llm_requests
            GROUP BY provider, model
            ORDER BY cost DESC
        """)
    )
    rows = result.mappings().all()
    return [
        {
            "provider": r["provider"],
            "model": r["model"],
            "cost": round(float(r["cost"]), 6),
            "requests": int(r["requests"]),
            "avg_cost": round(float(r["cost"]) / int(r["requests"]), 6) if r["requests"] else 0.0,
        }
        for r in rows
    ]


# ---------------------------------------------------------------------------
# GET /api/analytics/cost/by-provider
# ---------------------------------------------------------------------------
@router.get("/cost/by-provider")
async def cost_by_provider(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        text("""
            SELECT
                provider,
                COALESCE(SUM(cost_usd), 0) AS cost,
                COUNT(*)                   AS requests
            FROM llm_requests
            GROUP BY provider
            ORDER BY cost DESC
        """)
    )
    rows = result.mappings().all()
    total = sum(float(r["cost"]) for r in rows) or 1.0  # avoid div-by-zero
    return [
        {
            "provider": r["provider"],
            "cost": round(float(r["cost"]), 6),
            "requests": int(r["requests"]),
            "percentage": round(float(r["cost"]) / total * 100, 2),
        }
        for r in rows
    ]


# ---------------------------------------------------------------------------
# GET /api/analytics/performance/latency
# ---------------------------------------------------------------------------
@router.get("/performance/latency")
async def latency_stats(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        text("""
            SELECT
                PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY latency_ms) AS p50,
                PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY latency_ms) AS p95,
                PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY latency_ms) AS p99,
                AVG(latency_ms)                                           AS avg,
                MIN(latency_ms)                                           AS min,
                MAX(latency_ms)                                           AS max
            FROM llm_requests
        """)
    )
    row = result.mappings().one()
    return {
        "p50": int(row["p50"] or 0),
        "p95": int(row["p95"] or 0),
        "p99": int(row["p99"] or 0),
        "avg": round(float(row["avg"] or 0), 2),
        "min": int(row["min"] or 0),
        "max": int(row["max"] or 0),
    }


# ---------------------------------------------------------------------------
# GET /api/analytics/requests/volume?hours=24
# ---------------------------------------------------------------------------
@router.get("/requests/volume")
async def request_volume(
    hours: int = 24,
    db: AsyncSession = Depends(get_db),
):
    since = datetime.now(timezone.utc) - timedelta(hours=hours)

    result = await db.execute(
        text("""
            SELECT
                date_trunc('hour', timestamp AT TIME ZONE 'UTC') AS hour,
                COUNT(*) AS requests
            FROM llm_requests
            WHERE timestamp >= :since
            GROUP BY hour
            ORDER BY hour ASC
        """),
        {"since": since},
    )
    rows = result.mappings().all()
    return [
        {
            "hour": r["hour"].strftime("%Y-%m-%d %H:00"),
            "requests": int(r["requests"]),
        }
        for r in rows
    ]
