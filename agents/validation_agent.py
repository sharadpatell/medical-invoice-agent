# Validation Agent — Second agent in the pipeline
# Receives extracted medicines list from state
# Uses ValidationTool to check each medicine against warehouse DB
# Classifies medicines into in_stock and out_of_stock
# out_of_stock medicines are passed to Web Research Agent
# in_stock medicines are passed to Order Agent directly

from agents.base_agent import BaseAgent
from tools.validation_tool import ValidationTool
from utils.logger import get_logger

logger = get_logger(__name__)

class ValidationAgent(BaseAgent):
    name = "validation_agent"
    description = "Validates extracted medicines against warehouse database and checks stock levels"

    def __init__(self):
        # Initialize validation tool with DB and vector store
        self.validation_tool = ValidationTool()

    def execute(self, state: dict) -> dict:
        # Guardrail: extracted medicines must exist in state
        if "extracted_medicines" not in state:
            raise ValueError("No extracted medicines found in state")

        medicines = state["extracted_medicines"]

        # Guardrail: medicines list must not be empty
        if not medicines:
            raise ValueError("Extracted medicines list is empty")

        logger.info(f"Validating {len(medicines)} medicines against warehouse DB")

        # Run validation tool — checks stock for each medicine
        validation_result = self.validation_tool.safe_run(medicines)

        in_stock = validation_result.get("in_stock", [])
        out_of_stock = validation_result.get("out_of_stock", [])

        # Update state with validation results
        # Supervisor uses this to decide next agent routing
        state["in_stock_medicines"] = in_stock
        state["out_of_stock_medicines"] = out_of_stock
        state["validation_status"] = "success"

        logger.info(f"Validation complete: {len(in_stock)} in stock, {len(out_of_stock)} out of stock")

        # Flag for Supervisor: if any out of stock trigger web research
        state["requires_web_search"] = len(out_of_stock) > 0

        return state