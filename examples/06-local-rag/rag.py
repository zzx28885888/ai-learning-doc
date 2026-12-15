import argparse
import os
import re
from pathlib import Path

import numpy as np
import requests

OLLAMA = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")
CHAT_MODEL = os.getenv("CHAT_MODEL", "qwen3:8b")
DOCS_DIR = Path(os.getenv("DOCS_DIR", "docs"))
TOP_K = int(os.getenv("TOP_K", "4"))
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "80"))


def embed(text: str) -> np.ndarray:
    """优先用新版 /api/embed，失败时回退到旧版 /api/embeddings。"""
    resp = requests.post(
        f"{OLLAMA}/api/embed",
        json={"model": EMBED_MODEL, "input": text},
        timeout=120,
    )
    if resp.status_code in (400, 404):
        resp = requests.post(
            f"{OLLAMA}/api/embeddings",
            json={"model": EMBED_MODEL, "prompt": text},
            timeout=120,
        )
    resp.raise_for_status()
    data = resp.json()

    vec = data.get("embeddings", data.get("embedding"))
    if isinstance(vec, list) and vec and isinstance(vec[0], list):
        vec = vec[0]
    if not vec:
        raise SystemExit(f"embedding 返回为空：{data}")
    v = np.asarray(vec, dtype=np.float32)
    return v / (np.linalg.norm(v) + 1e-8)


def load_chunks(folder: Path) -> list[dict]:
    chunks: list[dict] = []
    for path in sorted(folder.glob("*")):
        if path.suffix.lower() not in {".md", ".txt"}:
            continue
        text = path.read_text(encoding="utf-8")
        paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
        buf = ""
        for para in paras:
            if len(buf) + len(para) > CHUNK_SIZE and buf:
                chunks.append({"source": path.name, "text": buf})
                buf = (buf[-CHUNK_OVERLAP:] + "\n" if CHUNK_OVERLAP else "") + para
            else:
                buf = (buf + "\n" + para).strip()
        if buf:
            chunks.append({"source": path.name, "text": buf})
    return chunks


def retrieve(question: str, chunks: list[dict], vectors: np.ndarray, k: int):
    q = embed(question)
    scores = vectors @ q
    idx = np.argsort(scores)[::-1][:k]
    return [(chunks[i], float(scores[i])) for i in idx]


def answer(question: str, hits) -> str:
    context = "\n\n".join(
        f"[{i + 1}] 来源：{chunk['source']}\n{chunk['text']}"
        for i, (chunk, _) in enumerate(hits)
    )
    prompt = f"""只根据下面的资料回答，不要编造。
如果资料不足，回答“资料中未找到”。
回答后用 [1][2] 标注来源。

资料：
{context}

问题：{question}
"""
    resp = requests.post(
        f"{OLLAMA}/api/chat",
        json={
            "model": CHAT_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "options": {"temperature": 0},
            "stream": False,
        },
        timeout=180,
    )
    resp.raise_for_status()
    return resp.json()["message"]["content"].strip()


def show(question: str, chunks: list[dict], vectors: np.ndarray, k: int) -> None:
    hits = retrieve(question, chunks, vectors, k)
    print("\n--- 检索到的来源 ---")
    for (chunk, score) in hits:
        preview = chunk["text"][:60].replace("\n", " ")
        print(f"{score:.3f}  {chunk['source']}  {preview}...")
    print("\n--- 回答 ---")
    print(answer(question, hits))


def main() -> None:
    parser = argparse.ArgumentParser(description="最小本地 RAG：NumPy + Ollama")
    parser.add_argument("-q", "--question", help="只问一个问题后退出")
    parser.add_argument("--docs", default=str(DOCS_DIR), help="文档目录")
    parser.add_argument("--k", type=int, default=TOP_K, help="检索条数")
    args = parser.parse_args()

    docs_dir = Path(args.docs)
    if not docs_dir.exists():
        raise SystemExit(f"文档目录不存在：{docs_dir}")

    chunks = load_chunks(docs_dir)
    if not chunks:
        raise SystemExit(f"{docs_dir} 里没有 .md 或 .txt 文件")
    print(f"共 {len(chunks)} 个块，embedding 模型：{EMBED_MODEL}")

    vectors = np.stack([embed(chunk["text"]) for chunk in chunks])

    if args.question:
        show(args.question, chunks, vectors, args.k)
        return

    while True:
        q = input("\n问题（输入 q 退出）：").strip()
        if q.lower() == "q":
            break
        if q:
            show(q, chunks, vectors, args.k)


if __name__ == "__main__":
    main()
