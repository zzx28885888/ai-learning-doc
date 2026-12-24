"""用现有题集评测实际 DocQA 检索、引用和拒答。"""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from urllib.request import urlopen
from unittest.mock import patch

from run_eval import load_rows

HERE = Path(__file__).resolve().parent


def evaluate(rows, k, chat_provider):
    base = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    embed = os.getenv("EMBED_MODEL", "nomic-embed-text")
    chat = os.getenv("CHAT_MODEL", "qwen3:8b")
    if chat_provider == "strata" and not all(
        os.getenv(key, "").strip() for key in ("STRATA_BASE_URL", "STRATA_MODEL")
    ):
        return "Strata 缺少 STRATA_BASE_URL 或 STRATA_MODEL"
    if os.getenv("FAKE_LLM") == "1":
        return "FAKE_LLM 已启用"
    try:
        with urlopen(base + "/api/tags", timeout=3) as response:
            models = json.load(response)["models"]
    except (OSError, ValueError, KeyError):
        return "DocQA 的 Ollama 嵌入服务不可用"
    installed = {model["name"].removesuffix(":latest") for model in models}
    if embed.removesuffix(":latest") not in installed:
        return f"未安装嵌入模型 {embed}"
    chat_ready = chat_provider == "strata" or chat.removesuffix(":latest") in installed

    sys.path.insert(0, str(HERE.parent.parent / "capstone"))
    try:
        from app import rag
    except ImportError as error:
        return f"DocQA 依赖不可用：{error}"

    if chat_provider == "strata":
        sys.path.insert(0, str(HERE.parent / "00-hello-llm" / "python"))
        from local_chat import chat as local_chat

        def generate(question, hits):
            # 复用 DocQA 的回答提示，评测进程内替换聊天调用。
            with patch.object(rag, "chat", lambda messages: local_chat("strata", messages[0]["content"])):
                return rag.answer(question, hits)
    else:
        generate = rag.answer

    chunks = []
    try:
        for path in sorted((HERE / "docs").glob("*.md")):
            texts = rag.chunk_text(path.read_text(encoding="utf-8"))
            for text, vector in zip(texts, rag.embed_texts(texts), strict=True):
                chunks.append({"source": path.name, "text": text, "embedding": vector})
    except (OSError, RuntimeError, ValueError, KeyError) as error:
        return f"索引失败：{error}"

    for row in rows:
        try:
            hits = rag.retrieve(row["question"], chunks, k)
            row["hits"] = [
                {"number": number, "source": chunk["source"], "text": chunk["text"], "score": score}
                for number, (chunk, score) in enumerate(hits, 1)
            ]
            if row["type"] == "answerable":
                row["same_chunk_hit"] = any(
                    hit["source"] in row["sources"]
                    and all(phrase in hit["text"] for phrase in row["evidence"])
                    for hit in row["hits"]
                )
            if not chat_ready:
                row["error"] = f"未安装回答模型 {chat}"
                continue
            row["answer"] = generate(row["question"], hits)
            row["citations"] = list(dict.fromkeys(
                int(number) for number in re.findall(r"\[([0-9]+)\]", row["answer"])
            ))
            if row["type"] == "answerable" and (
                not row["citations"] or any(not 1 <= n <= len(hits) for n in row["citations"])
            ):
                row["citation_support"] = False
                row["review_note"] = "缺少引用或引用编号越界"
        except (OSError, RuntimeError, ValueError, KeyError) as error:
            row["error"] = f"{type(error).__name__}：{error}"
    return None


def summarize(rows):
    for key, kind in (
        ("same_chunk_hit", "answerable"),
        ("citation_support", "answerable"),
        ("correct_refusal", "unanswerable"),
    ):
        scores = [row[key] for row in rows if row["type"] == kind]
        passed = sum(score is True for score in scores)
        failed = sum(score is False for score in scores)
        pending = len(scores) - passed - failed
        print(f"{key}: {passed}/{len(scores)} 通过，{failed} 失败，{pending} 未测或待复核")
        yield key, {
            "passed": passed, "failed": failed, "pending": pending, "total": len(scores),
            "rate": passed / len(scores) if scores and not pending else None,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--k", type=int, choices=range(1, 9), default=4)
    parser.add_argument("--chat-provider", choices=("ollama", "strata"),
                        default="strata" if os.getenv("STRATA_BASE_URL") else "ollama")
    parser.add_argument("--out", type=Path, help="将逐题报告写入新文件")
    parser.add_argument("--review", type=Path, help="读取人工复核后的报告并重新汇总")
    args = parser.parse_args()
    if args.review:
        report = json.loads(args.review.read_text(encoding="utf-8"))
        for row in report["rows"]:
            for field in ("citation_support", "correct_refusal"):
                value = row[field]
                if value is not None and (
                    type(value) is not bool or row["answer"] is None or not row["review_note"].strip()
                ):
                    parser.error(f"{row['id']} {field} 需要布尔值、模型原答和复核理由")
            if row["citation_support"] is True and (
                not row["citations"] or any(not 1 <= n <= len(row["hits"]) for n in row["citations"])
            ):
                parser.error(f"{row['id']} 缺少有效引用")
    else:
        references = json.loads((HERE / "docqa_reference.json").read_text(encoding="utf-8"))
        rows = [
            {**row, "evidence": references.get(row["id"], []), "hits": [], "answer": None,
             "citations": [], "same_chunk_hit": None, "citation_support": None,
             "correct_refusal": None, "review_note": "", "error": None}
            for row in load_rows(HERE / "eval_set.jsonl")
        ]
        report = {
            "k": args.k,
            "embed_model": os.getenv("EMBED_MODEL", "nomic-embed-text"),
            "chat_provider": args.chat_provider,
            "chat_model": (os.getenv("STRATA_MODEL") if args.chat_provider == "strata"
                           else os.getenv("CHAT_MODEL", "qwen3:8b")),
            "reason": evaluate(rows, args.k, args.chat_provider),
            "rows": rows,
        }
    if report["reason"]:
        print(report["reason"])
    report["summary"] = dict(summarize(report["rows"]))
    if args.out:
        with args.out.open("x", encoding="utf-8") as output:
            json.dump(report, output, ensure_ascii=False, indent=2, allow_nan=False)
            output.write("\n")


if __name__ == "__main__":
    main()
