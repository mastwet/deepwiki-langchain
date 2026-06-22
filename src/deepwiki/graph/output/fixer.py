"""MermaidFixer — optional subprocess to fix Mermaid diagram syntax."""

from __future__ import annotations

import logging
import subprocess
from pathlib import Path

logger = logging.getLogger(__name__)


def fix_mermaid_in_files(files: list[Path]) -> int:
    """Attempt to fix Mermaid diagrams in generated documentation files.

    Uses the `mermaid-fixer` CLI tool if available. Gracefully skips if not installed.

    Args:
        files: List of file paths to process.

    Returns:
        Number of files successfully fixed.
    """
    fixed = 0

    for file_path in files:
        if not file_path.suffix == ".md":
            continue

        try:
            result = subprocess.run(
                ["mermaid-fixer", str(file_path)],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.returncode == 0:
                fixed += 1
                logger.debug("Fixed Mermaid in: %s", file_path)
            else:
                logger.debug("mermaid-fixer returned %d for %s", result.returncode, file_path)
        except FileNotFoundError:
            logger.debug("mermaid-fixer not installed, skipping")
            return 0  # Don't retry for each file
        except subprocess.TimeoutExpired:
            logger.warning("mermaid-fixer timed out for %s", file_path)
        except Exception as e:
            logger.warning("mermaid-fixer error for %s: %s", file_path, e)

    if fixed:
        logger.info("Fixed Mermaid diagrams in %d files", fixed)
    return fixed
