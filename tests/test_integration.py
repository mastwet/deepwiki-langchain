"""End-to-end smoke tests for the deepwiki pipeline.

These tests verify the complete pipeline works with a mock LLM client.
They don't require actual LLM API calls.
"""

from __future__ import annotations

import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

from deepwiki.graph.preprocess.scanner import extract_readme, scan_project_structure
from deepwiki.utils.formatter import format_insights, format_structure


@pytest.fixture
def sample_project(tmp_path):
    """Create a minimal sample project for testing."""
    # Create project structure
    src = tmp_path / "src"
    src.mkdir()
    (src / "main.py").write_text('"""Main entry point."""\n\ndef main():\n    print("hello")\n')
    (src / "utils.py").write_text('"""Utility functions."""\n\ndef helper():\n    return 42\n')

    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "test_main.py").write_text('"""Tests for main."""\n\ndef test_main():\n    assert True\n')

    (tmp_path / "README.md").write_text("# Sample Project\n\nA sample project for testing.\n")
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "sample"\nversion = "0.1.0"\n')

    return tmp_path


def test_scan_project_structure(sample_project):
    """Test project structure scanning."""
    structure = scan_project_structure(sample_project)

    assert structure.project_name == sample_project.name
    assert structure.total_files >= 4  # main.py, utils.py, test_main.py, pyproject.toml
    assert structure.total_directories >= 2  # src, tests
    assert len(structure.files) >= 4
    assert "py" in structure.file_types


def test_extract_readme(sample_project):
    """Test README extraction."""
    readme = extract_readme(sample_project)

    assert "Sample Project" in readme
    assert "sample project for testing" in readme.lower()


def test_extract_readme_missing(tmp_path):
    """Test README extraction when no README exists."""
    readme = extract_readme(tmp_path)
    assert readme == ""


def test_format_structure(sample_project):
    """Test structure formatting."""
    structure = scan_project_structure(sample_project)
    result = format_structure(
        structure.project_name,
        structure.root_path,
        [f.model_dump() for f in structure.files],
    )

    assert sample_project.name in result
    assert "main.py" in result
    assert "utils.py" in result


def test_format_insights_empty():
    """Test insights formatting with empty data."""
    from deepwiki.models.code import CodeAndDirectoryInsights

    insights = CodeAndDirectoryInsights(directory_insights=[])
    result = format_insights(insights)
    assert "no code insights" in result.lower()


@pytest.mark.asyncio
async def test_preprocess_node_integration(sample_project):
    """Test preprocess node with mock LLM client."""
    from deepwiki.graph.preprocess.node import preprocess_node
    from deepwiki.graph.preprocess.prompts import ScoredDirectories, ScoredDirectory
    from deepwiki.models.project import DirectoryPurpose
    from deepwiki.models.relationship import RelationshipAnalysis

    # Create mock LLM client
    mock_llm = AsyncMock()

    # Mock extract to return ScoredDirectories
    scored = ScoredDirectories(
        directories=[
            ScoredDirectory(path="", purpose=DirectoryPurpose.Core, importance_score=0.8),
        ]
    )
    mock_llm.extract = AsyncMock(side_effect=[
        scored,
        RelationshipAnalysis(core_dependencies=[]),
    ])

    state = {
        "project_path": sample_project,
        "config": {},
        "timing": {},
        "_llm_client": mock_llm,
    }

    result = await preprocess_node(state)

    assert "project_structure" in result
    assert "code_insights" in result
    assert "readme_content" in result
    assert "relationships" in result
    assert "timing" in result
    assert result["timing"]["preprocess"] > 0


@pytest.mark.asyncio
async def test_research_node_integration():
    """Test research node with mock LLM client."""
    from deepwiki.graph.research.node import research_node
    from deepwiki.models.research import (
        SystemContextReport,
        DomainModulesReport,
        BoundaryAnalysisReport,
        ProjectType,
    )

    mock_llm = AsyncMock()

    # Mock all LLM calls
    sc = SystemContextReport(
        project_name="test",
        project_description="A test project",
        project_type=ProjectType.Other,
        confidence_score=0.8,
    )
    dm = DomainModulesReport(domain_modules=[], confidence_score=0.7)
    boundary = BoundaryAnalysisReport(confidence_score=0.6)

    mock_llm.extract = AsyncMock(side_effect=[sc, dm, boundary, None])
    mock_llm.prompt = AsyncMock(side_effect=["# Architecture\n\nTest", "# Workflow\n\nTest"])

    # Create minimal state with required research data
    state = {
        "config": {"max_parallels": 2},
        "project_structure": {
            "project_name": "test",
            "root_path": "/tmp/test",
            "files": [],
            "directories": [],
            "total_files": 0,
            "total_directories": 0,
            "file_types": {},
            "size_distribution": {},
        },
        "code_insights": {"directory_insights": []},
        "readme_content": "# Test Project",
        "_llm_client": mock_llm,
        "timing": {},
    }

    result = await research_node(state)

    assert "research_system_context" in result
    assert "research_domain_modules" in result
    assert "research_architecture" in result
    assert "research_workflow" in result
    assert "research_key_modules" in result
    assert "research_boundary" in result


