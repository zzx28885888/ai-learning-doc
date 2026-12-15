"""离线实验：用重合的连续字符检索资料，复用实验 10 的判分规则。"""

import argparse
from pathlib import Path

from run_eval import evaluate, load_rows, summarize

ROOT = Path(__file__).resolve().parent


def pairs(text):
    text = "".join(c for c in text.casefold() if c.isalnum())
    return {text[i:i + 2] for i in range(len(text) - 1)}


class Search:
    @staticmethod
    def retrieve(question, chunks, vectors, k):
        query = pairs(question)
        hits = [(chunk, len(query & features)) for chunk, features in zip(chunks, vectors)]
        # 分数相同时维持原有的文件名顺序，零分资料不当作证据。
        return sorted((hit for hit in hits if hit[1]), key=lambda hit: -hit[1])[:k]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--k", type=int, default=2)
    parser.add_argument("--id", default="q04", help="展开一道题的检索过程")
    args = parser.parse_args()
    chunks = [{"source": f.name, "text": f.read_text(encoding="utf-8")}
              for f in sorted((ROOT / "docs").glob("*.md"))]
    rows = load_rows(ROOT / "eval_set.jsonl")
    if not 1 <= args.k <= len(chunks):
        parser.error("k 须在 1 和文档总数之间")
    row = next((r for r in rows if r["id"] == args.id), None)
    if row is None:
        parser.error("未找到题号，示例：q04")
    vectors = [pairs(c["text"]) for c in chunks]
    results = evaluate(rows, chunks, vectors, Search, args.k, False)
    summary = summarize(results)
    count = sum(r["hit"] is True for r in results)
    misses = [r["id"] for r in results if r["hit"] is False]
    print(f"离线 Hit@{args.k}：{count}/{summary['answerable']}，无答案题 {summary['unanswerable']} 道未评分")
    print("漏题：", "、".join(misses) or "无")
    print(row["id"], row["question"])
    hits = Search.retrieve(row["question"], chunks, vectors, args.k)
    if not hits:
        print("没有重合字符对，不能据此断定资料中无答案。")
    for rank, (chunk, score) in enumerate(hits, 1):
        common = sorted(pairs(row["question"]) & pairs(chunk["text"]))
        print(f"{rank}. {chunk['source']}，重合 {score} 组：{'、'.join(common)}")
    print("参考来源：", "、".join(row["sources"]) or "资料未提供答案")
    print("判分关键词：", "、".join(row["keywords"]) or "无")


if __name__ == "__main__":
    main()
