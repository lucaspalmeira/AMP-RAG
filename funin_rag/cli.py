from __future__ import annotations

import argparse
import json
from dataclasses import asdict, replace
from pathlib import Path

from funin_rag.config import settings_from_env
from funin_rag.etl.load.jsonl import read_jsonl, write_jsonl
from funin_rag.etl.load.mongo import load_records_to_mongo
from funin_rag.etl.pipeline import GH32Pipeline, records_from_file
from funin_rag.rag.service import RAGService
from funin_rag.schemas import KnowledgeDocument
from funin_rag.vector_store.local import LocalVectorStore


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    settings = settings_from_env(args.config)
    if args.data_dir:
        settings = replace(settings, data_dir=Path(args.data_dir))
    if getattr(args, "taxonomy_ids", None) is not None:
        settings = replace(settings, taxonomy_ids=tuple(args.taxonomy_ids))
    if getattr(args, "interpro_entry", None):
        settings = replace(settings, interpro_entry=args.interpro_entry)

    args.func(args, settings)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="funin-rag")
    parser.add_argument("--config", help="Optional JSON config file")
    parser.add_argument("--data-dir", help="Data directory", default=None)
    subparsers = parser.add_subparsers(required=True)

    run = subparsers.add_parser("run-pipeline", help="Extract, transform and index")
    run.add_argument("--interpro-entry", default=None)
    run.add_argument("--taxonomy-id", dest="taxonomy_ids", action="append")
    run.add_argument("--limit", type=int, default=None)
    run.set_defaults(func=run_pipeline)

    index = subparsers.add_parser("build-index", help="Build index from knowledge JSONL")
    index.set_defaults(func=build_index)

    search = subparsers.add_parser("search", help="Search the local vector index")
    search.add_argument("query")
    search.add_argument("--top-k", type=int, default=5)
    search.set_defaults(func=search_index)

    ask = subparsers.add_parser("ask", help="Ask a question over the local index")
    ask.add_argument("question")
    ask.add_argument("--top-k", type=int, default=5)
    ask.set_defaults(func=ask_question)

    mongo = subparsers.add_parser("load-mongo", help="Load processed records to MongoDB")
    mongo.add_argument("--collection", default="protein_records")
    mongo.set_defaults(func=load_mongo)

    serve = subparsers.add_parser("serve", help="Run the API server")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8000)
    serve.set_defaults(func=serve_api)
    return parser


def run_pipeline(args: argparse.Namespace, settings) -> None:
    result = GH32Pipeline(settings).run(limit=args.limit)
    print(json.dumps(asdict(result), indent=2))


def build_index(args: argparse.Namespace, settings) -> None:
    settings.ensure_dirs()
    documents = [
        KnowledgeDocument.from_dict(row) for row in read_jsonl(settings.knowledge_file)
    ]
    store = LocalVectorStore.build(
        documents,
        embedding_dim=settings.embedding_dim,
        kmer_size=settings.kmer_size,
    )
    store.save(settings.index_file)
    print(json.dumps({"documents": len(documents), "index": str(settings.index_file)}))


def search_index(args: argparse.Namespace, settings) -> None:
    service = RAGService.from_index(settings.index_file)
    print(json.dumps(service.search(args.query, top_k=args.top_k), ensure_ascii=False, indent=2))


def ask_question(args: argparse.Namespace, settings) -> None:
    service = RAGService.from_index(settings.index_file)
    print(json.dumps(service.ask(args.question, top_k=args.top_k), ensure_ascii=False, indent=2))


def load_mongo(args: argparse.Namespace, settings) -> None:
    records = records_from_file(settings.records_file)
    count = load_records_to_mongo(
        records,
        uri=settings.mongodb_uri,
        database=settings.mongodb_db,
        collection=args.collection,
    )
    print(json.dumps({"loaded": count, "database": settings.mongodb_db}))


def serve_api(args: argparse.Namespace, settings) -> None:
    import uvicorn

    from funin_rag.api.app import create_app

    uvicorn.run(create_app(settings), host=args.host, port=args.port)


def rewrite_knowledge_file(path: Path, documents: list[KnowledgeDocument]) -> None:
    write_jsonl(path, (document.to_dict() for document in documents))
