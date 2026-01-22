#!/usr/bin/env python3
"""Custom Promptfoo provider for OpenRouter"""

import json
import os
from openai import OpenAI

# OpenRouter configuration
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
MODEL = "openai/gpt-4o"


def call_api(prompt: str, options: dict, context: dict) -> dict:
    """
    Promptfoo custom provider that calls OpenRouter API
    
    Args:
        prompt: The validation prompt with {{input}} already replaced
        options: Provider options (unused)
        context: Test context (unused)
    
    Returns:
        dict with 'output' containing the LLM response
    """
    if not OPENROUTER_API_KEY:
        return {
            "error": "OPENROUTER_API_KEY environment variable not set"
        }
    
    try:
        client = OpenAI(
            base_url=OPENROUTER_BASE_URL,
            api_key=OPENROUTER_API_KEY,
        )
        
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=1000,
        )
        
        output = response.choices[0].message.content.strip()
        
        # Clean markdown if present
        if output.startswith("```"):
            lines = output.split("\n")
            output = "\n".join(lines[1:-1]) if len(lines) > 2 else output
        output = output.strip()
        if output.startswith("```json"):
            output = output[7:]
        if output.endswith("```"):
            output = output[:-3]
        output = output.strip()
        
        return {"output": output}
        
    except Exception as e:
        return {"error": str(e)}
