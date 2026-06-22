"""Token estimator — estimates token counts for LLM budget management."""

from __future__ import annotations


# Approximate tokens per character for different content types
_TOKENS_PER_CHAR = {
    "code": 0.30,      # Code has more tokens per char (symbols, keywords)
    "markdown": 0.22,   # Markdown is moderate
    "plain": 0.25,      # Plain text average
    "json": 0.28,       # JSON has many structural characters
}


def estimate_tokens(text: str, content_type: str = "plain") -> int:
    """Estimate token count for a text string.

    Uses character-based heuristics calibrated for common content types.
    This is a rough estimate for budget planning, not exact tokenization.

    Args:
        text: Text to estimate tokens for.
        content_type: Type of content: "code", "markdown", "plain", "json".

    Returns:
        Estimated token count.
    """
    if not text:
        return 0

    chars_per_token = _TOKENS_PER_CHAR.get(content_type, 0.25)
    return int(len(text) * chars_per_token)


def estimate_messages_tokens(messages: list[dict[str, str]]) -> int:
    """Estimate total tokens for a list of chat messages.

    Adds overhead per message for role/formatting tokens.

    Args:
        messages: List of message dicts with "role" and "content".

    Returns:
        Estimated total token count.
    """
    total = 0
    for msg in messages:
        content = msg.get("content", "")
        # Each message has ~4 tokens overhead for role/formatting
        total += 4
        total += estimate_tokens(content)
    return total


def fits_in_context(
    system_prompt: str,
    user_prompt: str,
    max_context_tokens: int = 128000,
    reserve_for_response: int = 4000,
) -> bool:
    """Check if a prompt fits within the LLM context window.

    Args:
        system_prompt: System prompt text.
        user_prompt: User prompt text.
        max_context_tokens: Maximum context window size.
        reserve_for_response: Tokens to reserve for the response.

    Returns:
        True if the prompt fits within the budget.
    """
    system_tokens = estimate_tokens(system_prompt)
    user_tokens = estimate_tokens(user_prompt)
    total = system_tokens + user_tokens + reserve_for_response
    return total <= max_context_tokens


def remaining_budget(
    system_prompt: str,
    user_prompt: str,
    max_context_tokens: int = 128000,
    reserve_for_response: int = 4000,
) -> int:
    """Calculate remaining token budget after accounting for prompts.

    Args:
        system_prompt: System prompt text.
        user_prompt: User prompt text.
        max_context_tokens: Maximum context window size.
        reserve_for_response: Tokens to reserve for the response.

    Returns:
        Number of tokens remaining in budget.
    """
    system_tokens = estimate_tokens(system_prompt)
    user_tokens = estimate_tokens(user_prompt)
    used = system_tokens + user_tokens + reserve_for_response
    return max(0, max_context_tokens - used)
