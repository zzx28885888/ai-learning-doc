import argparse
import ast
import json
import operator
import os
from pathlib import Path

OLLAMA = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
MODEL = os.getenv("CHAT_MODEL", "qwen3:8b")
MAX_STEPS = int(os.getenv("MAX_STEPS", "6"))
OUTPUT_DIR = Path(os.getenv("AGENT_OUTPUT_DIR", "output")).resolve()


def get_weather(city: str, date: str = "今天") -> dict:
    """模拟天气；真实场景接天气 API。"""
    data = {
        "杭州": {"今天": "晴，22–28℃", "明天": "小雨，18–22℃"},
        "北京": {"今天": "多云，15–24℃", "明天": "晴，14–25℃"},
    }
    return {"city": city, "date": date, "weather": data.get(city, {}).get(date, "未知")}


_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def calculate(expression: str) -> dict:
    """只允许数字和 + - * / **，避免 eval 执行任意代码。"""

    def ev(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.operand))
        raise ValueError("unsupported expression")

    try:
        return {"result": ev(ast.parse(expression, mode="eval").body)}
    except Exception as e:
        return {"error": str(e)}


def write_file(path: str, content: str) -> dict:
    """写入 output/ 目录，禁止跳出。"""
    OUTPUT_DIR.mkdir(exist_ok=True)
    target = (OUTPUT_DIR / path).resolve()
    if OUTPUT_DIR not in target.parents and target != OUTPUT_DIR:
        return {"error": "路径越界，只允许写入 output/"}
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return {"ok": True, "path": str(target), "bytes": len(content.encode("utf-8"))}


TOOLS = {"get_weather": get_weather, "calculate": calculate, "write_file": write_file}

SYSTEM = """你是一个会使用工具的助手。
每一步只输出一个 JSON，不要输出其他文字。
格式：
{"thought":"简短思考","tool":"工具名","args":{...}}
或
{"thought":"简短思考","final":"最终答案"}

可用工具：
- get_weather(city, date="今天")
- calculate(expression)  只支持 + - * / ** 和数字
- write_file(path, content)  写入 output/ 目录，有副作用，需用户确认

规则：
- 最多 __MAX_STEPS__ 步。
- 信息足够就输出 final。
- 不要编造工具结果。
- 工具报错时，可以修正参数重试一次；仍失败就说明原因。
""".replace("__MAX_STEPS__", str(MAX_STEPS))


def ask_model(messages: list[dict]) -> str:
    import requests

    r = requests.post(
        f"{OLLAMA}/api/chat",
        json={
            "model": MODEL,
            "messages": messages,
            "options": {"temperature": 0},
            "stream": False,
        },
        timeout=180,
    )
    r.raise_for_status()
    return r.json()["message"]["content"].strip()


def parse_json(text: str) -> dict:
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0]
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        text = text[start : end + 1]
    return json.loads(text)


def run(task: str) -> None:
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": task},
    ]
    for step in range(1, MAX_STEPS + 1):
        raw = ask_model(messages)
        print(f"\n[step {step}] {raw}")
        try:
            action = parse_json(raw)
        except json.JSONDecodeError:
            print("模型输出不是合法 JSON，结束。")
            return

        if "final" in action:
            print("\n=== 最终答案 ===")
            print(action["final"])
            return

        name = action.get("tool")
        args = action.get("args", {})
        if name not in TOOLS:
            messages.append({"role": "assistant", "content": raw})
            messages.append({"role": "user", "content": f"工具 {name} 不存在，请重新选择。"})
            continue

        if name == "write_file":
            print(f"\n即将写入文件：{args}")
            if input("确认？(y/N) ").lower() != "y":
                messages.append({"role": "assistant", "content": raw})
                messages.append({"role": "user", "content": "用户拒绝写入，请换一种方式或结束。"})
                continue

        try:
            result = TOOLS[name](**args)
        except Exception as e:
            result = {"error": str(e)}

        messages.append({"role": "assistant", "content": raw})
        messages.append(
            {"role": "user", "content": f"工具结果：{json.dumps(result, ensure_ascii=False)}"}
        )

    print("\n达到最大步数，停止。")


def main() -> None:
    parser = argparse.ArgumentParser(description="最小工具 Agent：天气、算数、写文件")
    parser.add_argument(
        "task",
        nargs="?",
        default="杭州明天天气如何？如果下雨，帮我算一下 3 天的室内活动预算：每天 120 元，共 4 人。",
    )
    args = parser.parse_args()
    print(f"模型：{MODEL}")
    run(args.task)


if __name__ == "__main__":
    main()
