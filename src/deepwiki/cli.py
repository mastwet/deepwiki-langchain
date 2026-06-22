"""CLI interface for DeepWiki using Typer."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer
from rich.console import Console

from deepwiki.config import Config, LLMProvider

app = typer.Typer(
    name="deepwiki",
    help="AI-powered documentation generator for codebases.",
    add_completion=False,
)
console = Console()


@app.command()
def generate(
    project_path: str = typer.Argument(
        ".",
        help="Path to the project directory to document.",
    ),
    output_path: str = typer.Option(
        "docs",
        "--output", "-o",
        help="Output directory for generated documentation.",
    ),
    config: Optional[str] = typer.Option(
        None,
        "--config", "-c",
        help="Path to YAML configuration file.",
    ),
    language: str = typer.Option(
        "en",
        "--language", "-l",
        help="Language for generated documentation (en, zh, ja, ko, de, fr, ru, vi).",
    ),
    model_efficient: Optional[str] = typer.Option(
        None,
        "--model-efficient",
        help="LLM model for efficient/simple tasks.",
    ),
    model_powerful: Optional[str] = typer.Option(
        None,
        "--model-powerful",
        help="LLM model for powerful/complex tasks.",
    ),
    llm_provider: Optional[str] = typer.Option(
        None,
        "--provider", "-p",
        help="LLM provider (openai, anthropic, deepseek, gemini, ollama, openrouter, mistral).",
    ),
    no_cache: bool = typer.Option(
        False,
        "--no-cache",
        help="Disable caching.",
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose", "-v",
        help="Enable verbose output.",
    ),
) -> None:
    """Generate documentation for a codebase."""
    # Load base config from YAML if provided
    if config:
        cfg = Config.from_yaml(config)
    else:
        cfg = Config()

    # Override with CLI arguments
    cfg.project_path = project_path
    cfg.output_path = output_path
    cfg.language = language

    if model_efficient:
        cfg.model_efficient = model_efficient
    if model_powerful:
        cfg.model_powerful = model_powerful
    if llm_provider:
        cfg.llm_provider = LLMProvider(llm_provider)
    if no_cache:
        cfg.cache_enabled = False

    # Validate project path
    project = Path(cfg.project_path).resolve()
    if not project.exists():
        console.print(f"[red]Error: Project path does not exist: {project}[/red]")
        raise typer.Exit(code=1)
    if not project.is_dir():
        console.print(f"[red]Error: Project path is not a directory: {project}[/red]")
        raise typer.Exit(code=1)

    # Run the documentation generation pipeline
    try:
        from deepwiki.graph.main import run

        run(cfg, verbose=verbose)
    except ImportError:
        console.print("[yellow]Warning: Pipeline not yet implemented. Config loaded successfully.[/yellow]")
        if verbose:
            console.print(f"[dim]Config: {cfg.model_dump_json(indent=2)}[/dim]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
