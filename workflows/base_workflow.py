# Base workflow class for all workflows in the system
# Defines standard interface for sequential and parallel workflows
# Every workflow must implement execute() method

from abc import ABC, abstractmethod
from utils.logger import get_logger

logger = get_logger(__name__)

class BaseWorkflow(ABC):
    
    name: str
    description: str

    @abstractmethod
    def execute(self, state: dict) -> dict:
        # Core workflow execution method
        pass

    def log_workflow(self, message: str):
        # Standardized workflow logging
        logger.info(f"Workflow [{self.name}]: {message}")