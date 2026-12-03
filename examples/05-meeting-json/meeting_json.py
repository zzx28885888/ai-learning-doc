import argparse
import json
import os
from typing import Any

import requests
from jsonschema import Draft7Validator

OLLAMA = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
MODEL = os.getenv("CHAT_MODEL", "qwen3:8b")
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "1"))

SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "owner": {"type": "string"},
                    "task": {"type": "string"},
                    "due": {"type": "string"},
                    "priority": {"type": "string", "enum": ["high", "medium", "low"]},
                },
                "required": ["owner", "task", "due", "priority"],
            },
        }
    },
    "required": ["items"],
}

PROMPT = """你是会议纪要助理。
把下面的会议记录转成待办事项。
只输出 JSON，不要 Markdown 代码块，不要解释。
必须符合这个 Schema：
{schema}

规则：
- owner 找不到就写“未指定”
- due 找不到就写“未指定”
- priority 根据语气判断，不确定写 medium

会议记录：
{notes}
"""

DEFAULT_NOTES = """
小王说下周三前把合同发给客户，这个很急。
小李负责跟进预算，周五前确认。
服务器迁移这周做完，下周一测试，优先级中等。
"""


def call_model(prompt: str) -> str:
    resp = requests.post(
        f"{OLLAMA}/api/chat",
        json={
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "options": {"temperature": 0},
            "stream": False,
        },
        timeout=180,
    )
    resp.raise_for_status()
    return resp.json()["message"]["content"].strip()


def parse_json(text: str) -> dict[str, Any]:
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0]
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        text = text[start : end + 1]
    return json.loads(text)


def validate(data: Any) -> list[str]:
    validator = Draft7Validator(SCHEMA)
    errors = sorted(validator.iter_errors(data), key=lambda e: list(e.path))
    return [f"{'/'.join(map(str, e.path)) or '<root>'}: {e.message}" for e in errors]


def extract(notes: str) -> dict[str, Any]:
    prompt = PROMPT.format(
        schema=json.dumps(SCHEMA, ensure_ascii=False, indent=2),
        notes=notes,
    )
    last_text = ""
    for attempt in range(MAX_RETRIES + 1):
        last_text = call_model(prompt)
        try:
            data = parse_json(last_text)
        except json.JSONDecodeError as e:
            errors = [f"JSON 解析失败：{e}"]
        else:
            errors = validate(data)
        if not errors:
            return data
        if attempt >= MAX_RETRIES:
            raise SystemExit(
                "输出不符合 Schema：\n- "
                + "\n- ".join(errors)
                + "\n\n原始输出：\n"
                + last_text
            )
        prompt += (
            "\n\n上一次输出不符合 Schema：\n- "
            + "\n- ".join(errors)
            + "\n请只输出修正后的 JSON。"
        )
    raise AssertionError("unreachable")


def main() -> None:
    parser = argparse.ArgumentParser(description="把会议记录转成结构化待办 JSON")
    parser.add_argument("-f", "--file", help="会议记录文件路径")
    parser.add_argument("-t", "--text", help="直接传入会议记录文本")
    args = parser.parse_args()

    if args.file:
        notes = open(args.file, encoding="utf-8").read()
    elif args.text:
        notes = args.text
    else:
        notes = DEFAULT_NOTES

    result = extract(notes)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
