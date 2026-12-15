"""把检索、记忆、工具权限分开。分数是预置样本，不调用向量服务。"""
from collections import defaultdict

DOCS = {"A": "差旅标准：每天每人120元。", "B": "设备预算为1500元。", "C": "旧版差旅标准：100元。"}
SKILLS = {"查标准": {"search"}, "算预算": {"search", "calculate"}}


def answer(question, history, skill, budget=20):
    if "search" not in SKILLS.get(skill, set()):
        return "工具未授权"
    query = question
    if "差旅" not in query and "每天" in query and history:
        query = history[-1] + query
    if "差旅" not in query:
        return "请说明是哪项标准"
    scores = defaultdict(float)
    for ranking in (["C", "A"], ["A", "B"]):
        for rank, key in enumerate(ranking, 1):
            if key != "C":  # 示例中 C 已过期
                scores[key] += 1 / (60 + rank)
    for key in sorted(scores, key=scores.get, reverse=True):
        if "差旅" in DOCS[key] and len(DOCS[key]) <= budget:
            return f"[{key}] {DOCS[key]}"
    return "证据不足"


if __name__ == "__main__":
    history = ["差旅"]
    for memory, skill, limit, expected in [
        (history, "查标准", 20, "[A]"), ([], "查标准", 20, "请说明"),
        (history, "查标准", 4, "证据不足"), (history, "写文件", 20, "工具未授权")
    ]:
        result = answer("每天多少？", memory, skill, limit)
        assert result.startswith(expected)
        print(result)
