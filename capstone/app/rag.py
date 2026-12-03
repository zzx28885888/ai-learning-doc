"""Retrieval and generation. Deliberately small so every step stays inspectable."""

import hashlib
import re
from pathlib import Path

import numpy as np
import requests

from .config import settings


def fake_embedding(text: str, dim: int = 64) -> list[float]:
    """Deterministic offline embedding for tests and demos without Ollama."""
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    raw = np.frombuffer((digest * ((dim // len(digest)) + 1))[:dim], dtype=np.uint8)
    vec = raw.astype(np.float32) - 127.5
    return (vec / (np.linalg.norm(vec) + 1e-8)).tolist()


def _normalize(vec: list[float]) -> list[float]:
    arr = np.asarray(vec, dtype=np.float32)
    return (arr / (np.linalg.norm(arr) + 1e-8)).tolist()


def embed_texts(texts: list[str]) -> list[list[float]]:
    if settings.fake_llm:
        return [fake_embedding(text) for text in texts]

    resp = requests.post(
        f"{settings.ollama_base_url}/api/embed",
        json={"model": settings.embed_model, "input": texts},
        timeout=180,
    )
    if resp.status_code in (400, 404):
        vectors = []
        for text in texts:
            old = requests.post(
                f"{settings.ollama_base_url}/api/embeddings",
                json={"model": settings.embed_model, "prompt": text},
                timeout=180,
            )
            old.raise_for_status()
            vectors.append(old.json()["embedding"])
        return [_normalize(vec) for vec in vectors]

    resp.raise_for_status()
    data = resp.json()
    vectors = data.get("embeddings")
    if vectors is None:
        vectors = [data["embedding"]]
    if len(vectors) != len(texts):
        raise RuntimeError(f"embedding 数量不匹配：{len(vectors)} != {len(texts)}")
    return [_normalize(vec) for vec in vectors]


def chunk_text(text: str, size: int = 500, overlap: int = 80) -> list[str]:
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks: list[str] = []
    buf = ""
    for para in paragraphs:
        if len(buf) + len(para) > size and buf:
            chunks.append(buf)
            buf = (buf[-overlap:] + "\n" + para).strip()
        else:
            buf = (buf + "\n" + para).strip()
    if buf:
        chunks.append(buf)
    return chunks


def retrieve(question: str, chunks: list[dict], k: int = 4) -> list[tuple[dict, float]]:
    if not chunks:
        return []
    q = np.asarray(embed_texts([question])[0], dtype=np.float32)
    matrix = np.asarray([c["embedding"] for c in chunks], dtype=np.float32)
    scores = matrix @ q
    top = np.argsort(scores)[::-1][:k]
    return [(chunks[i], float(scores[i])) for i in top]


def chat(messages: list[dict], temperature: float = 0.0) -> str:
    if settings.fake_llm:
        return "（测试模式）根据提供的资料，答案见引用来源。"

    resp = requests.post(
        f"{settings.ollama_base_url}/api/chat",
        json={
            "model": settings.chat_model,
            "messages": messages,
            "options": {"temperature": temperature},
            "stream": False,
        },
        timeout=180,
    )
    resp.raise_for_status()
    return resp.json()["message"]["content"].strip()


def answer(question: str, hits: list[tuple[dict, float]]) -> str:
    if not hits:
        return "资料中未找到。请先上传文档，或换一种问法。"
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
    return chat([{"role": "user", "content": prompt}])


def build_sources(hits: list[tuple[dict, float]]) -> list[dict]:
    return [
        {
            "document": chunk["source"],
            "preview": chunk["text"][:160].replace("\n", " "),
            "score": round(score, 4),
        }
        for chunk, score in hits
    ]


def read_upload(name: str, data: bytes) -> str:
    suffix = Path(name).suffix.lower()
    if suffix not in {".md", ".txt"}:
        raise ValueError("只支持 .md 和 .txt")
    return data.decode("utf-8", errors="replace")
