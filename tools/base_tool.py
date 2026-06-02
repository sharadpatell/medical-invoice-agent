# Base class for all tools in the system
# Every tool inherits from this to maintain consistent interface
# Enforces name, description and run() method across all tools

from abc import ABC, abstractmethod
from utils.logger import get_logger

logger = get_logger(__name__)

class BaseTool(ABC):
    
    # Every tool must have a name and description
    # Description is used by LLM to decide which tool to call
    name: str
    description: str

    @abstractmethod
    def run(self, *args, **kwargs):
        # Core execution method — must be implemented by every tool
        pass

    def safe_run(self, *args, **kwargs):
        # Wraps run() with error handling and logging
        # Agents call safe_run() instead of run() directly
        try:
            logger.info(f"Tool [{self.name}] triggered")
            result = self.run(*args, **kwargs)
            logger.info(f"Tool [{self.name}] completed successfully")
            return result
        except Exception as e:
            logger.error(f"Tool [{self.name}] failed: {e}")
            raise