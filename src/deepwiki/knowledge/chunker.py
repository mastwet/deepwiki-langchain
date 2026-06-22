"""DocumentChunker — splits documents into manageable chunks for LLM processing."""

from __future__ import annotations

import logging
import re

logger = logging.getLogger(__name__)


class DocumentChunker:
    """Splits documents into chunks using various strategies.

    Supports three chunking modes:
    - semantic: Split by headings (## sections)
    - paragraph: Split by blank lines
    - fixed: Split by character count
    """

    def __init__(
        self,
        max_chunk_size: int = 4000,
        overlap: int = 200,
        mode: str = "semantic",
    ) -> None:
        """Initialize the DocumentChunker.

        Args:
            max_chunk_size: Maximum characters per chunk.
            overlap: Character overlap between chunks (for fixed mode).
            mode: Chunking mode: "semantic", "paragraph", or "fixed".
        """
        self.max_chunk_size = max_chunk_size
        self.overlap = overlap
        self.mode = mode

    def chunk(self, content: str) -> list[str]:
        """Split content into chunks using the configured mode.

        Args:
            content: Text content to chunk.

        Returns:
            List of text chunks.
        """
        if not content or not content.strip():
            return []

        if self.mode == "semantic":
            return self._chunk_semantic(content)
        elif self.mode == "paragraph":
            return self._chunk_paragraph(content)
        else:
            return self._chunk_fixed(content)

    def _chunk_semantic(self, content: str) -> list[str]:
        """Split by Markdown headings (## and ###).

        Preserves heading hierarchy. Falls back to paragraph splitting
        for sections that exceed max_chunk_size.
        """
        # Split by ## or ### headings
        pattern = r'(?=^#{1,3}\s)'
        sections = re.split(pattern, content, flags=re.MULTILINE)
        sections = [s for s in sections if s.strip()]

        chunks: list[str] = []
        current_chunk = ""

        for section in sections:
            # If section alone exceeds max, split it further by paragraphs
            if len(section) > self.max_chunk_size:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                    current_chunk = ""

                sub_chunks = self._chunk_paragraph(section)
                chunks.extend(sub_chunks)
                continue

            # If adding section would exceed max, start new chunk
            if current_chunk and len(current_chunk) + len(section) > self.max_chunk_size:
                chunks.append(current_chunk.strip())
                current_chunk = section
            else:
                current_chunk += section

        if current_chunk.strip():
            chunks.append(current_chunk.strip())

        return chunks

    def _chunk_paragraph(self, content: str) -> list[str]:
        """Split by blank lines (paragraphs).

        Merges small paragraphs to avoid too many tiny chunks.
        """
        paragraphs = re.split(r'\n\s*\n', content)
        paragraphs = [p for p in paragraphs if p.strip()]

        chunks: list[str] = []
        current_chunk = ""

        for para in paragraphs:
            # If paragraph alone exceeds max, split by fixed size
            if len(para) > self.max_chunk_size:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                    current_chunk = ""

                sub_chunks = self._chunk_fixed(para)
                chunks.extend(sub_chunks)
                continue

            if current_chunk and len(current_chunk) + len(para) + 2 > self.max_chunk_size:
                chunks.append(current_chunk.strip())
                current_chunk = para
            else:
                if current_chunk:
                    current_chunk += "\n\n" + para
                else:
                    current_chunk = para

        if current_chunk.strip():
            chunks.append(current_chunk.strip())

        return chunks

    def _chunk_fixed(self, content: str) -> list[str]:
        """Split by fixed character count with overlap."""
        chunks: list[str] = []
        start = 0

        while start < len(content):
            end = start + self.max_chunk_size

            # Try to break at a word boundary
            if end < len(content):
                # Look for last space within the chunk
                last_space = content.rfind(" ", start, end)
                if last_space > start:
                    end = last_space + 1

            chunk = content[start:end].strip()
            if chunk:
                chunks.append(chunk)

            start = end - self.overlap
            if start >= len(content):
                break

        return chunks
