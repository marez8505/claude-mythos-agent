"""
Mythos Agent Configuration
----------------------------
Central configuration for the Mythos multi-platform agent.
Override any value via environment variables or .env file.
"""

import os
from dataclasses import dataclass, field


@dataclass
class MythosConfig:
    # ── API Keys ──────────────────────────────────────────────────────────────
    anthropic_api_key:  str = field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY", ""))
    openai_api_key:     str = field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    perplexity_api_key: str = field(default_factory=lambda: os.getenv("PERPLEXITY_API_KEY", ""))

    # ── Default Models ────────────────────────────────────────────────────────
    # Update these as new models release
    claude_model:     str = "claude-opus-4-6-20260101"  # Replace with mythos model ID when GA
    openai_model:     str = "gpt-4o"
    perplexity_model: str = "llama-3.1-sonar-huge-128k-online"

    # ── Generation Settings ───────────────────────────────────────────────────
    default_max_tokens:    int   = 4096
    coding_max_tokens:     int   = 8096     # Longer for complex code generation
    security_max_tokens:   int   = 4096
    default_temperature:   float = 0.7
    coding_temperature:    float = 0.3      # Lower = more deterministic code
    security_temperature:  float = 0.3      # Lower = more precise security analysis
    research_temperature:  float = 0.5

    # ── Routing Preferences ───────────────────────────────────────────────────
    prefer_streaming:       bool = True
    auto_route:             bool = True     # False = always use primary platform
    primary_platform:       str  = "claude" # Used when auto_route=False

    # ── Session Settings ──────────────────────────────────────────────────────
    max_history_turns:  int = 20   # Max conversation turns to keep in context
    save_sessions:      bool = False
    sessions_dir:       str = "./sessions"

    # ── Logging ───────────────────────────────────────────────────────────────
    verbose_routing:    bool = True
    log_level:          str  = "INFO"

    def available_platforms(self) -> list[str]:
        platforms = []
        if self.anthropic_api_key:
            platforms.append("claude")
        if self.openai_api_key:
            platforms.append("openai")
        if self.perplexity_api_key:
            platforms.append("perplexity")
        return platforms

    def validate(self) -> list[str]:
        """Return list of warnings about configuration."""
        warnings = []
        if not self.anthropic_api_key:
            warnings.append("ANTHROPIC_API_KEY not set — Claude unavailable")
        if not self.openai_api_key:
            warnings.append("OPENAI_API_KEY not set — GPT unavailable")
        if not self.perplexity_api_key:
            warnings.append("PERPLEXITY_API_KEY not set — Perplexity unavailable")
        if not self.available_platforms():
            warnings.append("CRITICAL: No API keys configured — agent cannot function")
        return warnings


# Singleton instance
config = MythosConfig()
