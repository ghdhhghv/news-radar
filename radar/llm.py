"""
Free AI providers, tried in order until one works:
  1. Gemini      (free tier, needs a free key from Google AI Studio - optional)
  2. GitHub Models (free, uses the GitHub token the workflow already has - no setup)
  3. Groq        (free tier, needs a free key - optional backup)
All three speak the same "chat completions" format.
"""
import json
import re

import requests

from . import config


def _providers():
    p = []
    if config.GEMINI_API_KEY:
        p.append(("Gemini", "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
                  config.GEMINI_API_KEY, config.GEMINI_MODEL))
    if config.GITHUB_TOKEN:
        p.append(("GitHub Models", "https://models.github.ai/inference/chat/completions",
                  config.GITHUB_TOKEN, config.GH_MODEL))
    if config.GROQ_API_KEY:
        p.append(("Groq", "https://api.groq.com/openai/v1/chat/completions",
                  config.GROQ_API_KEY, config.GROQ_MODEL))
    return p


def extract_json(text: str):
    fence = chr(96) * 3  # three backticks
    text = re.sub(rf"^{fence}(?:json)?|{fence}$", "", text.strip(), flags=re.M)
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("no JSON object in reply")
    return json.loads(text[start:end + 1])


def ask_json(system: str, user: str):
    """Returns (parsed_json, provider_name). Raises if every provider fails."""
    errors = []
    for name, url, key, model in _providers():
        try:
            r = requests.post(
                url,
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                json={"model": model, "temperature": 0.3, "max_tokens": 3000,
                      "messages": [{"role": "system", "content": system},
                                   {"role": "user", "content": user}]},
                timeout=90,
            )
            if r.status_code != 200:
                errors.append(f"{name}: HTTP {r.status_code} {r.text[:200]}")
                continue
            content = r.json()["choices"][0]["message"]["content"]
            return extract_json(content), name
        except Exception as e:  # try the next provider
            errors.append(f"{name}: {e}")
    raise RuntimeError("All AI providers failed:\n  " + "\n  ".join(errors or ["no provider configured"]))
