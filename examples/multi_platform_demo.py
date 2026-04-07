#!/usr/bin/env python3
"""
Demo: Multi-Platform Routing
------------------------------
Shows how Mythos routes different task types to the optimal platform.
Does NOT require API keys — demonstrates routing logic only.

Run: python examples/multi_platform_demo.py
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from routers.task_router import route, Platform


DEMO_QUERIES = [
    (
        "Write a C++ class that implements a thread-safe ring buffer",
        "Should route to CLAUDE — coding task, Claude has highest benchmark score"
    ),
    (
        "Find any SQL injection vulnerabilities in this PHP code: "
        "$query = 'SELECT * FROM users WHERE id=' . $_GET['id'];",
        "Should route to CLAUDE — cybersecurity task"
    ),
    (
        "What are the latest developments in Claude Mythos as of April 2026?",
        "Should route to PERPLEXITY — requires real-time web search"
    ),
    (
        "What is the current price of NVDA stock?",
        "Should route to PERPLEXITY — real-time financial data"
    ),
    (
        "Analyze the time complexity of a balanced BST insertion algorithm",
        "Should route to CLAUDE or OPENAI — algorithmic reasoning"
    ),
    (
        "Write a Sigma detection rule for detecting Mimikatz lsass dump behavior",
        "Should route to CLAUDE — security + coding hybrid"
    ),
]


def main():
    print("=" * 70)
    print("  MYTHOS ROUTER — Capability-Based Platform Selection Demo")
    print("  (No API keys required — routing logic demonstration only)")
    print("=" * 70)

    all_platforms = list(Platform)

    for i, (query, expected) in enumerate(DEMO_QUERIES, 1):
        decision = route(query, available_platforms=all_platforms)
        print(f"\n[Query {i}]")
        print(f"  Input:    {query[:80]}{'...' if len(query) > 80 else ''}")
        print(f"  Routed→   {decision.platform.value.upper()}")
        print(f"  Task:     {decision.task_type.value}")
        print(f"  Mode:     {decision.mode}")
        print(f"  Model:    {decision.model}")
        print(f"  Reasoning: {decision.reasoning}")
        print(f"  Expected: {expected}")

    print("\n" + "=" * 70)
    print("Routing demo complete. Set API keys in .env to run live queries.")


if __name__ == "__main__":
    main()
