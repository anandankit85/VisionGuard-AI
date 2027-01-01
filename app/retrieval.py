"""Optional semantic event search using ChromaDB + sentence-transformers."""
from .config import CHROMA_DIR

class EventRetriever:
    def __init__(self):
        import chromadb
        from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
        embedding = SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
        client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        self.collection = client.get_or_create_collection("security_events", embedding_function=embedding)

    def add(self, event_id, description, metadata):
        self.collection.upsert(ids=[str(event_id)], documents=[description], metadatas=[metadata])

    def query(self, question, n_results=8):
        if self.collection.count() == 0:
            return []
        result = self.collection.query(query_texts=[question], n_results=min(n_results, self.collection.count()))
        hits = []
        for i, doc in enumerate(result.get("documents", [[]])[0]):
            hits.append({"description": doc, "metadata": result.get("metadatas", [[]])[0][i],
                         "distance": result.get("distances", [[]])[0][i]})
        return hits
