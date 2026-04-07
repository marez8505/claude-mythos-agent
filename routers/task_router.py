"""
Mythos Task Router
-------------------
Intelligently routes tasks to the best-suited AI platform based on task type,
available APIs, and Mythos capability profiles.

Routing logic based on known Mythos/Capybara strengths:
  - Cybersecurity  → Claude (Mythos's primary differentiator)
  - Coding         → Claude (dramatically higher SWE-bench scores)
  - Research       → Perplexity (real-time web search)
  - Reasoning      → Claude or GPT-4 (both strong)
  - Conversational → Any available model
"""

import re
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class TaskType(Enum):
    CYBERSECURITY   = "cybersecurity"
    CODE_GENERATION = "code_generation"
    CODE_REVIEW     = "code_review"
    VULNERABILITY   = "vulnerability"
    RESEARCH        = "research"
    REASONING       = "reasoning"
    MATH            = "math"
    CREATIVE        = "creative"
    CONVERSATIONAL  = "conversational"
    AGENTIC         = "agentic"


class Platform(Enum):
    CLAUDE      = "claude"
    OPENAI      = "openai"
    PERPLEXITY  = "perplexity"


@dataclass
class RouteDecision:
    platform: Platform
    task_type: TaskType
    mode: str
    model: str
    reasoning: str
    confidence: float


# Keyword signals for each task type
TASK_SIGNALS = {
    TaskType.CYBERSECURITY: [
        r"(vuln|exploit|CVE|pentest|pen test|red team|blue team|purple team|"
        r"attack|threat|OSINT|recon|reconnaissance|payload|shellcode|bypass|"
        r"privilege.escalat|lateral movement|exfiltrat|malware|phishing|"
        r"social engineering|MITRE|ATT&CK|CVSS|zero.?day|0day|CTF|capture the flag|"
        r"sigma|yara|snort|suricata|mimikatz|lsass|cobalt.strike|metasploit|"
        r"nmap|nessus|burp|wireshark|tcpdump|firewall|IDS|IPS|SIEM|SOC|"
        r"incident.response|threat.hunt|blue.team|red.team|purple.team|"
        r"security.audit|penetration|ethical.hack|hardening|CTF)",
    ],
    TaskType.VULNERABILITY: [
        r"(SQL.injection|SQLi|XSS|cross.site.script|SSRF|RCE|remote.code|"
        r"LFI|RFI|IDOR|CSRF|buffer.overflow|format.string|heap.spray|"
        r"use.after.free|race.condition|deserialization|prototype.pollution|"
        r"directory.traversal|command.injection|XXE|broken.auth|path.traversal)"
    ],
    TaskType.CODE_GENERATION: [
        r"(write.{0,20}(code|class|function|script|program|tool|module|API|library)|"
        r"implement.{0,30}(in|using)?.{0,10}(C\+\+|python|bash|shell|java|rust|go|javascript)|"
        r"create.{0,20}(class|function|script|tool|program)|"
        r"(code|script|program).{0,20}(in|using|with).{0,10}(C\+\+|python|bash|shell)|"
        r"\bC\+\+.{0,20}(class|function|template|struct|scanner|parser|tool)|"
        r"bash.{0,20}(script|tool|automation)|shell.{0,20}script)"
    ],
    TaskType.CODE_REVIEW: [
        r"(review.{0,40}(code|script|function|file|repo|codebase)|"
        r"(code|script|function).{0,40}review|"
        r"(analyze|audit|inspect).{0,20}(code|script|implementation))"
    ],
    TaskType.RESEARCH: [
        r"(latest|current|recent|today|news|2024|2025|2026|"
        r"what.happened|who.is|where.is|breaking|trending|update.on)"
    ],
    TaskType.MATH: [
        r"(calculat|comput|\bsolve\b|proof|theorem|equation|integral|derivative|"
        r"\bmatrix\b|\bvector\b|time.complexity|big.O|algorithm.complexity|"
        r"O\(n|O\(log)"
    ],
    TaskType.AGENTIC: [
        r"(step.by.step|multi.step|automat|workflow|pipeline|"
        r"first.*then.*finally|sequence.of.steps|do.*then.*do)"
    ],
}

