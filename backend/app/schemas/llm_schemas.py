from pydantic import BaseModel


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    provider: str
    model: str
    messages: list[ChatMessage]
    max_tokens: int = 1000


class ChatCompletionResponse(BaseModel):
    text: str
    tokens_in: int
    tokens_out: int
    cost_usd: float
    latency_ms: int
    cached: bool
