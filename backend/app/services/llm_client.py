import asyncio

import anthropic
import google.generativeai as genai
from openai import AsyncOpenAI

from app.config import settings


class LLMClient:
    def __init__(self):
        self._anthropic = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
        self._openai = AsyncOpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None
        if settings.GOOGLE_API_KEY:
            genai.configure(api_key=settings.GOOGLE_API_KEY)
            self._google_ready = True
        else:
            self._google_ready = False

    async def complete(
        self,
        provider: str,
        model: str,
        messages: list,
        max_tokens: int = 1000,
    ) -> dict:
        if provider == "anthropic":
            return await self._with_retry(
                self._complete_anthropic, model, messages, max_tokens,
                retry_on=(anthropic.RateLimitError, anthropic.APIStatusError),
            )
        elif provider == "openai":
            return await self._with_retry(
                self._complete_openai, model, messages, max_tokens,
            )
        elif provider == "google":
            return await self._with_retry(
                self._complete_google, model, messages, max_tokens,
            )
        else:
            raise ValueError(f"Unsupported provider: {provider}")

    async def _with_retry(self, fn, *args, retry_on=(Exception,)):
        for attempt in range(3):
            try:
                return await fn(*args)
            except retry_on as e:
                if attempt == 2:
                    raise
                await asyncio.sleep(2 ** attempt)  # 1s, 2s

    async def _complete_anthropic(
        self, model: str, messages: list, max_tokens: int
    ) -> dict:
        response = await self._anthropic.messages.create(
            model=model,
            max_tokens=max_tokens,
            messages=messages,
        )
        return {
            "text": response.content[0].text,
            "tokens_in": response.usage.input_tokens,
            "tokens_out": response.usage.output_tokens,
            "model": response.model,
            "provider": "anthropic",
        }

    async def _complete_openai(
        self, model: str, messages: list, max_tokens: int
    ) -> dict:
        if self._openai is None:
            raise ValueError("OPENAI_API_KEY is not configured")
        response = await self._openai.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=max_tokens,
        )
        return {
            "text": response.choices[0].message.content,
            "tokens_in": response.usage.prompt_tokens,
            "tokens_out": response.usage.completion_tokens,
            "model": model,
            "provider": "openai",
        }

    async def _complete_google(
        self, model: str, messages: list, max_tokens: int
    ) -> dict:
        if not self._google_ready:
            raise ValueError("GOOGLE_API_KEY is not configured")

        # Strip models/ prefix if caller included it
        model_id = model.removeprefix("models/")

        # Use the last user message as the prompt
        prompt = messages[-1]["content"] if messages else ""

        gemini_model = genai.GenerativeModel(model_id)
        response = await asyncio.to_thread(
            gemini_model.generate_content,
            prompt,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=max_tokens,
            ),
        )

        text = response.text

        # Use actual token counts from usage_metadata when available
        usage = getattr(response, "usage_metadata", None)
        if usage and getattr(usage, "prompt_token_count", None):
            tokens_in = usage.prompt_token_count
            tokens_out = usage.candidates_token_count or int(len(text.split()) * 1.3)
        else:
            tokens_in = int(len(prompt.split()) * 1.3)
            tokens_out = int(len(text.split()) * 1.3)

        return {
            "text": text,
            "tokens_in": tokens_in,
            "tokens_out": tokens_out,
            "model": model_id,
            "provider": "google",
        }


llm_client = LLMClient()
