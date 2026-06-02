# Base class for all agents in the system
# Every agent inherits from this class
# Enforces consistent interface: name, description, execute()
# Handles logging and error reporting uniformly across all agents

# from abc import ABC, abstractmethod
# from utils.logger import get_logger

# logger = get_logger(__name__)

# class BaseAgent(ABC):

#     # Every agent must define name and description
#     # Description helps Supervisor Agent decide which agent to call
#     name: str
#     description: str

#     @abstractmethod
#     def execute(self, state: dict) -> dict:
#         # Core method every agent must implement
#         # Takes current pipeline state, returns updated state
#         pass

#     def safe_execute(self, state: dict) -> dict:
#         # Wraps execute() with logging and error handling
#         # All agents called via safe_execute() for consistency
#         try:
#             logger.info(f"Agent [{self.name}] started")
#             result = self.execute(state)
#             logger.info(f"Agent [{self.name}] completed")
#             return result
#         except Exception as e:
#             logger.error(f"Agent [{self.name}] failed: {e}")
#             state["error"] = str(e)
#             state["failed_agent"] = self.name
#             return state




# Base class for all agents
# Added LangSmith @traceable for full observability per agent
# Now each agent shows as separate span in LangSmith trace

from abc import ABC, abstractmethod
from utils.logger import get_logger
from langsmith import traceable

logger = get_logger(__name__)

class BaseAgent(ABC):

    name: str
    description: str

    @abstractmethod
    def execute(self, state: dict) -> dict:
        pass

    def safe_execute(self, state: dict) -> dict:
        # Wrap with traceable dynamically per agent
        @traceable(name=f"agent:{self.name}")
        def _traced_execute(state):
            return self.execute(state)

        try:
            logger.info(f"Agent [{self.name}] started")
            result = _traced_execute(state)
            logger.info(f"Agent [{self.name}] completed")
            return result
        except Exception as e:
            logger.error(f"Agent [{self.name}] failed: {e}")
            state["error"] = str(e)
            state["failed_agent"] = self.name
            return state