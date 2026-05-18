from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from funin_rag.config import Settings, settings_from_env
from funin_rag.rag.service import RAGService


class QueryRequest(BaseModel):
    query: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=25)


class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=25)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or settings_from_env()
    app = FastAPI(title="FunIn-RAG", version="0.1.0")

    @app.get("/health")
    def health() -> dict:
        return {
            "status": "ok",
            "index_exists": settings.index_file.exists(),
            "index_path": str(settings.index_file),
        }

    @app.post("/search")
    def search(request: QueryRequest) -> dict:
        service = _load_service(settings)
        return {"results": service.search(request.query, top_k=request.top_k)}

    @app.post("/ask")
    def ask(request: AskRequest) -> dict:
        service = _load_service(settings)
        return service.ask(request.question, top_k=request.top_k)

    return app


def _load_service(settings: Settings) -> RAGService:
    if not settings.index_file.exists():
        raise HTTPException(
            status_code=404,
            detail=(
                "Vector index not found. Run: funin-rag run-pipeline "
                f"--data-dir {settings.data_dir}"
            ),
        )
    return RAGService.from_index(settings.index_file)


app = create_app()
