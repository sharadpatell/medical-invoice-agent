# Service to build and retrieve ChromaDB vector store
# Used by Validation Agent to semantically search medicine database
# Converts Excel medicine DB into searchable vector embeddings

import chromadb
import pandas as pd
from langchain_community.vectorstores import Chroma
from services.llm_service import get_embedding_model
from utils.logger import get_logger
import yaml

logger = get_logger(__name__)

def load_config():
    # Load model and vector store config from yaml
    with open("configs/model_config.yaml", "r") as f:
        return yaml.safe_load(f)

def build_medicine_vectorstore():
    # Reads medicine Excel DB and converts each row into a text document
    # Stores embeddings in ChromaDB for semantic search during validation
    config = load_config()
    embedding_model = get_embedding_model()

    df = pd.read_excel("data/documents/medicine_db.xlsx")
    documents = []
    metadatas = []

    for _, row in df.iterrows():
        # Convert each medicine row into a searchable text format
        text = (
            f"Medicine: {row['medicine_name']}, "
            f"Category: {row['category']}, "
            f"Quantity: {row['quantity']}, "
            f"Price: {row['price']}, "
            f"Supplier: {row['supplier']}"
        )
        documents.append(text)
        metadatas.append({
            "medicine_name": row["medicine_name"],
            "quantity": int(row["quantity"]),
            "price": float(row["price"]),
            "supplier": row["supplier"],
            "supplier_contact": row["supplier_contact"]
        })

    # Build and persist vector store locally
    vectorstore = Chroma.from_texts(
        texts=documents,
        embedding=embedding_model,
        metadatas=metadatas,
        persist_directory=config["vector_store"]["path"],
        collection_name=config["vector_store"]["collection_name"]
    )

    logger.info(f"Vector store built with {len(documents)} medicines")
    return vectorstore

def get_medicine_vectorstore():
    # Loads existing vector store from disk — used during agent runtime
    # No need to rebuild every time, just load and query
    config = load_config()
    embedding_model = get_embedding_model()

    return Chroma(
        persist_directory=config["vector_store"]["path"],
        embedding_function=embedding_model,
        collection_name=config["vector_store"]["collection_name"]
    )