# Base protocol class for all communication protocols
# Defines standard interface for MCP and Agent-to-Agent communication
# Every protocol must implement send() and receive() methods

from abc import ABC, abstractmethod
from utils.logger import get_logger

logger = get_logger(__name__)

class BaseProtocol(ABC):
    
    # Protocol name for identification in logs
    name: str

    @abstractmethod
    def send(self, data: dict) -> dict:
        # Send data through the protocol channel
        pass

    @abstractmethod
    def receive(self) -> dict:
        # Receive data from the protocol channel
        pass

    def log_communication(self, direction: str, data: dict):
        # Log all protocol communications for observability
        logger.info(f"Protocol [{self.name}] | {direction} | Data keys: {list(data.keys())}")