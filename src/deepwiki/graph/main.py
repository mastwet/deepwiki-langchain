"""Main LangGraph pipeline definition.

Defines the 4-stage documentation generation pipeline:
  PreProcess → Research → Compose → Output

Replaces Rust's workflow.rs (144 lines).
"""

import time

from langgraph.graph import END, START, StateGraph

from .compose.node import compose_node
from .output.node import output_node
from .preprocess.node import preprocess_node
from .research.node import research_node
from .state import GraphState


def build_graph() -> StateGraph:
    """Build the documentation generation pipeline graph."""
    graph = StateGraph(GraphState)

    graph.add_node("preprocess", preprocess_node)
    graph.add_node("research", research_node)
    graph.add_node("compose", compose_node)
    graph.add_node("output", output_node)

    graph.add_edge(START, "preprocess")
    graph.add_edge("preprocess", "research")
    graph.add_edge("research", "compose")
    graph.add_edge("compose", "output")
    graph.add_edge("output", END)

    return graph


def run(config) -> None:
    """Run the documentation generation pipeline.

    Args:
        config: Config instance with all settings.
    """
    from ..cache.manager import CacheManager
    from ..config import Config
    from ..llm.client import LLMClient
    from ..llm.providers import create_llm

    cfg = config if isinstance(config, Config) else Config(**config)

    # Initialize LLM client
    llm_model = create_llm(
        provider=cfg.llm.provider.value if hasattr(cfg.llm.provider, 'value') else str(cfg.llm.provider),
        model=cfg.llm.model_powerful,
        api_key=cfg.llm.api_key,
        api_base_url=cfg.llm.api_base_url,
        temperature=cfg.llm.temperature,
        max_tokens=cfg.llm.max_tokens,
    )

    cache = CacheManager(
        cache_dir=cfg.cache.cache_dir,
        enabled=cfg.cache.enabled,
        expire_hours=cfg.cache.expire_hours,
    )

    llm_client = LLMClient(model=llm_model, cache=cache)

    # Build and run graph
    graph = build_graph().compile()

    initial_state: GraphState = {
        "config": cfg.model_dump(mode="json"),
        "project_path": cfg.project_path,
        "output_path": cfg.output_path,
        "timing": {},
        "errors": [],
        "_llm_client": llm_client,
        "_cache_manager": cache,
    }

    start = time.time()
    print(f"🚀 Starting documentation generation for: {cfg.project_path}")
    result = graph.invoke(initial_state)
    total = time.time() - start

    print(f"\n🎉 Documentation generation completed in {total:.2f}s")
    print(f"   Output: {cfg.output_path}")
