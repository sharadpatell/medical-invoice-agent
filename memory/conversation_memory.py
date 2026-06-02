# Conversation Memory — stores pipeline session history in memory
# Tracks all agent interactions within a single pipeline run
# Used by Supervisor to maintain context across agent calls
# In-memory only — resets between pipeline runs

from memory.base_memory import BaseMemory
from utils.logger import get_logger
from datetime import datetime

logger = get_logger(__name__)

class ConversationMemory(BaseMemory):
    name = "conversation_memory"

    def __init__(self):
        # Simple dict-based in-memory store
        # Keyed by agent name, value is agent result/context
        self._memory = {}
        self._history = []

    def save(self, key: str, value: any) -> None:
        # Save agent result to conversation memory
        # Also append to history for full session tracking
        self._memory[key] = value
        self._history.append({
            "timestamp": datetime.now().isoformat(),
            "key": key,
            "value": value
        })
        logger.info(f"Conversation Memory: saved [{key}]")

    def load(self, key: str) -> any:
        # Retrieve specific agent result from memory
        value = self._memory.get(key, None)
        logger.info(f"Conversation Memory: loaded [{key}]")
        return value

    def get_full_history(self) -> list:
        # Returns complete session history
        # Useful for observability and Streamlit display
        return self._history

    def clear(self) -> None:
        # Reset memory after pipeline run completes
        self._memory = {}
        self._history = []
        logger.info("Conversation Memory: cleared for new session")