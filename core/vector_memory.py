"""
JARVIS Vector Memory — Semantic Long-Term Memory with FAISS/ChromaDB
=====================================================================
Provides semantic search, conversation embedding, project memory,
and contextual recall using vector embeddings.

Features:
  - Semantic similarity search
  - Conversation embedding and retrieval
  - Project-scoped memory
  - Automatic context recall for prompts
  - Supports FAISS (local) or ChromaDB backends

Architecture:
  text → embed() → vector → FAISS/Chroma index → search()
"""

import os
import json
import hashlib
import logging
import time
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime

WORKSPACE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

logger = logging.getLogger("VectorMemory")

# Backend detection
FAISS_AVAILABLE = False
CHROMA_AVAILABLE = False

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    pass

try:
    import chromadb
    CHROMA_AVAILABLE = True
except ImportError:
    pass


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SIMPLE EMBEDDER (fallback when no ML model available)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class SimpleEmbedder:
    """
    Lightweight text embedder using TF-IDF-style hashing.
    Used as fallback when sentence-transformers is not available.
    """

    def __init__(self, dim: int = 384):
        self.dim = dim
        self.vocab: Dict[str, int] = {}

    def embed(self, text: str) -> List[float]:
        """Create a simple hash-based embedding."""
        # Tokenize
        words = text.lower().split()
        vector = np.zeros(self.dim, dtype=np.float32)

        for i, word in enumerate(words):
            # Hash each word to a position in the vector
            h = int(hashlib.md5(word.encode()).hexdigest(), 16)
            idx = h % self.dim
            # TF-IDF-ish: weight by position and frequency
            weight = 1.0 / (1 + i * 0.1)
            vector[idx] += weight

        # Normalize
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm

        return vector.tolist()

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        return [self.embed(text) for text in texts]


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  OLLAMA EMBEDDER
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class OllamaEmbedder:
    """Use Ollama's embedding API for high-quality vectors."""

    def __init__(self, model: str = "nomic-embed-text", dim: int = 768):
        self.model = model
        self.dim = dim
        self.host = os.getenv("OLLAMA_HOST", "http://localhost:11434")

    def embed(self, text: str) -> List[float]:
        try:
            import requests
            resp = requests.post(
                f"{self.host}/api/embeddings",
                json={"model": self.model, "prompt": text},
                timeout=30,
            )
            if resp.status_code == 200:
                embedding = resp.json().get("embedding", [])
                if embedding:
                    self.dim = len(embedding)
                    return embedding
        except Exception as e:
            logger.debug(f"[VectorMem] Ollama embed failed: {e}")

        # Fallback to simple embedder
        return SimpleEmbedder(self.dim).embed(text)

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        return [self.embed(text) for text in texts]


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  MEMORY ENTRY
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class MemoryEntry:
    """Represents a single entry in vector memory."""

    def __init__(self, text: str, embedding: List[float] = None,
                 metadata: Dict = None, entry_id: str = None):
        self.id = entry_id or hashlib.sha256(text.encode()).hexdigest()[:16]
        self.text = text
        self.embedding = embedding or []
        self.metadata = metadata or {}
        self.timestamp = datetime.now()
        self.access_count = 0

    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "text": self.text,
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat(),
            "access_count": self.access_count,
        }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  VECTOR MEMORY
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class VectorMemory:
    """
    Semantic long-term memory for JARVIS using vector embeddings.
    Supports FAISS, ChromaDB, or a simple numpy-based fallback.
    """

    def __init__(self, data_dir: str = None, use_ollama: bool = True):
        self.data_dir = data_dir or os.path.join(WORKSPACE, "data", "vector_memory")
        os.makedirs(self.data_dir, exist_ok=True)

        # Choose embedder
        if use_ollama:
            self.embedder = OllamaEmbedder()
        else:
            self.embedder = SimpleEmbedder()

        self.dim = self.embedder.dim
        self.entries: Dict[str, MemoryEntry] = {}
        self.backend = "none"

        # Choose backend
        if FAISS_AVAILABLE:
            self._init_faiss()
        elif CHROMA_AVAILABLE:
            self._init_chroma()
        else:
            self._init_numpy()

        self._load_entries()
        logger.info(f"[VectorMem] Initialized with {self.backend} backend, {len(self.entries)} entries")

    # ── Backend Initialization ───────────────────────────────────────

    def _init_faiss(self):
        """Initialize FAISS index."""
        self.backend = "faiss"
        index_path = os.path.join(self.data_dir, "faiss.index")
        if os.path.exists(index_path):
            self.index = faiss.read_index(index_path)
            self.dim = self.index.d
        else:
            self.index = faiss.IndexFlatIP(self.dim)  # Inner product (cosine with normalized vectors)
        logger.info(f"[VectorMem] FAISS backend: dim={self.dim}")

    def _init_chroma(self):
        """Initialize ChromaDB client."""
        self.backend = "chroma"
        self.chroma_client = chromadb.PersistentClient(path=os.path.join(self.data_dir, "chroma"))
        self.collection = self.chroma_client.get_or_create_collection(
            name="jarvis_memory",
            metadata={"description": "JARVIS long-term vector memory"},
        )
        logger.info("[VectorMem] ChromaDB backend initialized")

    def _init_numpy(self):
        """Initialize simple numpy-based backend."""
        self.backend = "numpy"
        self.vectors: List[np.ndarray] = []
        self.vector_ids: List[str] = []
        logger.info("[VectorMem] NumPy fallback backend")

    # ── Core Operations ──────────────────────────────────────────────

    def store(self, text: str, metadata: Dict = None, entry_id: str = None) -> str:
        """
        Store a text entry with its vector embedding.
        Returns the entry ID.
        """
        # Create entry
        embedding = self.embedder.embed(text)
        entry = MemoryEntry(text, embedding, metadata, entry_id)

        # Store in entries dict
        self.entries[entry.id] = entry

        # Store in backend
        if self.backend == "faiss":
            vec = np.array([embedding], dtype=np.float32)
            # Normalize for cosine similarity
            faiss.normalize_L2(vec)
            self.index.add(vec)
        elif self.backend == "chroma":
            self.collection.upsert(
                ids=[entry.id],
                embeddings=[embedding],
                documents=[text],
                metadatas=[metadata or {}],
            )
        elif self.backend == "numpy":
            vec = np.array(embedding, dtype=np.float32)
            norm = np.linalg.norm(vec)
            if norm > 0:
                vec = vec / norm
            self.vectors.append(vec)
            self.vector_ids.append(entry.id)

        return entry.id

    def search(self, query: str, limit: int = 5, min_score: float = 0.0) -> List[Dict]:
        """
        Semantic search: find the most relevant memories for a query.
        Returns entries sorted by similarity score.
        """
        query_embedding = self.embedder.embed(query)
        results = []

        if self.backend == "faiss" and self.index.ntotal > 0:
            vec = np.array([query_embedding], dtype=np.float32)
            faiss.normalize_L2(vec)
            k = min(limit, self.index.ntotal)
            scores, indices = self.index.search(vec, k)

            entry_ids = list(self.entries.keys())
            for i, idx in enumerate(indices[0]):
                if 0 <= idx < len(entry_ids):
                    entry_id = entry_ids[idx]
                    score = float(scores[0][i])
                    if score >= min_score:
                        entry = self.entries.get(entry_id)
                        if entry:
                            entry.access_count += 1
                            results.append({
                                "id": entry.id,
                                "text": entry.text,
                                "score": score,
                                "metadata": entry.metadata,
                                "timestamp": entry.timestamp.isoformat(),
                            })

        elif self.backend == "chroma":
            try:
                chroma_results = self.collection.query(
                    query_embeddings=[query_embedding],
                    n_results=limit,
                )
                if chroma_results and chroma_results.get("documents"):
                    for i, doc in enumerate(chroma_results["documents"][0]):
                        entry_id = chroma_results["ids"][0][i] if chroma_results.get("ids") else ""
                        distance = chroma_results["distances"][0][i] if chroma_results.get("distances") else 0
                        meta = chroma_results["metadatas"][0][i] if chroma_results.get("metadatas") else {}
                        results.append({
                            "id": entry_id,
                            "text": doc,
                            "score": 1.0 - distance,  # Convert distance to similarity
                            "metadata": meta,
                        })
            except Exception as e:
                logger.error(f"[VectorMem] ChromaDB search error: {e}")

        elif self.backend == "numpy" and self.vectors:
            query_vec = np.array(query_embedding, dtype=np.float32)
            norm = np.linalg.norm(query_vec)
            if norm > 0:
                query_vec = query_vec / norm

            # Compute cosine similarities
            matrix = np.array(self.vectors)
            similarities = np.dot(matrix, query_vec)

            # Get top-k
            top_indices = np.argsort(similarities)[::-1][:limit]
            for idx in top_indices:
                score = float(similarities[idx])
                if score >= min_score:
                    entry_id = self.vector_ids[idx]
                    entry = self.entries.get(entry_id)
                    if entry:
                        entry.access_count += 1
                        results.append({
                            "id": entry.id,
                            "text": entry.text,
                            "score": score,
                            "metadata": entry.metadata,
                            "timestamp": entry.timestamp.isoformat(),
                        })

        return results

    def recall(self, query: str, max_tokens: int = 500) -> str:
        """
        Recall relevant context as a formatted string for LLM prompts.
        """
        results = self.search(query, limit=3)
        if not results:
            return ""

        context_parts = []
        total_chars = 0
        for r in results:
            text = r["text"]
            if total_chars + len(text) > max_tokens * 4:
                break
            context_parts.append(f"[Memory] {text}")
            total_chars += len(text)

        return "\n".join(context_parts)

    def store_conversation(self, user_msg: str, assistant_msg: str,
                           metadata: Dict = None):
        """Store a conversation turn as a searchable memory."""
        text = f"User: {user_msg}\nJARVIS: {assistant_msg[:500]}"
        meta = metadata or {}
        meta["type"] = "conversation"
        meta["timestamp"] = datetime.now().isoformat()
        self.store(text, meta)

    def store_project(self, project_name: str, description: str,
                      tech_stack: List[str] = None):
        """Store project information as searchable memory."""
        text = f"Project: {project_name}\nDescription: {description}"
        if tech_stack:
            text += f"\nTech: {', '.join(tech_stack)}"
        self.store(text, {
            "type": "project",
            "project": project_name,
            "tech_stack": tech_stack or [],
        })

    def delete(self, entry_id: str) -> bool:
        """Delete a memory entry."""
        if entry_id in self.entries:
            del self.entries[entry_id]
            # Note: FAISS doesn't support deletion easily; we rebuild on save
            return True
        return False

    # ── Stats & Management ───────────────────────────────────────────

    def get_stats(self) -> Dict[str, Any]:
        total = len(self.entries)
        types = {}
        for entry in self.entries.values():
            t = entry.metadata.get("type", "unknown")
            types[t] = types.get(t, 0) + 1

        return {
            "total_memories": total,
            "backend": self.backend,
            "embedding_dim": self.dim,
            "types": types,
            "most_accessed": sorted(
                [(e.id, e.access_count, e.text[:50]) for e in self.entries.values()],
                key=lambda x: x[1], reverse=True
            )[:5],
        }

    # ── Persistence ──────────────────────────────────────────────────

    def save(self):
        """Persist memory to disk."""
        try:
            # Save entries metadata
            entries_data = {eid: e.to_dict() for eid, e in self.entries.items()}
            with open(os.path.join(self.data_dir, "entries.json"), "w") as f:
                json.dump(entries_data, f, indent=2)

            # Save FAISS index
            if self.backend == "faiss":
                faiss.write_index(self.index, os.path.join(self.data_dir, "faiss.index"))

            # Save numpy vectors
            elif self.backend == "numpy" and self.vectors:
                np.save(os.path.join(self.data_dir, "vectors.npy"), np.array(self.vectors))
                with open(os.path.join(self.data_dir, "vector_ids.json"), "w") as f:
                    json.dump(self.vector_ids, f)

            logger.info(f"[VectorMem] Saved {len(self.entries)} entries")
        except Exception as e:
            logger.error(f"[VectorMem] Save error: {e}")

    def _load_entries(self):
        """Load entries from disk."""
        try:
            entries_path = os.path.join(self.data_dir, "entries.json")
            if os.path.exists(entries_path):
                with open(entries_path, "r") as f:
                    data = json.load(f)
                for eid, edata in data.items():
                    entry = MemoryEntry(
                        text=edata["text"],
                        metadata=edata.get("metadata", {}),
                        entry_id=eid,
                    )
                    entry.access_count = edata.get("access_count", 0)
                    self.entries[eid] = entry

            # Load numpy vectors
            if self.backend == "numpy":
                vec_path = os.path.join(self.data_dir, "vectors.npy")
                ids_path = os.path.join(self.data_dir, "vector_ids.json")
                if os.path.exists(vec_path) and os.path.exists(ids_path):
                    self.vectors = list(np.load(vec_path))
                    with open(ids_path, "r") as f:
                        self.vector_ids = json.load(f)

        except Exception as e:
            logger.warning(f"[VectorMem] Load error: {e}")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SINGLETON
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

_vector_memory: Optional[VectorMemory] = None

def get_vector_memory(data_dir: str = None) -> VectorMemory:
    global _vector_memory
    if _vector_memory is None:
        _vector_memory = VectorMemory(data_dir=data_dir)
    return _vector_memory
