#!/usr/bin/env python3
"""读者本地环境自检脚本（仅使用 Python 标准库）。

检查项：
1. Python 版本是否满足 >= 3.10
2. 本地 Ollama 服务连通性与已拉取模型列表
3. 当前环境变量 CHAT_MODEL / EMBED_MODEL 是否匹配已安装模型
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

DEFAULT_OLLAMA_URL = "http://localhost:11434"
DEFAULT_CHAT_MODEL = "qwen3:8b"
DEFAULT_EMBED_MODEL = "nomic-embed-text"


def check_python() -> bool:
    major, minor, micro = sys.version_info[:3]
    ok = (major, minor) >= (3, 10)
    status = "OK" if ok else "WARN"
    print(f"[{status}] Python 版本：{major}.{minor}.{micro}（建议 >= 3.10）")
    return ok


def fetch_ollama_models(base_url: str) -> list[str] | None:
    url = f"{base_url.rstrip('/')}/api/tags"
    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"[WARN] 无法连接 Ollama（{url}）：{exc}")
        print("       如使用云端 OpenAI 兼容 API，可忽略本项；如用本地模型请先启动 Ollama。")
        return None

    models = [item.get("name", "") for item in data.get("models", []) if item.get("name")]
    print(f"[OK]   Ollama 已连接（{base_url}），已安装模型 {len(models)} 个")
    for name in models[:10]:
        print(f"       - {name}")
    if len(models) > 10:
        print(f"       ... 其余 {len(models) - 10} 个省略")
    return models


def check_model_match(label: str, target: str, installed: list[str]) -> bool:
    expected = target if ":" in target.rsplit("/", 1)[-1] else target + ":latest"
    matched = target in installed or expected in installed
    if matched:
        print(f"[OK]   {label} 已就绪：{target}")
    else:
        print(f"[WARN] 未找到 {label}：{target}")
        print(f"       可执行 `ollama pull {target}` 或通过环境变量覆盖。")
    return matched


def main() -> int:
    print("=== AI 入门到实战 · 本地实验环境自检 ===")
    py_ok = check_python()

    base_url = os.getenv("OLLAMA_BASE_URL", DEFAULT_OLLAMA_URL)
    chat_model = os.getenv("CHAT_MODEL", DEFAULT_CHAT_MODEL)
    embed_model = os.getenv("EMBED_MODEL", DEFAULT_EMBED_MODEL)

    models = fetch_ollama_models(base_url)
    if models is None:
        return 1
    chat_ok = check_model_match("CHAT_MODEL", chat_model, models)
    embed_ok = check_model_match("EMBED_MODEL", embed_model, models)

    return 0 if py_ok and chat_ok and embed_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
