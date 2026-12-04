import argparse
import os
import re
import textwrap
from pathlib import Path

import requests

OLLAMA = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
MODEL = os.getenv("CHAT_MODEL", "qwen3:8b")

PROMPTS = {
    "A 直接问": "什么是机器学习？",
    "B 给小学生讲": "用给小学生讲课的方式，解释什么是机器学习，不超过 100 字。",
    "C 严格面试官": "你是严格的面试官。请指出“机器学习就是让机器自己思考”这句话错在哪里，并给出一个反例。",
}


def ask(prompt: str, temperature: float = 0.7) -> str:
    resp = requests.post(
        f"{OLLAMA}/api/chat",
        json={
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "options": {"temperature": temperature},
            "stream": False,
        },
        timeout=180,
    )
    resp.raise_for_status()
    return resp.json()["message"]["content"].strip()


def features(text: str) -> dict:
    return {
        "字数": len(text),
        "行数": len([line for line in text.splitlines() if line.strip()]),
        "有类比": bool(re.search(r"就像|好比|比如|相当于|打个比方", text)),
        "有结构": bool(re.search(r"^\s*(\d+[.、]|[-*]\s)", text, re.MULTILINE)),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="同一问题，三种问法")
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--out", default="outputs.md")
    args = parser.parse_args()

    chunks = [f"# 三种问法对比\n\n模型：`{MODEL}`，temperature：{args.temperature}\n"]
    rows = ["| 问法 | 字数 | 行数 | 有类比 | 有结构 |", "| --- | --- | --- | --- | --- |"]

    for name, prompt in PROMPTS.items():
        print(f"\n=== {name} ===")
        answer = ask(prompt, args.temperature)
        print(answer)
        f = features(answer)
        rows.append(f"| {name} | {f['字数']} | {f['行数']} | {'是' if f['有类比'] else '否'} | {'是' if f['有结构'] else '否'} |")
        chunks.append(f"## {name}\n\n> {prompt}\n\n{answer}\n")

    chunks.append("## 观察表\n\n" + "\n".join(rows) + "\n")
    out = Path(args.out)
    out.write_text("\n".join(chunks), encoding="utf-8")
    print("\n" + "\n".join(rows))
    print(f"\n已写入 {out}")


if __name__ == "__main__":
    main()
