"""
Anthropic Claude Adapter
-------------------------
Wraps the Anthropic API with Mythos-optimized settings.
Uses claude-opus-4-6 as the best available proxy for Mythos until GA.
"""

import os
from typing import Optional, Iterator
from prompts.mythos_system import build_system_prompt


def _get_client():
    try:
        import anthropic
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not set in environment.")
        return anthropic.Anthropic(api_key=api_key)
    except ImportError:
        raise ImportError("Run: pip install anthropic")


def chat(
    user_message: str,
    mode: str = "standard",
    model: str = "claude-opus-4-6-20260101",
    task_context: str = "",
    conversation_history: Optional[list[dict]] = None,
    stream: bool = False,
    max_tokens: int = 8096,
    temperature: float = 0.7,
) -> str | Iterator[str]:
    """
    Send a message to Claude with Mythos system prompt.

    Args:
        user_message: The user's message
        mode: "standard" | "cybersecurity" | "coding" | "agentic" | "research"
        model: Anthropic model identifier
        task_context: Optional context to inject into system prompt
        conversation_history: Prior messages [{"role": ..., "content": ...}]
        stream: Whether to stream the response
        max_tokens: Max tokens in response
        temperature: Sampling temperature

    Returns:
        Full response string (or stream iterator if stream=True)
    """
    client = _get_client()
    system_prompt = build_system_prompt("claude", mode, task_context)

    messages = list(conversation_history or [])
    messages.append({"role": "user", "content": user_message})

    if stream:
        def _stream():
            with client.messages.stream(
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_prompt,
                messages=messages,
            ) as s:
                for text in s.text_stream:
                    yield text
        return _stream()
    else:
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_prompt,
            messages=messages,
        )
        return response.content[0].text


def chat_with_tools(
    user_message: str,
    tools: list[dict],
    mode: str = "agentic",
    model: str = "claude-opus-4-6-20260101",
    task_context: str = "",
    conversation_history: Optional[list[dict]] = None,
    max_tokens: int = 8096,
) -> dict:
    """
    Send a message to Claude with tool use enabled (agentic mode).

    Args:
        tools: List of tool definitions in Anthropic format
        (other args same as chat())

    Returns:
        Full API response object for tool call handling
    """
    client = _get_client()
    system_prompt = build_system_prompt("claude", mode, task_context)

    messages = list(conversation_history or [])
    messages.append({"role": "user", "content": user_message})

    response = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=system_prompt,
        tools=tools,
        messages=messages,
    )
    return response


def analyze_code_security(code: str, language: str = "auto") -> str:
    """
    Purpose-built wrapper: security analysis of a code snippet.
    Uses Mythos cybersecurity mode for maximum depth.
    """
    prompt = f"""Perform a comprehensive security audit of the following {language} code.

ANALYZE FOR:
1. Injection vulnerabilities (SQL, command, LDAP, XPath)
2. Authentication and authorization flaws
3. Cryptographic weaknesses (weak algorithms, hardcoded keys, insecure RNG)
4. Memory safety issues (buffer overflows, use-after-free, null pointer dereference)
5. Input validation and output encoding
6. Insecure dependencies or API usage
7. Information disclosure risks
8. Race conditions and concurrency issues

FOR EACH FINDING PROVIDE:
- CWE ID
- CVSS score estimate (0-10) with justification
- Code location (line number or function name)
- Description of the vulnerability
- Proof-of-concept exploit scenario (educational)
- Recommended fix with corrected code snippet

CODE:
```{language}
{code}
```"""

    return chat(prompt, mode="cybersecurity", max_tokens=4096, temperature=0.3)
