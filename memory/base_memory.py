# Base memory class for all memory types in the system
# Defines standard interface for storing and retrieving context
# Every memory type must implement save() and load() methods

from abc import ABC, abstractmethod
from utils.logger import get_logger

logger = get_logger(__name__)

class BaseMemory(ABC):

    name: str

    @abstractmethod
    def save(self, key: str, value: any) -> None:
        # Save data to memory
        pass

    @abstractmethod
    def load(self, key: str) -> any:
        # Load data from memory
        pass

    @abstractmethod
    def clear(self) -> None:
        # Clear all memory — called after pipeline completes
        pass