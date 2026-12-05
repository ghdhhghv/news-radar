"""
Free AI providers, tried in order until one works:
  1. Gemini  (free tier, free key from aistudio.google.com - no card)
  2. Groq    (free tier, free key from console.groq.com - optional backup)
Both speak the same "chat completions" format.
(GitHub Models was retired in July 2026, so it is no longer used.)
"""
import json
import re

import requests

from . import config

GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta/openai"
_gemini_model = None  # resolved once per run


def _pick_gemini_model():
    """Use the configured model if it exists, otherwise the newest general 'flash' model."""
    global _gemini_model
    if _gemini_model:
        return _gemini_model
    _gemini_model = config.GEMINI_MODEL
    try:
        r = requests.get(f"{GEMINI_BASE}/models", timeout=20,
                         headers={"Authorization": f"Bearer {config.GEMINI_API_KEY}"})
        ids = [m["id"].split("/")[-1] for m in r.json().get("data", [])]
        if ids and _gemini_model not in ids:
            bad = ("lite", "image", "tts", "live", "audio", "embedding", "preview", "exp")
            flash = sorted((i for i in ids if "flash" in i and not any(b in i for b in bad)), reverse=True)
            if flash:
                print(f"  (model {_gemini_model} not found - using {flash[0]})")
                _gemini_model = flash[0]
    except Exception:
        pass
    return _gemini_model


def _providers():
    p = []
    if config.GEMINI_API_KEY:
        p.append(("Gemini", f"{GEMINI_BASE}/chat/completions", config.GEMINI_API_KEY, _pick_gemini_model(),
                  {"reasoning_effort": "low"}))
    if config.GROQ_API_KEY:
        p.append(("Groq", "https://api.groq.com/openai/v1/chat/completions",
                  config.GROQ_API_KEY, config.GROQ_MODEL, {}))
    return p


def extract_json(text: str):
    fence = chr(96) * 3  # three backticks
    text = re.sub(rf"^{fence}(?:json)?|{fence}$", "", text.strip(), flags=re.M)
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("no JSON object in reply: " + text[:150])
    return json.loads(text[start:end + 1])


def ask_json(system: str, user: str):
    """Returns (parsed_json, provider_name). Raises if every provider fails."""
    errors = []
    for name, url, key, model, extra in _providers():
        try:
            r = requests.post(
                url,
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                json={"model": model, "temperature": 0.3, "max_tokens": 8000, **extra,
                      "messages": [{"role": "system", "content": system},
                                   {"role": "user", "content": user}]},
                timeout=120,
            )
            if r.status_code != 200:
                errors.append(f"{name} ({model}): HTTP {r.status_code} {r.text[:200]}")
                continue
            content = r.json()["choices"][0]["message"]["content"]
            return extract_json(content), name
        except Exception as e:  # try the next provider
            errors.append(f"{name} ({model}): {e}")
    raise RuntimeError("All AI providers failed:\n  " + "\n  ".join(
        errors or ["no AI key set - add GEMINI_API_KEY in GitHub -> Settings -> Secrets"]))
