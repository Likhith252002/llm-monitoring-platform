from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.analytics import router as analytics_router
from app.api.proxy import router as proxy_router
from app.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await init_db()
    except Exception as e:
        print(f"WARNING: Database init failed (is PostgreSQL running?): {e}")
    yield


app = FastAPI(title="LLM Monitoring Platform", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:5175",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(proxy_router)
app.include_router(analytics_router)


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
