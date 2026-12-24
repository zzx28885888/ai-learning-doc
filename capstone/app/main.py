"""DocQA: a small but complete document Q&A API (auth + ingest + RAG + quota)."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from . import db, rag
from .config import settings
from .security import hash_key, new_api_key, require_user

WEB_DIR = Path(__file__).resolve().parent.parent / "web"


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init_db()
    yield


app = FastAPI(title="DocQA", version="0.1.0", lifespan=lifespan)


class SignupIn(BaseModel):
    email: str = Field(min_length=3, max_length=200)


class AskIn(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    k: int = Field(default=4, ge=1, le=8)


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(WEB_DIR / "index.html")


@app.get("/healthz")
def healthz() -> dict:
    return {"ok": True}


@app.post("/v1/signup", status_code=201)
def signup(body: SignupIn) -> dict:
    if not settings.allow_signup:
        raise HTTPException(status_code=403, detail={"code": "signup_disabled"})
    email = body.email.strip().lower()
    if "@" not in email or email.startswith("@") or email.endswith("@"):
        raise HTTPException(status_code=422, detail={"code": "invalid_email"})
    api_key = new_api_key()
    try:
        user = db.create_user(email, hash_key(api_key))
    except ValueError as e:
        raise HTTPException(status_code=409, detail={"code": "email_exists", "message": str(e)})
    return {
        "api_key": api_key,
        "note": "API key 只显示一次，请立即保存。",
        "user": {
            "id": user["id"],
            "email": user["email"],
            "plan": user["plan"],
            "limit": settings.free_queries,
        },
    }


@app.get("/v1/me")
def me(user: dict = Depends(require_user)) -> dict:
    return {
        "id": user["id"],
        "email": user["email"],
        "plan": user["plan"],
        "queries_used": user["queries_used"],
        "limit": settings.free_queries if user["plan"] == "free" else None,
    }


@app.post("/v1/documents", status_code=201)
def upload_document(
    file: UploadFile = File(...),
    user: dict = Depends(require_user),
) -> dict:
    data = file.file.read(settings.max_upload_bytes + 1)
    if len(data) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=413,
            detail={"code": "file_too_large", "limit": settings.max_upload_bytes},
        )
    try:
        text = rag.read_upload(file.filename or "", data)
    except ValueError as e:
        raise HTTPException(status_code=415, detail={"code": "unsupported_type", "message": str(e)})

    pieces = rag.chunk_text(text)
    if not pieces:
        raise HTTPException(status_code=422, detail={"code": "empty_document"})
    vectors = rag.embed_texts(pieces)
    document_id = db.add_document(
        user["id"],
        file.filename or "untitled.md",
        [{"text": piece, "embedding": vec} for piece, vec in zip(pieces, vectors)],
    )
    return {"id": document_id, "name": file.filename, "chunks": len(pieces)}


@app.get("/v1/documents")
def documents(user: dict = Depends(require_user)) -> dict:
    return {"items": db.list_documents(user["id"])}


@app.post("/v1/ask")
def ask(body: AskIn, user: dict = Depends(require_user)) -> dict:
    chunks = db.list_chunks(user["id"])
    if not chunks:
        raise HTTPException(status_code=409, detail={"code": "no_documents"})

    reservation, usage = db.reserve_query(user["id"], settings.free_queries)
    if reservation is None:
        raise HTTPException(status_code=402, detail=_quota_detail(usage))
    try:
        hits = rag.retrieve(body.question, chunks, body.k)
        text = rag.answer(body.question, hits)
        sources = rag.build_sources(hits)
        db.finish_query(reservation)
    except Exception:
        db.release_query(user["id"], reservation)
        raise

    return {
        "answer": text,
        "sources": sources,
        "usage": usage,
    }


def _quota_detail(usage: dict) -> dict:
    return {
        "code": usage["reason"],
        "message": "免费额度已用完，请升级套餐。",
        "limit": usage.get("limit"),
        "used": usage.get("used"),
    }
