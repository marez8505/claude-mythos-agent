# Mythos Agent Framework

**Multi-platform AI orchestrator inspired by Anthropic's Claude Mythos (Capybara)**

> "We chose the name to evoke the deep connective tissue that links together
> knowledge and ideas." — Leaked Anthropic draft, March 2026

---

## Background

On March 27, 2026, Anthropic accidentally left ~3,000 internal files in a publicly
searchable CMS data store. Among them: a draft blog post for **Claude Mythos**
(internal codename: **Capybara**) — a new model tier *above* Opus, confirmed by
Anthropic as a "step change" and "the most capable we've built to date."

**What makes Mythos different:**
- New tier in Anthropic's lineup: Haiku → Sonnet → Opus → **Mythos/Capybara**
- "Dramatically higher scores" on software coding, academic reasoning, and cybersecurity
- "Currently far ahead of any other AI model in cyber capabilities" — Anthropic's own assessment
- Informed by the leaked "Soul Document" — a 10,000-token training document that shapes
  Claude's character, values, and identity
- Cautious rollout: initially restricted to cyber defenders due to dual-use risks

**This project** builds an agent framework that brings Mythos-inspired reasoning to any
AI platform you already have access to — Claude, GPT-4, or Perplexity.

---

## Features

- **Intelligent routing** — Automatically sends tasks to the platform best suited for
  them based on the leaked Mythos capability profile
- **Mythos system prompt** — A comprehensive system prompt encoding the Soul Document
  value hierarchy, reasoning protocol, and identity
- **Cybersecurity module** — Purple team mindset with MITRE ATT&CK, CWE, CVE/CVSS
  structured output
- **Coding module** — Production-grade code with deep C++, Shell, and Python expertise
- **Academic reasoning module** — Calibrated, multi-step structured thinking
- **Skill files** — Standalone `.md` files you can paste into any platform's custom
  instructions for instant Mythos activation
- **Interactive mode** — Multi-turn session with live platform switching
- **Security scanner** — Purpose-built code security audit via `--scan-file`

---

## Quick Start

```bash
# 1. Clone and install
git clone https://github.com/marez8505/claude-mythos-agent
cd claude-mythos-agent
pip install -r requirements.txt

# 2. Set API keys
cp .env.example .env
# Edit .env with your keys (need at least one)

# 3. Run a query (auto-routes to best platform)
python mythos_agent.py "Write a C++ thread-safe ring buffer"

# 4. Force a specific platform
python mythos_agent.py --platform claude "Analyze this CVE"

# 5. Security scan a file
python mythos_agent.py --scan-file /path/to/code.cpp

# 6. Research with citations (Perplexity)
python mythos_agent.py --research "Latest on AI cybersecurity threats 2026"

# 7. Interactive session
python mythos_agent.py --interactive
```

---

## Without API — Manual Skill Use

You don't need the Python code to use Mythos-style reasoning. Load the skill files
directly into your preferred platform:

### Claude.ai
1. Go to **claude.ai** → Settings → **Custom Instructions**
2. Paste the contents of `skills/mythos-core.md` → MYTHOS SYSTEM CONFIGURATION
3. Optionally add `skills/cybersecurity.md` or `skills/coding.md` for domain focus

### ChatGPT
1. Go to **chatgpt.com** → Settings → **Personalization → Custom Instructions**
2. In the top box ("What would you like ChatGPT to know?"), paste `mythos-core.md`
3. Add domain skill files in the bottom box for specific capabilities

### Perplexity
1. On **perplexity.ai**, paste the skill file content at the start of a conversation
2. Or in Perplexity Computer, use the skill loading feature with these `.md` files

---

## Architecture

```
claude-mythos-agent/
├── mythos_agent.py          # CLI orchestrator — entry point
├── config.py                # Centralized configuration
├── requirements.txt
├── .env.example
│
├── prompts/
│   └── mythos_system.py     # System prompt engine (Soul Document-inspired)
│
├── routers/
│   └── task_router.py       # Capability-based platform routing
│
├── adapters/
│   ├── anthropic_adapter.py  # Claude API wrapper
│   ├── openai_adapter.py     # OpenAI API wrapper
│   └── perplexity_adapter.py # Perplexity API wrapper
│
├── skills/
│   ├── mythos-core.md        # Core identity + reasoning skill
│   ├── cybersecurity.md      # Purple team security skill
│   ├── coding.md             # C++/Shell/Python coding skill
│   └── academic-reasoning.md # Structured reasoning + cert prep skill
│
└── examples/
    ├── security_scan_demo.py  # Security analysis demo
    └── multi_platform_demo.py # Routing logic demo (no API needed)
```

---

## Routing Logic

The router uses a capability matrix built from Mythos leak data:

| Task Type       | Claude | GPT-4 | Perplexity |
|----------------|--------|-------|------------|
| Cybersecurity  | 10/10  | 7/10  | 5/10       |
| Vulnerability  | 10/10  | 7/10  | 4/10       |
| Code Gen       | 10/10  | 9/10  | 5/10       |
| Code Review    | 10/10  | 9/10  | 5/10       |
| Research       | 6/10   | 7/10  | 10/10      |
| Reasoning      | 9/10   | 9/10  | 7/10       |
| Math           | 9/10   | 10/10 | 6/10       |
| Agentic        | 10/10  | 9/10  | 6/10       |

---

## Interactive Mode Commands

```
/claude        — Lock to Claude for remaining turns
/openai        — Lock to GPT-4
/perplexity    — Lock to Perplexity
/auto          — Return to auto-routing
/mode <name>   — Set mode: standard|cybersecurity|coding|agentic|research
/status        — Show current platform and mode settings
clear          — Reset conversation history
exit           — End session
```

---

## CLI Reference

```
python mythos_agent.py [prompt] [options]

Options:
  -p, --platform {claude,openai,perplexity}  Force a platform
  -m, --mode {standard,cybersecurity,coding,research,agentic}
  -s, --stream             Stream output to terminal
  -i, --interactive        Multi-turn session
  --scan-file PATH         Security-scan a source file
  --research QUERY         Perplexity research with citations
  --context TEXT           Inject additional context
```

---

## Research Sources

- [Fortune — Exclusive: Anthropic 'Mythos' AI model](https://fortune.com/2026/03/26/anthropic-says-testing-mythos-powerful-new-ai-model-after-data-leak-reveals-its-existence-step-change-in-capabilities/)
- [WaveSpeed — What Is Claude Mythos?](https://wavespeed.ai/blog/posts/what-is-claude-mythos/)
- [Anthropic Claude's Constitution](https://www.anthropic.com/constitution)
- [Anthropic — Claude's Character](https://www.anthropic.com/research/claude-character)
- [The Decoder — Claude Soul Document](https://the-decoder.com/leaked-soul-doc-reveals-how-anthropic-programs-claudes-character/)
- [NeuralTrust — Claude Mythos & Capybara](https://neuraltrust.ai/blog/claude-mythos-capybara)

---

## Disclaimer

This project is inspired by public reporting on Claude Mythos. The system prompts
and capability ratings are based on leaked documentation, Anthropic's public
constitution, and independent analysis — not internal access to Mythos. All
cybersecurity features are designed for authorized, educational, and defensive use.

Built for: Edward Marez (@marez8505) — April 2026
