# Script to build ChromaDB vector store from medicine Excel database
# Run this ONCE before starting the application
# Converts all medicine records into embeddings stored locally
# After this script, vector store is ready for Validation Agent

import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.vector_store_service import build_medicine_vectorstore
from utils.logger import get_logger

logger = get_logger(__name__)

if __name__ == "__main__":
    logger.info("Building medicine vector store...")
    try:
        vectorstore = build_medicine_vectorstore()
        logger.info("Vector store built successfully")
        logger.info("You can now run the Streamlit app")
    except Exception as e:
        logger.error(f"Vector store build failed: {e}")
        raise