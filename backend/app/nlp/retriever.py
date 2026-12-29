"""
RAG Retriever — stores Indian legal documents in ChromaDB
and retrieves relevant precedents for draft generation.
"""

import logging
import os
import threading
from typing import Callable, Dict, List, Optional

from app.core.config import settings
from app.nlp.advice_knowledge import TOPICS, reference_text

# ChromaDB, onnxruntime, PyTorch and sentence-transformers are NOT imported here: together
# they cost several hundred MB of RAM, which a deployment that never uses RAG should not
# pay. They are imported inside LegalRAGRetriever.load(), on first use.

logger = logging.getLogger(__name__)

CHROMA_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "chroma_db")

# Earlier versions seeded the store with ten made-up judgments ("XYZ Corporation v. ABC Ltd").
# They must not reach a prompt, so they are removed from existing stores on load.
_OLD_SAMPLE_IDS = [f"doc_{number:03d}" for number in range(1, 11)]

# The store is seeded with the checked law notes that legal advice also uses. Real judgments can be
# added by an admin (POST /rag/add-document).
SEED_DOCUMENTS = [
    {"id": f"note_{topic.id}", "text": reference_text(topic), "case_type": topic.case_type, "topic": topic.id}
    for topic in TOPICS
]


class LegalRAGRetriever:
    """
    RAG Retriever: ChromaDB (vector store) + a local embedding model (all-MiniLM-L6-v2).
    Stores legal precedents and retrieves relevant ones for draft generation.

    Memory: nothing heavy is imported or loaded until ``ensure_loaded()`` is first called
    (the first draft that needs precedents), and not at all when ENABLE_RAG=false or when the
    optional packages (``pip install -r requirements-ml.txt``) are missing.
    """

    def __init__(self):
        self.client = None
        self.collection = None
        self.embedding_model = None  # only set by the sentence-transformers backend
        self.backend: Optional[str] = None  # "onnx" | "sentence-transformers"
        self._embed: Optional[Callable[[List[str]], List[List[float]]]] = None
        self._loaded = False
        # True once loading failed or the packages are missing: do not retry on every draft.
        self.unavailable = False
        self._load_lock = threading.Lock()
        self._write_lock = threading.Lock()

    def ensure_loaded(self) -> bool:
        """Load on first use (thread-safe, blocking). True when RAG is usable."""
        if self._loaded:
            return True
        if self.unavailable or not settings.ENABLE_RAG:
            return False
        with self._load_lock:
            if not self._loaded and not self.unavailable:
                self.load()
        return self._loaded

    def _build_embedder(self):
        """Return (embed_fn, backend_name). Raises ImportError when no backend is installed."""
        preferred = settings.RAG_EMBEDDING_BACKEND
        problems: List[str] = []

        if preferred in ("auto", "onnx"):
            try:
                # ChromaDB's bundled all-MiniLM-L6-v2 on onnxruntime: same model and vector
                # space as sentence-transformers, but no PyTorch (~0.5 GB of RAM saved).
                from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

                onnx_embedder = DefaultEmbeddingFunction()

                def embed_onnx(texts: List[str]) -> List[List[float]]:
                    return [
                        [float(x) for x in vector] for vector in onnx_embedder(texts)
                    ]

                embed_onnx(
                    ["warm-up"]
                )  # downloads/loads the model now, so failures surface here
                return embed_onnx, "onnx"
            except Exception as exc:
                problems.append(f"onnx: {exc}")

        if preferred in ("auto", "sentence-transformers"):
            try:
                from sentence_transformers import SentenceTransformer

                self.embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
                model = self.embedding_model

                def embed_st(texts: List[str]) -> List[List[float]]:
                    return model.encode(texts).tolist()

                return embed_st, "sentence-transformers"
            except Exception as exc:
                problems.append(f"sentence-transformers: {exc}")

        raise ImportError(
            "no embedding backend available (" + "; ".join(problems) + ")"
        )

    def load(self):
        """Initialize ChromaDB and the embedding model (prefer ensure_loaded())."""
        try:
            logger.info("Loading RAG retriever...")
            import chromadb
            from chromadb.config import Settings as ChromaSettings

            self._embed, self.backend = self._build_embedder()
            logger.info(f"RAG embeddings: all-MiniLM-L6-v2 via {self.backend}")

            # Persistent storage; anonymous telemetry off (no outbound calls, no extra threads).
            os.makedirs(CHROMA_PATH, exist_ok=True)
            self.client = chromadb.PersistentClient(
                path=CHROMA_PATH, settings=ChromaSettings(anonymized_telemetry=False)
            )

            # Get or create the legal documents collection
            self.collection = self.client.get_or_create_collection(
                name="legal_precedents", metadata={"hnsw:space": "cosine"}
            )

            self.collection.delete(ids=_OLD_SAMPLE_IDS)
            self._seed_documents()
            logger.info(f"Vector DB loaded with {self.collection.count()} documents.")

            self._loaded = True
            logger.info("RAG retriever ready.")

        except ImportError as e:
            logger.info(f"RAG disabled, optional packages missing: {e}")
            self._mark_unavailable()
        except Exception as e:
            logger.warning(
                f"RAG retriever failed to load: {e}. Continuing without RAG."
            )
            self._mark_unavailable()

    def _mark_unavailable(self):
        self._loaded = False
        self.unavailable = True
        self.client = self.collection = self._embed = self.embedding_model = None

    def status(self) -> Dict:
        """Cheap status for the API (never triggers a load)."""
        if self._loaded:
            return {
                "status": "active",
                "documents_in_db": self.collection.count(),
                "embedding_backend": self.backend,
            }
        if self.unavailable or not settings.ENABLE_RAG:
            reason = (
                "disabled by ENABLE_RAG"
                if not settings.ENABLE_RAG
                else "packages missing or failed to load"
            )
            return {"status": "unavailable", "documents_in_db": 0, "detail": reason}
        return {
            "status": "inactive",
            "documents_in_db": 0,
            "detail": "loads on first use",
        }

    def _seed_documents(self):
        """Write the law notes, replacing older versions of the same notes."""
        texts = [doc["text"] for doc in SEED_DOCUMENTS]
        self.collection.upsert(
            ids=[doc["id"] for doc in SEED_DOCUMENTS],
            documents=texts,
            embeddings=self._embed(texts),
            metadatas=[{"case_type": doc["case_type"], "topic": doc["topic"]} for doc in SEED_DOCUMENTS],
        )

    def add_document(
        self, doc_id: str, text: str, case_type: str, topic: str = ""
    ) -> bool:
        """Add a new legal document to the vector DB. False when RAG is unavailable."""
        if not self.ensure_loaded():
            return False
        embedding = self._embed([text])[0]
        with self._write_lock:
            self.collection.add(
                ids=[doc_id],
                documents=[text],
                embeddings=[embedding],
                metadatas=[{"case_type": case_type, "topic": topic}],
            )
        return True

    def retrieve(self, query: str, case_type: str = None, top_k: int = 3) -> List[Dict]:
        """
        Retrieve the most relevant legal precedents for a given query.
        Returns list of dicts with 'text', 'case_type', 'similarity'.
        """
        if not self.ensure_loaded() or self.collection.count() == 0:
            return []

        try:
            query_embedding = self._embed([query])[0]

            where_filter = {"case_type": case_type} if case_type else None

            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=min(top_k, self.collection.count()),
                where=where_filter,
                include=["documents", "metadatas", "distances"],
            )

            retrieved = []
            for i, doc in enumerate(results["documents"][0]):
                distance = results["distances"][0][i]
                similarity = round(1 - distance, 3)
                if similarity > 0.35:  # below this, MiniLM matches are about something else
                    retrieved.append(
                        {
                            "text": doc,
                            "case_type": results["metadatas"][0][i].get(
                                "case_type", ""
                            ),
                            "topic": results["metadatas"][0][i].get("topic", ""),
                            "similarity": similarity,
                        }
                    )

            logger.info(
                f"RAG retrieved {len(retrieved)} relevant precedents for query."
            )
            return retrieved

        except Exception as e:
            logger.warning(f"RAG retrieval failed: {e}")
            return []

    def format_context(self, precedents: List[Dict]) -> str:
        """Format retrieved notes and judgments into a context string for the generator."""
        if not precedents:
            return ""

        context = ""
        for i, p in enumerate(precedents, 1):
            context += f"[Note {i}]\n"
            context += p["text"].strip()
            context += "\n\n"
        return context