def test_cache_integration(sample_project):
    """Test cache manager integration."""
    from deepwiki.cache.manager import CacheManager

    with tempfile.TemporaryDirectory() as cache_dir:
        cache = CacheManager(cache_dir=Path(cache_dir), enabled=True, expire_hours=1)

        # Test set/get
        cache.set("test", "prompt1", {"data": "value1"})
        result = cache.get("test", "prompt1")
        assert result == {"data": "value1"}

        # Test miss
        result = cache.get("test", "nonexistent")
        assert result is None

        # Test stats
        stats = cache.stats
        assert stats["hits"] == 1
        assert stats["misses"] == 1


def test_knowledge_syncer(tmp_path):
    """Test KnowledgeSyncer discovery."""
    from deepwiki.knowledge.sync import KnowledgeSyncer

    # Create some docs
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "architecture.md").write_text("# Architecture\n")
    (docs / "api.md").write_text("# API Reference\n")
    (docs / "database.md").write_text("# Database Schema\n")

    syncer = KnowledgeSyncer(docs_path=docs)
    categories = syncer.discover()

    assert "architecture" in categories
    assert "api" in categories
    assert "database" in categories


def test_document_chunker():
    """Test DocumentChunker."""
    from deepwiki.knowledge.chunker import DocumentChunker

    chunker = DocumentChunker(max_chunk_size=100, mode="paragraph")

    content = "Paragraph 1.\n\nParagraph 2.\n\nParagraph 3."
    chunks = chunker.chunk(content)

    assert len(chunks) >= 1
    assert all(len(c) <= 150 for c in chunks)  # Allow some margin


def test_token_estimator():
    """Test token estimation."""
    from deepwiki.utils.token_estimator import estimate_tokens, fits_in_context

    text = "Hello, world! This is a test."
    tokens = estimate_tokens(text)
    assert tokens > 0
    assert tokens < 100

    # Test fits_in_context with larger context window
    assert fits_in_context("system", "user", max_context_tokens=10000, reserve_for_response=1000)
    assert not fits_in_context("x" * 10000, "y" * 10000, max_context_tokens=100)


def test_compressor():
    """Test prompt compression."""
    from deepwiki.utils.compressor import compress_content, truncate_to_budget

    short_text = "Hello"
    assert compress_content(short_text, max_tokens=100) == short_text

    long_text = "x" * 10000
    compressed = compress_content(long_text, max_tokens=100)
    assert len(compressed) < len(long_text)

    truncated = truncate_to_budget(long_text, max_tokens=10)
    assert len(truncated) < len(long_text)


def test_cli_help():
    """Test CLI help command."""
    from typer.testing import CliRunner
    from deepwiki.cli import app

    runner = CliRunner()
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "Generate documentation" in result.output


def test_i18n_languages():
    """Test i18n language support."""
    from deepwiki.i18n import get_lang, get_supported_languages

    langs = get_supported_languages()
    assert "en" in langs
    assert "zh" in langs
    assert len(langs) >= 8

    en = get_lang("en")
    assert en["display_name"] == "English"
    assert "overview" in en["doc_filenames"]


def test_models_serialization():
    """Test Pydantic model serialization."""
    from deepwiki.models.project import ProjectStructure, FileInfo
    from deepwiki.models.code import CodeAndDirectoryInsights, DirectoryInsight
    from deepwiki.models.research import SystemContextReport, ProjectType

    # Test ProjectStructure
    ps = ProjectStructure(
        project_name="test",
        root_path="/tmp/test",
        files=[FileInfo(path="main.py", name="main.py", size=100, extension="py")],
        total_files=1,
    )
    data = ps.model_dump()
    assert data["project_name"] == "test"
    restored = ProjectStructure.model_validate(data)
    assert restored.project_name == "test"

    # Test SystemContextReport
    sc = SystemContextReport(
        project_name="test",
        project_type=ProjectType.Other,
        confidence_score=0.8,
    )
    data = sc.model_dump()
    restored = SystemContextReport.model_validate(data)
    assert restored.project_name == "test"
