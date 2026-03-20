import logging
import re

logger = logging.getLogger(__name__)

# Pricing per 1M tokens: (input_price, output_price)
PRICING: dict[str, tuple[float, float]] = {
    # Anthropic
    "claude-sonnet-4": (3.0, 15.0),
    "claude-opus-4": (15.0, 75.0),
    # OpenAI
    "gpt-4-turbo": (10.0, 30.0),
    "gpt-4o": (2.5, 10.0),
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4": (10.0, 30.0),
    # Google (legacy)
    "gemini-1.5-pro": (1.25, 5.0),
    "gemini-1.5-flash": (0.075, 0.30),
    # Google (current)
    "gemini-2.0-flash": (0.10, 0.40),
    "gemini-2.0-flash-lite": (0.075, 0.30),
    "gemini-2.5-flash": (0.15, 0.60),
    "gemini-2.5-pro": (1.25, 10.0),
}

# Prefix → canonical model key (longest-prefix first to avoid short-circuit)
_PREFIX_MAP: list[tuple[str, str]] = [
    ("claude-opus-4", "claude-opus-4"),
    ("claude-sonnet-4", "claude-sonnet-4"),
    ("gpt-4o-mini", "gpt-4o-mini"),
    ("gpt-4o", "gpt-4o"),
    ("gpt-4-turbo", "gpt-4-turbo"),
    ("gpt-4", "gpt-4"),
    ("gemini-2.5-pro", "gemini-2.5-pro"),
    ("gemini-2.5-flash", "gemini-2.5-flash"),
    ("gemini-2.0-flash-lite", "gemini-2.0-flash-lite"),
    ("gemini-2.0-flash", "gemini-2.0-flash"),
    ("gemini-1.5-pro", "gemini-1.5-pro"),
    ("gemini-1.5-flash", "gemini-1.5-flash"),
]

_DATE_SUFFIX_RE = re.compile(r"-\d{8}$")


def _normalize_model(model: str) -> str:
    """Return canonical pricing key for a model name.

    Strips YYYYMMDD date suffixes (e.g. 'claude-sonnet-4-20250514' → 'claude-sonnet-4')
    then matches against known prefixes.
    """
    normalized = model.lower()
    normalized = _DATE_SUFFIX_RE.sub("", normalized)

    for prefix, key in _PREFIX_MAP:
        if normalized == prefix or normalized.startswith(prefix + "-"):
            return key

    return normalized


def calculate_cost(
    provider: str, model: str, tokens_in: int, tokens_out: int
) -> float:
    key = _normalize_model(model)
    pricing = PRICING.get(key)

    if pricing is None:
        logger.warning(
            "No pricing data for model '%s' (normalized: '%s'). Returning 0.0.",
            model,
            key,
        )
        return 0.0

    input_price, output_price = pricing
    cost = (tokens_in * input_price + tokens_out * output_price) / 1_000_000
    return round(cost, 6)
