"""
Perplexity Adapter
-------------------
Wraps the Perplexity API with Mythos-optimized settings.
Perplexity's key advantage: real-time web search grounded answers.
Best used for: research tasks, current events, fact verification.

Perplexity uses an OpenAI-compatible API endpoint.
"""

import os
from typing import Optional, Iterator
from prompts.mythos_system import build_system_prompt


def _get_client():
    try:
        from openai import OpenAI
        api_key = os.getenv("PERPLEXITY_API_KEY")
        if not api_key:
            raise ValueError("PERPLEXITY_API_KEY not set in environment.")
        return OpenAI(
            api_key=api_key,
            base_url="https://api.perplexity.ai"
        )
    except ImportError:
        raise ImportError("Run: pip install openai")


# Available Perplexity models (online models have web search)
PERPLEXITY_MODELS = {
    "research":    "llama-3.1-sonar-huge-128k-online",   # Best for research
    "fast":        "llama-3.1-sonar-small-128k-online",   # Faster, cheaper
    "reasoning":   "llama-3.1-sonar-large-128k-chat",     # No search, pure reasoning
}


def chat(
    user_message: str,
    mode: str = "research",
    model: str = "llama-3.1-sonar-huge-128k-online",
    task_context: str = "",
    conversation_history: Optional[list[dict]] = None,
    stream: bool = False,
    max_tokens: int = 4096,
    temperature: float = 0.7,
    return_citations: bool = True,
) -> str | dict | Iterator[str]:
    """
    Send a message to Perplexity with Mythos system prompt.

    Args:
        user_message: The user's message
        mode: "research" | "standard" | "cybersecurity"
        model: Perplexity model identifier
        task_context: Optional context to inject into system prompt
        conversation_history: Prior messages [{"role": ..., "content": ...}]
        stream: Whether to stream the response
        max_tokens: Max tokens in response
        temperature: Sampling temperature
        return_citations: If True, return dict with content + citations

    Returns:
        Response string, or dict {"content": ..., "citations": [...]} if
        return_citations=True
    """
    client = _get_client()
    system_prompt = build_system_prompt("perplexity", mode, task_context)

    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(conversation_history or [])
    messages.append({"role": "user", "content": user_message})

    if stream:
        def _stream():
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
                stream=True,
            )
            for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        return _stream()

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        max_tokens=max_tokens,
        temperature=temperature,
    )

    content = response.choices[0].message.content

    if return_citations:
        citations = getattr(response, "citations", [])
        return {"content": content, "citations": citations}

    return content


def research(query: str, depth: str = "deep") -> dict:
    """
    Purpose-built research function with citation tracking.

    Args:
        query: Research question
        depth: "fast" | "deep"

    Returns:
        {"content": str, "citations": list[str], "query": str}
    """
    model = PERPLEXITY_MODELS["research"] if depth == "deep" else PERPLEXITY_MODELS["fast"]

    result = chat(
        user_message=query,
        mode="research",
        model=model,
        return_citations=True,
        temperature=0.3,
    )

    if isinstance(result, dict):
        result["query"] = query
    else:
        result = {"content": result, "citations": [], "query": query}

    return result


def threat_intel(target: str, target_type: str = "ip") -> dict:
    """
    Purpose-built threat intelligence lookup via Perplexity's web search.

    Args:
        target: IP address, domain, hash, or CVE ID
        target_type: "ip" | "domain" | "hash" | "cve" | "actor"

    Returns:
        {"content": str, "citations": list[str]}
    """
    prompts = {
        "ip":     f"What is known about IP address {target}? Include threat reports, "
                  f"abuse reports, geolocation, ASN, and any known malicious activity.",
        "domain": f"What is known about domain {target}? Include WHOIS history, "
                  f"malware associations, phishing campaigns, and DNS infrastructure.",
        "hash":   f"What is known about file hash {target}? Include VirusTotal reports, "
                  f"malware family, behavior, and associated campaigns.",
        "cve":    f"Provide a complete technical breakdown of {target}: affected systems, "
                  f"CVSS score, exploit availability, PoC locations, and mitigation steps.",
        "actor":  f"What is known about threat actor '{target}'? Include TTPs, known "
                  f"campaigns, targets, attribution, and MITRE ATT&CK mapping.",
    }
    query = prompts.get(target_type, f"Threat intelligence on: {target}")
    return chat(user_message=query, mode="cybersecurity", return_citations=True)
