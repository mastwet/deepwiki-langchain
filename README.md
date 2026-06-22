# deepwiki-langchain

AI-powered documentation generator for codebases, built with LangChain and LangGraph. Automatically analyzes your project structure, code, and architecture to generate comprehensive documentation.

## Features

- **Automatic Project Analysis**: Scans project structure, extracts code insights using tree-sitter parsers
- **Multi-Language Support**: Built-in parsers for Python, Rust, JavaScript, TypeScript, Java
- **7 Research Agents**: System context, domain modules, architecture, workflow, key modules, boundary, database
- **6 Documentation Editors**: Overview, architecture, workflow, key modules, boundary, database
- **Intelligent Caching**: Disk-based caching with TTL expiry for LLM responses
- **8 Languages**: Generate docs in English, Chinese, Japanese, Korean, German, French, Russian, Vietnamese
- **Multiple LLM Providers**: OpenAI, Anthropic, DeepSeek, Gemini, Ollama, OpenRouter, Mistral

## Installation

```bash
# Using uv (recommended)
uv pip install -e ".[dev]"

# Using pip
pip install -e ".[dev]"
```

## Quick Start

```bash
# Generate documentation for the current directory
deepwiki generate .

# Specify output directory
deepwiki generate . -o docs

# Generate in Chinese
deepwiki generate . -l zh

# Use a specific LLM provider
deepwiki generate . -p openai --model-powerful gpt-4o

# Use a config file
deepwiki generate . -c config.yaml
```

## Configuration

Create a `config.yaml` file:

```yaml
llm:
  provider: openai
  api_key: sk-...
  model_efficient: gpt-4o-mini
  model_powerful: gpt-4o
  max_tokens: 4096
  temperature: 0.7

cache:
  enabled: true
  cache_dir: .deepwiki_cache
  expire_hours: 72

language: en
project_path: .
output_path: docs
```

## Environment Variables

All configuration can be overridden with environment variables prefixed with `DEEPWIKI_`:

```bash
export DEEPWIKI_API_KEY=sk-...
export DEEPWIKI_LLM_PROVIDER=openai
export DEEPWIKI_LANGUAGE=zh
```

## Architecture

The pipeline has 4 stages:

1. **PreProcess**: Scans project structure, extracts code insights, scores directories
2. **Research**: Runs 7 specialized agents to analyze architecture
3. **Compose**: Generates documentation from research results
4. **Output**: Writes documentation to disk

```
START → PreProcess → Research → Compose → Output → END
```

## Development

```bash
# Install dev dependencies
uv pip install -e ".[dev]"

# Run tests
python -m pytest tests/ -v

# Run linter
ruff check src/

# Format code
ruff format src/
```

## Supported Languages

| Language | Code | Doc Filenames |
|----------|------|---------------|
| English | en | overview, architecture, workflow, boundary, database |
| 中文 | zh | 概览, 架构, 工作流程, 边界, 数据库 |
| 日本語 | ja | 概要, アーキテクチャ, ワークフロー, 境界, データ베이스 |
| 한국어 | ko | 개요, 아키텍처, 워크플로우, 경계, 데이터베이스 |
| Deutsch | de | Überblick, Architektur, Arbeitsablauf, Grenze, Datenbank |
| Français | fr | aperçu, architecture, flux-de-travail, frontière, base-de-données |
| Русский | ru | обзор, архитектура, рабочий-процесс, граница, база-данных |
| Tiếng Việt | vi | tổng-quan, kiến-trúc, quy-trình, ranh-giới, cơ-sở-dữ-liệu |

## License

MIT
