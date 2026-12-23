#!/usr/bin/env python3
"""
Mythos Agent — CLI Orchestrator
---------------------------------
Multi-platform AI agent inspired by Anthropic's Claude Mythos (Capybara).
Routes tasks intelligently across Claude, GPT-4, and Perplexity based on
each platform's capability profile.

USAGE:
    python mythos_agent.py "your prompt here"
    python mythos_agent.py --mode cybersecurity "analyze this CVE"
    python mythos_agent.py --platform claude --stream "write a C++ scanner"
    python mythos_agent.py --interactive
    python mythos_agent.py --scan-file /path/to/code.cpp
    python mythos_agent.py --research "latest on Claude Mythos"

ENVIRONMENT VARIABLES (set in .env or shell):
    ANTHROPIC_API_KEY   — required for Claude
    OPENAI_API_KEY      — required for GPT
    PERPLEXITY_API_KEY  — required for Perplexity
"""

import argparse
import os
import sys
import unicodedata
from pathlib import Path
from typing import Optional


def sanitize_terminal_text(text: str) -> str:
    """Remove terminal control characters from untrusted model output."""
    return "".join(
        character
        for character in text
        if character in "\n\t" or unicodedata.category(character) not in {"Cc", "Cf"}
    )


# Allow running from project root
sys.path.insert(0, str(Path(__file__).parent))

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv optional


def detect_available_platforms() -> list[str]:
    """Return list of platforms that have API keys configured."""
    platforms = []
    if os.getenv("ANTHROPIC_API_KEY"):
        platforms.append("claude")
    if os.getenv("OPENAI_API_KEY"):
        platforms.append("openai")
    if os.getenv("PERPLEXITY_API_KEY"):
        platforms.append("perplexity")
    return platforms


def dispatch(
    user_message: str,
    platform: Optional[str] = None,
    mode: Optional[str] = None,
    stream: bool = False,
    task_context: str = "",
    conversation_history: Optional[list] = None,
) -> str:
    """
    Core dispatch function: route message to best platform and return response.

    Args:
        user_message: The user input
        platform: Force a specific platform ("claude"|"openai"|"perplexity"|None=auto)
        mode: Force a mode ("standard"|"cybersecurity"|"coding"|"agentic"|None=auto)
        stream: Stream output to stdout
        task_context: Additional context to inject
        conversation_history: Prior turn history

    Returns:
        Full response text
    """
    from routers.task_router import route, Platform

    available_platforms = detect_available_platforms()
    if not available_platforms:
        print("[ERROR] No API keys found. Set ANTHROPIC_API_KEY, OPENAI_API_KEY, "
              "or PERPLEXITY_API_KEY in your environment or .env file.")
        sys.exit(1)

    # Map string to enum
    platform_map = {"claude": Platform.CLAUDE, "openai": Platform.OPENAI,
                    "perplexity": Platform.PERPLEXITY}
    force = platform_map.get(platform) if platform else None
    avail = [platform_map[p] for p in available_platforms if p in platform_map]

    decision = route(user_message, available_platforms=avail, force_platform=force)
    resolved_mode = mode or decision.mode

    print(f"\n[MYTHOS ROUTER] → {decision.platform.value.upper()} | "
          f"task: {decision.task_type.value} | mode: {resolved_mode}")
    print(f"[MYTHOS ROUTER] {decision.reasoning}\n")

    history = conversation_history or []

    if decision.platform == Platform.CLAUDE:
        from adapters.anthropic_adapter import chat
        response = chat(
            user_message=user_message,
            mode=resolved_mode,
            task_context=task_context,
            conversation_history=history,
            stream=stream,
        )
    elif decision.platform == Platform.OPENAI:
        from adapters.openai_adapter import chat
        response = chat(
            user_message=user_message,
            mode=resolved_mode,
            task_context=task_context,
            conversation_history=history,
            stream=stream,
        )
    else:  # Perplexity
        from adapters.perplexity_adapter import chat
        result = chat(
            user_message=user_message,
            mode=resolved_mode,
            task_context=task_context,
            conversation_history=history,
            stream=stream,
            return_citations=True,
        )
        if isinstance(result, dict):
            response = result["content"]
            if result.get("citations"):
                response += "\n\n---\nSOURCES:\n" + "\n".join(
                    f"[{i+1}] {c}" for i, c in enumerate(result["citations"])
                )
        else:
            response = result

    if stream and hasattr(response, "__iter__") and not isinstance(response, str):
        full = ""
        for chunk in response:
            print(sanitize_terminal_text(chunk), end="", flush=True)
            full += chunk
        print()
        return full

    return response


