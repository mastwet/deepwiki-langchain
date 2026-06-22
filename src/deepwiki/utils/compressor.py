"""Prompt compressor — intelligently compresses long prompts for LLM processing."""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

# Token estimation: ~4 chars per token (conservative for mixed content)
_CHARS_PER_TOKEN = 4


def estimate_tokens(text: str) -> int:
    """Estimate the number of tokens in a text string.

    Uses a simple character-based heuristic (~4 chars per token).
    This is a rough estimate suitable for budget checking.

    Args:
        text: Text to estimate.

    Returns:
        Estimated token count.
    """
    return len(text) // _CHARS_PER_TOKEN


def compress_content(
    content: str,
    max_tokens: int = 8000,
    preserve_start: int = 2000,
    preserve_end: int = 1000,
) -> str:
    """Compress content to fit within token budget.

    Strategy:
    1. If content fits, return as-is
    2. Preserve start and end portions
    3. Compress middle section by removing code blocks and reducing whitespace

    Args:
        content: Content to compress.
        max_tokens: Maximum token budget.
        preserve_start: Characters to preserve from start.
        preserve_end: Characters to preserve from end.

    Returns:
        Compressed content string.
    """
    estimated = estimate_tokens(content)
    if estimated <= max_tokens:
        return content

    target_chars = max_tokens * _CHARS_PER_TOKEN

    # If even preserved sections exceed budget, truncate hard
    if preserve_start + preserve_end >= target_chars:
        return content[:target_chars] + "\n\n[... truncated ...]"

    # Preserve start
    start_text = content[:preserve_start]

    # Preserve end
    end_text = content[-preserve_end:] if preserve_end > 0 else ""

    # Middle section: aggressive compression
    middle_start = preserve_start
    middle_end = len(content) - preserve_end
    middle = content[middle_start:middle_end]

    # Remove code blocks
    import re
    middle = re.sub(r'```[\s\S]*?```', '[code block]', middle)

    # Remove multiple blank lines
    middle = re.sub(r'\n{3,}', '\n\n', middle)

    # Truncate middle if still too long
    remaining_budget = target_chars - len(start_text) - len(end_text)
    if len(middle) > remaining_budget:
        middle = middle[:remaining_budget] + "\n\n[... compressed ...]"

    result = start_text + "\n\n[...]\n\n" + middle + "\n\n[...]\n\n" + end_text

    logger.debug("Compressed %d chars to %d chars (%.0f%% reduction)",
                 len(content), len(result), (1 - len(result)/len(content)) * 100)
    return result


def truncate_to_budget(content: str, max_tokens: int = 8000) -> str:
    """Simple truncation to fit within token budget.

    Args:
        content: Content to truncate.
        max_tokens: Maximum token budget.

    Returns:
        Truncated content.
    """
    max_chars = max_tokens * _CHARS_PER_TOKEN
    if len(content) <= max_chars:
        return content
    return content[:max_chars] + "\n\n[... truncated ...]"