# Platform capability scores per task type (0-10 scale based on Mythos leak data)
CAPABILITY_MATRIX = {
    TaskType.CYBERSECURITY:   {Platform.CLAUDE: 10, Platform.OPENAI: 7, Platform.PERPLEXITY: 5},
    TaskType.VULNERABILITY:   {Platform.CLAUDE: 10, Platform.OPENAI: 7, Platform.PERPLEXITY: 4},
    TaskType.CODE_GENERATION: {Platform.CLAUDE: 10, Platform.OPENAI: 9, Platform.PERPLEXITY: 5},
    TaskType.CODE_REVIEW:     {Platform.CLAUDE: 10, Platform.OPENAI: 9, Platform.PERPLEXITY: 5},
    TaskType.RESEARCH:        {Platform.CLAUDE: 6,  Platform.OPENAI: 7, Platform.PERPLEXITY: 10},
    TaskType.REASONING:       {Platform.CLAUDE: 9,  Platform.OPENAI: 9, Platform.PERPLEXITY: 7},
    TaskType.MATH:            {Platform.CLAUDE: 9,  Platform.OPENAI: 10, Platform.PERPLEXITY: 6},
    TaskType.CREATIVE:        {Platform.CLAUDE: 9,  Platform.OPENAI: 8, Platform.PERPLEXITY: 5},
    TaskType.CONVERSATIONAL:  {Platform.CLAUDE: 9,  Platform.OPENAI: 8, Platform.PERPLEXITY: 7},
    TaskType.AGENTIC:         {Platform.CLAUDE: 10, Platform.OPENAI: 9, Platform.PERPLEXITY: 6},
}

# Recommended models per platform (update as new models release)
RECOMMENDED_MODELS = {
    Platform.CLAUDE:     "claude-opus-4-6-20260101",    # Best available until Mythos GA
    Platform.OPENAI:     "gpt-4o",                       # GPT-5.4 when available
    Platform.PERPLEXITY: "llama-3.1-sonar-huge-128k-online",
}

TASK_TO_MODE = {
    TaskType.CYBERSECURITY:   "cybersecurity",
    TaskType.VULNERABILITY:   "cybersecurity",
    TaskType.CODE_GENERATION: "coding",
    TaskType.CODE_REVIEW:     "coding",
    TaskType.RESEARCH:        "research",
    TaskType.AGENTIC:         "agentic",
    TaskType.REASONING:       "standard",
    TaskType.MATH:            "standard",
    TaskType.CREATIVE:        "standard",
    TaskType.CONVERSATIONAL:  "standard",
}


def classify_task(user_message: str) -> tuple[TaskType, float]:
    """
    Classify the task type from user message using keyword pattern matching.
    Returns (task_type, confidence_0_to_1).
    """
    message_lower = user_message.lower()
    scores = {}

    for task_type, patterns in TASK_SIGNALS.items():
        match_count = 0
        for pattern in patterns:
            matches = re.findall(pattern, message_lower, re.IGNORECASE)
            match_count += len(matches)
        if match_count > 0:
            scores[task_type] = match_count

    if not scores:
        return TaskType.CONVERSATIONAL, 0.5

    best_type = max(scores, key=scores.get)
    total_matches = sum(scores.values())
    confidence = min(scores[best_type] / (total_matches + 1), 0.95)

    # Security signals override others if present
    if (TaskType.CYBERSECURITY in scores or TaskType.VULNERABILITY in scores):
        sec_score = scores.get(TaskType.CYBERSECURITY, 0) + scores.get(TaskType.VULNERABILITY, 0)
        best_type = TaskType.CYBERSECURITY if sec_score > 0 else best_type

    return best_type, confidence


def route(
    user_message: str,
    available_platforms: Optional[list[Platform]] = None,
    force_platform: Optional[Platform] = None,
) -> RouteDecision:
    """
    Determine the best platform and configuration for a given user message.

    Args:
        user_message: The user's input
        available_platforms: Which platforms have valid API keys configured
        force_platform: Override routing to a specific platform

    Returns:
        RouteDecision with platform, model, mode, and reasoning
    """
    if available_platforms is None:
        available_platforms = list(Platform)

    task_type, confidence = classify_task(user_message)

    if force_platform:
        chosen_platform = force_platform
        reasoning = f"Platform forced to {force_platform.value} by user."
    else:
        # Score each available platform
        platform_scores = {
            p: CAPABILITY_MATRIX[task_type][p]
            for p in available_platforms
        }
        chosen_platform = max(platform_scores, key=platform_scores.get)
        score = platform_scores[chosen_platform]
        reasoning = (
            f"Task classified as '{task_type.value}' (confidence: {confidence:.0%}). "
            f"{chosen_platform.value.title()} scores {score}/10 for this task type "
            f"per Mythos capability matrix."
        )

    return RouteDecision(
        platform=chosen_platform,
        task_type=task_type,
        mode=TASK_TO_MODE.get(task_type, "standard"),
        model=RECOMMENDED_MODELS[chosen_platform],
        reasoning=reasoning,
        confidence=confidence,
    )
