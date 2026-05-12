"""
JARVIS Autonomous Knowledge Engine
===================================
A robust Knowledge Retrieval backend using:
- Ollama (LLM/Embeddings)
- LlamaIndex
- ChromaDB as the Vector Database
Replaces the reliance on browser search for factual reasoning.
"""

import os
from typing import Dict, Any, List, Optional
from utils.logger import get_logger

logger = get_logger(__name__)

class KnowledgeEngine:
    """Agentic Knowledge Subsystem"""

    def __init__(self, data_dir: str = None):
        self.data_dir = data_dir or os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "data", "knowledge"
        )
        os.makedirs(self.data_dir, exist_ok=True)
        self.db_path = os.path.join(self.data_dir, "chromadb")
        self.available = False
        self.index = None
        self.init_rag()

    def init_rag(self):
        """Initialize ChromaDB + LlamaIndex with Ollama"""
        try:
            import chromadb
            from llama_index.core import VectorStoreIndex, Document, Settings, StorageContext
            from llama_index.vector_stores.chroma import ChromaVectorStore
            from llama_index.embeddings.ollama import OllamaEmbedding
            from llama_index.llms.ollama import Ollama

            # Configure Ollama Stack
            Settings.llm = Ollama(model="llama3:latest", request_timeout=60.0)
            Settings.embed_model = OllamaEmbedding(model="llama3:latest") # Fallback to LLM for embedding if nomic is missing

            # Setup ChromaDB
            chroma_client = chromadb.PersistentClient(path=self.db_path)
            chroma_collection = chroma_client.get_or_create_collection("jarvis_knowledge")
            vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
            storage_context = StorageContext.from_defaults(vector_store=vector_store)

            self.index = VectorStoreIndex.from_vector_store(
                vector_store, storage_context=storage_context
            )
            self.available = True
            logger.info("✅ Knowledge Engine initialized (LlamaIndex + ChromaDB + Ollama).")
        except ImportError as e:
            logger.warning(f"Knowledge Engine missing dependencies: {e}. Run pip install chromadb llama-index llama-index-llms-ollama llama-index-embeddings-ollama")
            self.available = False
        except Exception as e:
            # This commonly fails due to llama_index version mismatches (ModelMetaclass error)
            # It's a non-critical subsystem, so log at warning level
            logger.warning(f"Knowledge Engine init skipped (non-critical): {e}")
            self.available = False

    def learn_from_text(self, text: str, metadata: dict = None) -> bool:
        """Injects new facts into the long-term Vector DB"""
        if not self.available or not self.index:
            return False
            
        from llama_index.core import Document
        try:
            doc = Document(text=text, metadata=metadata or {})
            self.index.insert(doc)
            logger.info(f"🧠 Knowledge Engine learned new fact: {text[:50]}...")
            return True
        except Exception as e:
            logger.error(f"Failed to learn text: {e}")
            return False

    def query(self, question: str) -> Optional[str]:
        """Query the Vector DB for an answer"""
        if not self.available or not self.index:
            return None
        try:
            query_engine = self.index.as_query_engine(similarity_top_k=3)
            response = query_engine.query(question)
            return str(response)
        except Exception as e:
            logger.error(f"Knowledge Engine query failed: {e}")
            return None

    def execute(self, action_type: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Standard execute() interface for brain skill routing."""
        params = params or {}
        try:
            if action_type in ('rag_query', 'knowledge_query', 'query'):
                question = params.get('query', params.get('question', params.get('text', '')))
                answer = self.query(question)
                return {"success": True, "message": answer or "No answer found.", "answer": answer}

            elif action_type in ('rag_learn', 'knowledge_learn', 'learn_from_text'):
                text = params.get('text', params.get('content', ''))
                metadata = params.get('metadata', {})
                ok = self.learn_from_text(text, metadata)
                return {"success": ok, "message": "Knowledge learned." if ok else "Failed to learn (RAG engine may not be available)."}

            elif action_type in ('rag_context', 'get_context'):
                question = params.get('query', params.get('question', ''))
                ctx = self.get_context(question)
                return {"success": True, "message": ctx or "No context found.", "context": ctx}

            else:
                return {"success": False, "message": f"Unknown RAG action: {action_type}"}
        except Exception as e:
            logger.error(f"KnowledgeEngine execute error: {e}")
            return {"success": False, "message": str(e)}

    def get_context(self, question: str, max_results: int = 3) -> str:
        """Retrieve raw context to inject into general prompts"""
        if not self.available or not self.index:
            return ""
        try:
            retriever = self.index.as_retriever(similarity_top_k=max_results)
            nodes = retriever.retrieve(question)
            context = "\n\n".join([n.node.text for n in nodes])
            return context
        except Exception as e:
            logger.error(f"Knowledge Engine retrieval failed: {e}")
            return ""
