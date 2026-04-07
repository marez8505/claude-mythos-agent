"""
OpenAI GPT Adapter
-------------------
Wraps the OpenAI API with Mythos-optimized settings.
"""

import os
from typing import Optional, Iterator
from prompts.mythos_system import build_system_prompt


def _get_client():
    try:
        from openai import OpenAI
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not set in environment.")
        return OpenAI(api_key=api_key)
    except ImportError:
        raise ImportError("Run: pip install openai")


def chat(
    user_message: str,
    mode: str = "standard",
    model: str = "gpt-4o",
    task_context: str = "",
    conversation_history: Optional[list[dict]] = None,
    stream: bool = False,
    max_tokens: int = 4096,
    temperature: float = 0.7,
) -> str | Iterator[str]:
    """
    Send a message to GPT with Mythos system prompt.

    Args:
        user_message: The user's message
        mode: "standard" | "cybersecurity" | "coding" | "agentic" | "research"
        model: OpenAI model identifier (gpt-4o, gpt-4o-mini, o1, etc.)
        task_context: Optional context to inject into system prompt
        conversation_history: Prior messages [{"role": ..., "content": ...}]
        stream: Whether to stream the response
        max_tokens: Max tokens in response
        temperature: Sampling temperature

    Returns:
        Full response string (or stream iterator if stream=True)
    """
    client = _get_client()
    system_prompt = build_system_prompt("openai", mode, task_context)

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
    else:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
        )
        return response.choices[0].message.content


def chat_with_functions(
    user_message: str,
    functions: list[dict],
    mode: str = "agentic",
    model: str = "gpt-4o",
    task_context: str = "",
    conversation_history: Optional[list[dict]] = None,
    max_tokens: int = 4096,
) -> dict:
    """
    Send a message to GPT with function calling enabled.

    Args:
        functions: List of function definitions in OpenAI format
        (other args same as chat())

    Returns:
        Full API response object for function call handling
    """
    client = _get_client()
    system_prompt = build_system_prompt("openai", mode, task_context)

    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(conversation_history or [])
    messages.append({"role": "user", "content": user_message})

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        max_tokens=max_tokens,
        tools=[{"type": "function", "function": f} for f in functions],
        tool_choice="auto",
    )
    return response


def structured_output(
    user_message: str,
    response_format: dict,
    mode: str = "standard",
    model: str = "gpt-4o",
    task_context: str = "",
) -> dict:
    """
    Get a structured JSON response from GPT using OpenAI's structured outputs.

    Args:
        response_format: JSON schema defining the expected output format
        (other args same as chat())

    Returns:
        Parsed dict matching the response_format schema
    """
    import json
    client = _get_client()
    system_prompt = build_system_prompt("openai", mode, task_context)

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message},
    ]

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format={"type": "json_schema", "json_schema": response_format},
    )
    return json.loads(response.choices[0].message.content)
