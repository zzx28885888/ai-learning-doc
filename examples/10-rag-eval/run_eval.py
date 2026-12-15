import argparse
import importlib.util
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAG_PATH = HERE.parent / "06-local-rag" / "rag.py"


def load_rag_module():
    spec = importlib.util.spec_from_file_location("rag06", RAG_PATH)
    if spec is None or spec.loader is None:
        raise SystemExit(f"找不到 {RAG_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_rows(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def evaluate(rows, chunks, vectors, rag, k: int, judge: bool) -> list[dict]:
    results = []
    for row in rows:
        hits = rag.retrieve(row["question"], chunks, vectors, k)
        top = hits[0] if hits else ({"source": "", "text": ""}, 0.0)
        joined = "\n".join(chunk["text"] for chunk, _ in hits)
        sources = {chunk["source"] for chunk, _ in hits}
        source_hit = bool(sources & set(row["sources"])) if row["sources"] else None
        keyword_hit = (
            any(keyword in joined for keyword in row["keywords"])
            if row["keywords"]
            else None
        )
        hit = bool(source_hit and keyword_hit) if row["type"] == "answerable" else None

        answer = None
        refusal = None
        if judge and row["type"] == "unanswerable":
            answer = rag.answer(row["question"], hits)
            refusal = any(marker in answer for marker in ["未找到", "未提供", "没有", "无法", "不知道"])

        results.append(
            {
                "id": row["id"],
                "type": row["type"],
                "question": row["question"],
                "top1": top[0]["source"],
                "top1_score": round(top[1], 4),
                "source_hit": source_hit,
                "keyword_hit": keyword_hit,
                "hit": hit,
                "refusal": refusal,
                "review_answer": answer,
            }
        )
    return results


def summarize(results: list[dict]) -> dict:
    answerable = [r for r in results if r["type"] == "answerable"]
    unanswerable = [r for r in results if r["type"] == "unanswerable"]
    judged = [r for r in unanswerable if r["refusal"] is not None]
    return {
        "total": len(results),
        "answerable": len(answerable),
        "hit_at_k": sum(1 for r in answerable if r["hit"]) / len(answerable) if answerable else 0,
        "source_hit_at_k": sum(1 for r in answerable if r["source_hit"]) / len(answerable) if answerable else 0,
        "keyword_hit_at_k": sum(1 for r in answerable if r["keyword_hit"]) / len(answerable) if answerable else 0,
        "unanswerable": len(unanswerable),
        "refusal_accuracy": (
            sum(1 for r in judged if r["refusal"]) / len(judged) if judged else None
        ),
    }


def print_report(results: list[dict], summary: dict, k: int) -> None:
    print(f"\nHit@{k} = {summary['hit_at_k']:.2f} "
          f"({sum(1 for r in results if r['hit'])}/{summary['answerable']})")
    print(f"来源命中 = {summary['source_hit_at_k']:.2f}  "
          f"关键词命中 = {summary['keyword_hit_at_k']:.2f}")
    if summary["refusal_accuracy"] is not None:
        print(f"拒答正确率 = {summary['refusal_accuracy']:.2f}")

    print(f"\n| id | 类型 | Top1 | 分数 | 命中 | 问题 |")
    print("| --- | --- | --- | --- | --- | --- |")
    for r in results:
        mark = "✅" if r["hit"] else ("—" if r["hit"] is None else "❌")
        print(f"| {r['id']} | {r['type']} | {r['top1']} | {r['top1_score']:.3f} | {mark} | {r['question']} |")

    misses = [r for r in results if r["hit"] is False]
    if misses:
        print("\n未命中：")
        for r in misses:
            print(f"- {r['id']} {r['question']}  (top1={r['top1']}, source={r['source_hit']}, keyword={r['keyword_hit']})")


def main() -> None:
    parser = argparse.ArgumentParser(description="RAG 检索评测：Hit@k + 来源/关键词命中")
    parser.add_argument("--docs", default=str(HERE / "docs"), help="文档目录")
    parser.add_argument("--eval", default=str(HERE / "eval_set.jsonl"), help="评测集 JSONL")
    parser.add_argument("--k", type=int, default=4, help="检索条数")
    parser.add_argument("--judge", action="store_true", help="对无答案问题调用模型检查是否拒答")
    parser.add_argument("--out", default=str(HERE / "results.json"), help="结果 JSON")
    args = parser.parse_args()

    if args.k < 1:
        parser.error("k 必须是正整数")
    import numpy as np

    rag = load_rag_module()
    docs_dir = Path(args.docs)
    chunks = rag.load_chunks(docs_dir)
    if not chunks:
        raise SystemExit(f"{docs_dir} 里没有 .md 或 .txt 文件")

    print(f"文档块：{len(chunks)}，embedding：{os.getenv('EMBED_MODEL', 'nomic-embed-text')}，k={args.k}")
    vectors = np.stack([rag.embed(chunk["text"]) for chunk in chunks])
    rows = load_rows(Path(args.eval))

    results = evaluate(rows, chunks, vectors, rag, args.k, args.judge)
    summary = summarize(results)
    print_report(results, summary, args.k)

    payload = {"summary": summary, "results": results}
    Path(args.out).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n结果已写入 {args.out}")


if __name__ == "__main__":
    main()
