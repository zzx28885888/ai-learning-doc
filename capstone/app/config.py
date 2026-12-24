"""Runtime configuration. Everything is environment driven so the same code runs locally and in Docker."""

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    db_path: Path
    ollama_base_url: str
    chat_model: str
    embed_model: str
    free_queries: int
    max_upload_bytes: int
    fake_llm: bool
    allow_signup: bool


def load_settings() -> Settings:
    return Settings(
        db_path=Path(os.getenv("DB_PATH", "data/docqa.db")).resolve(),
        ollama_base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/"),
        chat_model=os.getenv("CHAT_MODEL", "qwen3:8b"),
        embed_model=os.getenv("EMBED_MODEL", "nomic-embed-text"),
        free_queries=int(os.getenv("FREE_QUERIES", "50")),
        max_upload_bytes=int(os.getenv("MAX_UPLOAD_BYTES", str(1024 * 1024))),
        fake_llm=os.getenv("FAKE_LLM", "0") == "1",
        allow_signup=os.getenv("ALLOW_SIGNUP", "1") == "1",
    )


settings = load_settings()
