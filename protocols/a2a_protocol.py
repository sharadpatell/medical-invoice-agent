# Agent to Agent (A2A) communication protocol
# Handles how agents pass state and results to each other
# Supervisor uses this to delegate tasks and collect results
# Maintains message history for observability and debugging

from protocols.base_protocol import BaseProtocol
from utils.logger import get_logger
from datetime import datetime

logger = get_logger(__name__)

class A2AProtocol(BaseProtocol):
    name = "a2a_protocol"

    def __init__(self):
        # In-memory message queue for agent communication
        self.message_queue = []

    def send(self, data: dict) -> dict:
        # Agent sends result or instruction to another agent
        # Wraps data with metadata for traceability
        message = {
            "timestamp": datetime.now().isoformat(),
            "from_agent": data.get("from_agent", "unknown"),
            "to_agent": data.get("to_agent", "unknown"),
            "payload": data.get("payload", {}),
            "status": data.get("status", "pending")
        }
        self.message_queue.append(message)
        self.log_communication("SEND", message)
        return {"status": "queued", "message_id": len(self.message_queue) - 1}

    def receive(self) -> dict:
        # Retrieve latest message from queue
        if self.message_queue:
            message = self.message_queue[-1]
            self.log_communication("RECEIVE", message)
            return message
        return {"status": "empty", "payload": {}}

    def get_all_messages(self) -> list:
        # Returns full communication history — useful for observability
        return self.message_queue