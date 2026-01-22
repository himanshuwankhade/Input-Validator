# LLM-Based Input Validator

A Python CLI tool that validates user profile JSON data using OpenAI GPT-4o via OpenRouter. All validation logic is delegated to the LLM using prompt engineering - no hardcoded validation rules.

## 📝 What It Does

Validates JSON user profiles against defined rules:
- **Errors**: Empty name, invalid email, non-positive age, invalid ISO-2 country code, invalid E.164 phone format
- **Warnings**: Age < 18, short name, disposable email, phone/country mismatch
- Returns strict JSON: `{"is_valid": boolean, "errors": [], "warnings": []}`

## 🚀 Setup

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Set API key** in `.env` file:
```
OPENROUTER_API_KEY=your_api_key_here
```
Get your key from: https://openrouter.ai/keys

## 🏃 Running the Validator

**Basic usage**:
```bash
python validator.py test_data/valid_full.json
```

**Example outputs**:
```bash
# Valid input
python validator.py test_data/valid_full.json

# Multiple errors
python validator.py test_data/multiple_errors.json

# Warnings only
python validator.py test_data/warnings_only.json
```

**Output format**:
```json
{
  "is_valid": true,
  "errors": [],
  "warnings": []
}
```

## 🧪 Running Automated Tests

**Set environment variable** (PowerShell):
```powershell
$env:OPENROUTER_API_KEY = "your_api_key_here"
```

**Run evaluations**:
```bash
npx promptfoo eval
```

**View results**:
```bash
npx promptfoo view
```

Tests cover 20+ scenarios including schema validation, error detection, warnings, and edge cases.

## 📁 Project Structure

```
Input-Validator/
├── validator.py              # Main CLI script
├── validator_core.py         # Shared validation logic
├── openrouter_provider.py    # Promptfoo custom provider
├── promptfooconfig.yaml      # Test configuration
├── requirements.txt          # Python dependencies
├── .env                      # API key (create from .env.example)
└── test_data/               # Sample JSON files
```

## 🔧 Technical Details

- **Model**: OpenAI GPT-4o (pinned, no fallback)
- **Temperature**: 0 (deterministic)
- **Validation**: Pure LLM-based, no regex or helper libraries
- **Standards**: ISO 3166-1 alpha-2 (country), E.164 (phone), email conventions

---

Built using OpenAI GPT-4o via OpenRouter | Pure prompt engineering approach