def interactive_session():
    """Run an interactive multi-turn chat session."""
    print("=" * 60)
    print("  MYTHOS AGENT — Interactive Mode")
    print("  Multi-platform AI (Claude | GPT-4 | Perplexity)")
    print("  Type 'exit' to quit | 'clear' to reset history")
    print("  Commands: /claude /openai /perplexity /mode <name>")
    print("=" * 60)

    available = detect_available_platforms()
    print(f"  Active platforms: {', '.join(available) or 'NONE — set API keys!'}\n")

    history = []
    forced_platform = None
    forced_mode = None

    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nSession ended.")
            break

        if not user_input:
            continue
        if user_input.lower() == "exit":
            print("Session ended.")
            break
        if user_input.lower() == "clear":
            history.clear()
            forced_platform = None
            forced_mode = None
            print("[History cleared]\n")
            continue

        # Parse inline commands
        if user_input.startswith("/"):
            parts = user_input.split(maxsplit=1)
            cmd = parts[0]
            rest = parts[1] if len(parts) > 1 else ""

            if cmd in ("/claude", "/openai", "/perplexity"):
                forced_platform = cmd[1:]
                print(f"[Platform locked to {forced_platform}]")
                if rest:
                    user_input = rest
                else:
                    continue
            elif cmd == "/mode" and rest:
                forced_mode = rest.strip()
                print(f"[Mode set to {forced_mode}]")
                continue
            elif cmd == "/auto":
                forced_platform = None
                forced_mode = None
                print("[Auto-routing restored]")
                continue
            elif cmd == "/status":
                print(f"Platform: {forced_platform or 'auto'} | Mode: {forced_mode or 'auto'}")
                continue

        response = dispatch(
            user_message=user_input,
            platform=forced_platform,
            mode=forced_mode,
            stream=True,
            conversation_history=history,
        )

        history.append({"role": "user", "content": user_input})
        history.append({"role": "assistant", "content": response})
        print()


def scan_file(filepath: str, language: str = "auto") -> None:
    """Run a security scan on a source code file."""
    path = Path(filepath)
    safe_filepath = sanitize_terminal_text(filepath)
    if not path.exists():
        print(f"[ERROR] File not found: {safe_filepath}")
        sys.exit(1)

    code = path.read_text(encoding="utf-8")

    if language == "auto":
        ext_map = {".py": "python", ".cpp": "cpp", ".c": "c", ".js": "javascript",
                   ".ts": "typescript", ".sh": "bash", ".rb": "ruby", ".go": "go",
                   ".rs": "rust", ".java": "java", ".php": "php"}
        language = ext_map.get(path.suffix.lower(), "unknown")

    print(f"[MYTHOS SECURITY SCAN] File: {safe_filepath} | Language: {language}\n")
    from adapters.anthropic_adapter import analyze_code_security
    result = analyze_code_security(code, language)
    print(sanitize_terminal_text(result))


def main():
    parser = argparse.ArgumentParser(
        description="Mythos Agent — Multi-platform AI orchestrator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("prompt", nargs="?", help="User prompt")
    parser.add_argument("-p", "--platform",
                        choices=["claude", "openai", "perplexity"],
                        help="Force a specific platform")
    parser.add_argument("-m", "--mode",
                        choices=["standard", "cybersecurity", "coding",
                                 "research", "agentic"],
                        help="Force a reasoning mode")
    parser.add_argument("-s", "--stream", action="store_true",
                        help="Stream output to terminal")
    parser.add_argument("-i", "--interactive", action="store_true",
                        help="Start interactive multi-turn session")
    parser.add_argument("--scan-file", metavar="PATH",
                        help="Run security analysis on a source file")
    parser.add_argument("--research", metavar="QUERY",
                        help="Force a Perplexity research query with citations")
    parser.add_argument("--context", metavar="TEXT",
                        help="Additional context to inject into system prompt")

    args = parser.parse_args()

    if args.interactive:
        interactive_session()
        return

    if args.scan_file:
        scan_file(args.scan_file)
        return

    if args.research:
        from adapters.perplexity_adapter import research
        result = research(args.research)
        print(sanitize_terminal_text(result["content"]))
        if result.get("citations"):
            print("\n--- SOURCES ---")
            for i, c in enumerate(result["citations"]):
                print(sanitize_terminal_text(f"[{i+1}] {c}"))
        return

    if not args.prompt:
        parser.print_help()
        sys.exit(1)

    response = dispatch(
        user_message=args.prompt,
        platform=args.platform,
        mode=args.mode,
        stream=args.stream,
        task_context=args.context or "",
    )

    if not args.stream:
        print(sanitize_terminal_text(response))


if __name__ == "__main__":
    main()
