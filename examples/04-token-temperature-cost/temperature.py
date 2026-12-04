import os

import requests

OLLAMA = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
MODEL = os.getenv("CHAT_MODEL", "qwen3:8b")
PROMPT = "给一家咖啡店起 5 个名字，只输出名字。"


def ask(temperature: float) -> str:
    resp = requests.post(
        f"{OLLAMA}/api/chat",
        json={
            "model": MODEL,
            "messages": [{"role": "user", "content": PROMPT}],
            "options": {"temperature": temperature},
            "stream": False,
        },
        timeout=180,
    )
    resp.raise_for_status()
    return resp.json()["message"]["content"].strip()


for temp in [0.0, 0.7, 1.2]:
    print(f"\n--- temperature={temp} ---")
    print(ask(temp))
