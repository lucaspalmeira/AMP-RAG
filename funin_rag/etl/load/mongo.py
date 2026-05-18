from __future__ import annotations

from collections.abc import Iterable

from funin_rag.schemas import ProteinRecord


def load_records_to_mongo(
    records: Iterable[ProteinRecord],
    uri: str,
    database: str,
    collection: str = "protein_records",
) -> int:
    try:
        from pymongo import MongoClient, UpdateOne
    except ImportError as exc:
        raise RuntimeError(
            "Mongo support requires the optional dependency: pip install .[mongo]"
        ) from exc

    operations = []
    for record in records:
        document = record.to_dict()
        operations.append(
            UpdateOne(
                {"accession": record.accession},
                {"$set": document},
                upsert=True,
            )
        )

    if not operations:
        return 0

    client = MongoClient(uri)
    try:
        result = client[database][collection].bulk_write(operations, ordered=False)
    finally:
        client.close()
    return result.upserted_count + result.modified_count
