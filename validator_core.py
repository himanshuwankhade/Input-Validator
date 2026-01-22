#!/usr/bin/env python3
"""Core validation logic shared between CLI and GUI"""

import json
import os
from typing import Dict, Any, Optional
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Configuration
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
MODEL = "openai/gpt-4o"

# Validation prompt template
VALIDATION_PROMPT = """You are a strict JSON validator. Validate the following user profile data and return ONLY a JSON response with no additional text, markdown, or explanations.

User Profile to Validate:
{input_data}

Validation Requirements:

ERRORS (return in "errors" array):
- If "name" is present but empty
- If "email" is present but does not follow standard email address conventions
- If "age" is present but not a positive number
- If "country" is present but not a valid ISO 3166-1 alpha-2 (two-letter) country code
- If "phone" is present but not in E.164 international format (starting with +)

WARNINGS (return in "warnings" array):
- If "age" indicates a user below 18 years old
- If "name" is unusually short (1-2 characters)
- If "email" uses a known disposable or temporary email domain
- If "phone" country code does not align with the provided "country"

CRITICAL RULES:
1. Only validate fields that are present and not null in the input
2. Ignore missing or null fields completely
3. Do not infer, fabricate, or hallucinate any data
4. Return errors and warnings based ONLY on the actual input values
5. Set "is_valid" to false if ANY errors exist, true otherwise
6. Multiple errors and warnings can coexist

Output MUST match this exact schema:
{{
  "is_valid": boolean,
  "errors": string[],
  "warnings": string[]
}}

Return ONLY valid JSON. No markdown, no code blocks, no explanations."""


def is_valid_schema(data: Dict[str, Any]) -> bool:
    """Check if response matches required schema"""
    return (
        isinstance(data, dict) and
        set(data.keys()) == {"is_valid", "errors", "warnings"} and
        isinstance(data["is_valid"], bool) and
        isinstance(data["errors"], list) and
        isinstance(data["warnings"], list) and
        all(isinstance(e, str) for e in data["errors"]) and
        all(isinstance(w, str) for w in data["warnings"])
    )


def clean_json_response(text: str) -> str:
    """Remove markdown formatting from JSON response"""
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        text = "\n".join(lines[1:-1]) if len(lines) > 2 else text
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()


def parse_llm_response(response_text: str) -> Optional[Dict[str, Any]]:
    """Parse and validate LLM response"""
    try:
        cleaned = clean_json_response(response_text)
        parsed = json.loads(cleaned)
        return parsed if is_valid_schema(parsed) else None
    except json.JSONDecodeError:
        return None


def call_llm(input_data: Dict[str, Any]) -> str:
    """Send validation request to LLM"""
    if not OPENROUTER_API_KEY:
        raise ValueError("OPENROUTER_API_KEY not set in environment")
    
    client = OpenAI(base_url=OPENROUTER_BASE_URL, api_key=OPENROUTER_API_KEY)
    prompt = VALIDATION_PROMPT.format(input_data=json.dumps(input_data, indent=2))
    
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        max_tokens=1000,
    )
    
    return response.choices[0].message.content.strip()


def validate_with_llm(input_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Validate input data using LLM, returns result or None if failed"""
    try:
        response_text = call_llm(input_data)
        return parse_llm_response(response_text)
    except Exception:
        return None
