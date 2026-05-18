from funin_rag.schemas import KnowledgeDocument
from funin_rag.vector_store.local import LocalVectorStore


def test_local_vector_store_returns_relevant_document():
    documents = [
        KnowledgeDocument(
            doc_id="a",
            accession="A",
            title="acid pH inulinase",
            text="Protein with pH dependence: optimum pH is 5.0",
        ),
        KnowledgeDocument(
            doc_id="b",
            accession="B",
            title="temperature enzyme",
            text="Protein with temperature dependence: optimum is 70 C",
        ),
    ]
    store = LocalVectorStore.build(documents, embedding_dim=128)

    result = store.search("acid pH optimum", top_k=1)

    assert result[0].document.accession == "A"
