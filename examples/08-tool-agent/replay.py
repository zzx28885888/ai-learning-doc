"""用预设动作回放实验 08。仅在临时目录中核对文件，不需要网络和模型。"""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import agent


def action(tool, **args):
    return json.dumps({"tool": tool, "args": args}, ensure_ascii=False)


def final(text):
    return json.dumps({"final": text}, ensure_ascii=False)


CALC = action("calculate", expression="120*3*4")
SAVE = action("write_file", path="budget.txt", content="1440 元")
SAVED = final("已保存 1440 元。")
CASES = {
    "approve": ([CALC, SAVE, SAVED], ["y"], "1440 元"),
    "decline": ([CALC, SAVE, final("预算 1440 元，按要求未写入。")], ["n"], None),
    "false-report": ([CALC, SAVE, SAVED], ["n"], None),
    "revise": ([SAVE, action("write_file", path="budget.txt", content="1500 元"),
                final("第二次写入未获确认。")], ["y", "n"], "1440 元"),
    "retry": ([action("calculate", expression="1/0"), CALC, final("预算为 1440 元。")], [], None),
    "limit": ([action("missing_tool")] * 4, [], None),
}


def replay(case):
    actions, confirmations, expected = CASES[case]
    steps, answers = iter(actions), iter(confirmations)

    def next_action(messages):
        if len(messages) > 2:
            print("程序回传：", messages[-1]["content"])
        return next(steps)

    def confirm(prompt):
        answer = next(answers)
        print(prompt, answer)
        return answer

    print(f"\n场景：{case}（预设回复，非模型输出）")
    with TemporaryDirectory() as folder:
        target = Path(folder) / "budget.txt"
        with (patch.object(agent, "ask_model", next_action),
              patch.object(agent, "OUTPUT_DIR", Path(folder)),
              patch.object(agent, "MAX_STEPS", 4),
              patch("builtins.input", confirm)):
            agent.run("计算 4 人 3 天每天每人 120 元的预算，按确认结果写入。")
        actual = target.read_text(encoding="utf-8") if target.exists() else None
        print("核对临时文件：", actual if actual is not None else "不存在")
        if actual != expected or next(steps, None) is not None or next(answers, None) is not None:
            raise RuntimeError("实际步骤、确认次数或文件内容与预期不同")
        if case == "false-report":
            print("复核：已复现错误声明，模型文字和实际写入结果不一致。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", default="all", choices=["all", *CASES])
    selected = parser.parse_args().case
    for name in CASES if selected == "all" else [selected]:
        replay(name)
