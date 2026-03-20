import hashlib
import json
import time

from fastapi import APIRouter, BackgroundTasks, HTTPException

from app.database import AsyncSessionLocal
from app.models.llm_request import LLMRequest
from app.schemas.llm_schemas import ChatCompletionRequest, ChatCompletionResponse
from app.services.cache_manager import cache_manager
from app.services.cost_calculator import calculate_cost
from app.services.llm_client import llm_client

router = APIRouter()


def _hash_messages(messages: list) -> str:
    payload = json.dumps([m.model_dump() for m in messages], sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()


async def _save_request(
    provider: str,
    model: str,
    tokens_in: int,
    tokens_out: int,
    cost_usd: float,
    latency_ms: int,
) -> None:
    async with AsyncSessionLocal() as session:
        record = LLMRequest(
            provider=provider,
            model=model,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            cost_usd=cost_usd,
            latency_ms=latency_ms,
        )
        session.add(record)
        await session.commit()


@router.post("/v1/chat/completions", response_model=ChatCompletionResponse)
async def chat_completions(
    request: ChatCompletionRequest,
    background_tasks: BackgroundTasks,
) -> ChatCompletionResponse:
    prompt_hash = _hash_messages(request.messages)

    cached = await cache_manager.get_cached_response(prompt_hash)
    if cached is not None:
        return ChatCompletionResponse(**cached, cached=True)

    try:
        start = time.monotonic()
        result = await llm_client.complete(
            provider=request.provider,
            model=request.model,
            messages=[m.model_dump() for m in request.messages],
            max_tokens=request.max_tokens,
        )
        latency_ms = int((time.monotonic() - start) * 1000)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"LLM provider error: {e}")

    cost_usd = calculate_cost(
        provider=request.provider,
        model=request.model,
        tokens_in=result["tokens_in"],
        tokens_out=result["tokens_out"],
    )

    background_tasks.add_task(
        _save_request,
        provider=request.provider,
        model=result["model"],
        tokens_in=result["tokens_in"],
        tokens_out=result["tokens_out"],
        cost_usd=cost_usd,
        latency_ms=latency_ms,
    )

    response_data = {
        "text": result["text"],
        "tokens_in": result["tokens_in"],
        "tokens_out": result["tokens_out"],
        "cost_usd": cost_usd,
        "latency_ms": latency_ms,
    }
    await cache_manager.cache_response(prompt_hash, response_data)

    return ChatCompletionResponse(**response_data, cached=False)
