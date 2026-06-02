# Vector Memory — stores and retrieves context using embeddings
# Used by Validation Agent to semantically search medicine history
# Stores past pipeline results for reference in future runs
# Built on top of ChromaDB vector store

from memory.base_memory import BaseMemory
from services.vector_store_service import get_medicine_vectorstore
from utils.logger import get_logger

logger = get_logger(__name__)

class VectorMemory(BaseMemory):
    name = "vector_memory"

    def __init__(self):
        # Load existing vector store as memory backend
        self.vectorstore = get_medicine_vectorstore()

    def save(self, key: str, value: any) -> None:
        # Save text content to vector memory with key as metadata
        try:
            self.vectorstore.add_texts(
                texts=[str(value)],
                metadatas=[{"key": key}]
            )
            logger.info(f"Vector Memory: saved key [{key}]")
        except Exception as e:
            logger.error(f"Vector Memory save failed: {e}")

    def load(self, key: str) -> any:
        # Semantic search — retrieve most relevant memory for key
        try:
            results = self.vectorstore.similarity_search(key, k=1)
            if results:
                logger.info(f"Vector Memory: loaded key [{key}]")
                return results[0].page_content
            return None
        except Exception as e:
            logger.error(f"Vector Memory load failed: {e}")
            return None

    def clear(self) -> None:
        # Vector memory is persistent — clear only session data
        logger.info("Vector Memory: clear called — persistent store retained")