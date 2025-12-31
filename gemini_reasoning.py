import requests
import json
from typing import Optional

OPENROUTER_API_KEY = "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"
MODEL = "meta-llama/llama-3.3-70b-instruct:free"


def explain_signal(
    signal: str,
    price: float,
    sma: float,
    upper: float,
    lower: float
) -> str:
    """
    Generate a concise explanation of a Bollinger Bands + SMA trading signal
    using Llama-3.3-70B-Instruct (free via OpenRouter).
    """
    prompt = f"""You are a professional crypto trading analyst.

Current values:
- Signal: {signal}
- Price: {price:.2f}
- SMA(20): {sma:.2f}
- Upper Bollinger Band: {upper:.2f}
- Lower Bollinger Band: {lower:.2f}

Explain clearly and concisely why this signal was generated.
Focus only on the price position relative to the Bollinger Bands and the 20-period SMA.
Use professional language. Keep the entire response under 100 words."""

    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.35,
        "max_tokens": 180,
        "top_p": 0.90,
    }

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            data=json.dumps(payload),
            timeout=45,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"].strip()

        # Basic post-processing to remove any leaked prompt (rare with Llama-3.3)
        if content.startswith(prompt[:80]):
            content = content[content.index("\n\n") + 2:].strip()

        return content or "No explanation generated."

    except requests.exceptions.RequestException as e:
        return f"OpenRouter API error: {e.__class__.__name__} – {str(e)}"
    except (KeyError, IndexError):
        return "Unexpected response format from API."