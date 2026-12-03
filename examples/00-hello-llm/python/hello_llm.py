import os

import requests

OLLAMA = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
MODEL = os.getenv("CHAT_MODEL", "qwen3:8b")
PROMPT = "用三句话解释什么是大语言模型。"


def main() -> None:
    resp = requests.post(
        f"{OLLAMA}/api/chat",
        json={
            "model": MODEL,
            "messages": [{"role": "user", "content": PROMPT}],
            "stream": False,
        },
        timeout=180,
    )
    resp.raise_for_status()
    print(resp.json()["message"]["content"])


if __name__ == "__main__":
    main()
