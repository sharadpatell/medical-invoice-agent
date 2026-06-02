# Central service to initialize LLM and Embedding models
# All agents use get_llm() to get the same configured model instance
# Using Ollama for fully local, free, offline LLM inference

from langchain_ollama import ChatOllama
from dotenv import load_dotenv
import yaml
import os

load_dotenv()

def load_config():
    # Load model configuration from yaml file
    with open("configs/model_config.yaml", "r") as f:
        return yaml.safe_load(f)

def get_llm():
    # Returns configured ChatOllama instance using qwen3:8b
    # Low temperature (0.1) for consistent, deterministic agent responses
    config = load_config()
    return ChatOllama(
        model=config["llm"]["model"],
        base_url=config["llm"]["base_url"],
        temperature=config["llm"]["temperature"],
    )

def get_embedding_model():
    # Returns mxbai-embed-large embedding model via Ollama
    # Used by ChromaDB vector store for semantic similarity search
    from langchain_ollama import OllamaEmbeddings
    config = load_config()
    return OllamaEmbeddings(
        model=config["embedding"]["model"],
        base_url=config["embedding"]["base_url"],
    )