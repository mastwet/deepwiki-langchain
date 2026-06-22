# Changelog

All notable changes to this project will be documented in this file.

## [0.1.0] - 2025-01-01

### Added

- Initial release
- 4-stage documentation pipeline: PreProcess → Research → Compose → Output
- Project structure scanning with tree-sitter code analysis
- 7 research agents: System Context, Domain Modules, Architecture, Workflow, Key Modules, Boundary, Database
- 6 documentation editors: Overview, Architecture, Workflow, Key Modules, Boundary, Database
- Support for 8 languages: English, Chinese, Japanese, Korean, German, French, Russian, Vietnamese
- Multiple LLM providers: OpenAI, Anthropic, DeepSeek, Gemini, Ollama, OpenRouter, Mistral
- Disk-based caching with TTL expiry
- CLI interface with Typer
- Configuration via YAML files and environment variables
- Code parsers for Python, Rust, JavaScript, TypeScript, Java
- Generic fallback parser for unsupported languages
- Knowledge sync for local documentation files
- Document chunking (semantic, paragraph, fixed modes)
- Prompt compression and token estimation utilities
