#!/usr/bin/env python3
"""LLM-Based Input Validator - CLI Version"""

import json
import sys
import os
from typing import Dict, Any
from colorama import init, Fore, Style
from validator_core import validate_with_llm, MODEL, OPENROUTER_API_KEY

init()

# Colors
class Colors:
    BLUE, SUCCESS, ERROR, WARNING, RESET = Fore.BLUE, Fore.GREEN, Fore.RED, Fore.YELLOW, Style.RESET_ALL


def log(message: str, color: str = Colors.BLUE) -> None:
    """Print colored message to stderr"""
    print(f"{color}{message}{Colors.RESET}", file=sys.stderr)


def validate_input(input_data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input data with retry logic"""
    log(f"🔍 Validating with {MODEL}...", Colors.BLUE)
    log("📝 Parsing response...", Colors.BLUE)
    
    # First attempt
    result = validate_with_llm(input_data)
    if result:
        log("✓ Valid response received", Colors.SUCCESS)
        return result
    
    # Retry
    log("⚠ Malformed response, retrying...", Colors.WARNING)
    result = validate_with_llm(input_data)
    if result:
        log("✓ Valid response on retry", Colors.SUCCESS)
        return result
    
    log("✗ Failed after retry", Colors.ERROR)
    sys.exit(1)


def read_json_file(filepath: str) -> Dict[str, Any]:
    """Read and parse JSON file"""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def print_summary(result: Dict[str, Any]) -> None:
    """Print validation summary to stderr"""
    status = "✓ Validation PASSED" if result["is_valid"] else "✗ Validation FAILED"
    color = Colors.SUCCESS if result["is_valid"] else Colors.ERROR
    log(f"\n{status}", color)
    
    if result["errors"]:
        log(f"  Errors: {len(result['errors'])}", Colors.ERROR)
    if result["warnings"]:
        log(f"  Warnings: {len(result['warnings'])}", Colors.WARNING)


def main():
    """Main entry point"""
    if len(sys.argv) != 2:
        log("Usage: python validator.py <input_file.json>", Colors.ERROR)
        sys.exit(1)
    
    try:
        input_file = sys.argv[1]
        log(f"📂 Reading {input_file}...", Colors.BLUE)
        
        input_data = read_json_file(input_file)
        result = validate_input(input_data)
        
        print(json.dumps(result, indent=2))
        print_summary(result)
        
    except (FileNotFoundError, json.JSONDecodeError) as e:
        log(f"Error: {str(e)}", Colors.ERROR)
        sys.exit(1)
    except Exception as e:
        log(f"Unexpected error: {str(e)}", Colors.ERROR)
        sys.exit(1)


if __name__ == "__main__":
    main()
