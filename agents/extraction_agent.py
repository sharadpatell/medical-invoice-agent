# Extraction Agent — First agent in the pipeline
# Receives invoice file path from Supervisor via state
# Uses MCP Filesystem Protocol to read invoice file
# Calls ExtractionTool to extract medicines from invoice
# Passes structured medicine list to next agent via state

from agents.base_agent import BaseAgent
from tools.extraction_tool import ExtractionTool
from protocols.mcp_protocol import MCPFilesystemProtocol
from utils.logger import get_logger

logger = get_logger(__name__)

class ExtractionAgent(BaseAgent):
    name = "extraction_agent"
    description = "Extracts medicine name, quantity and price from uploaded invoice"

    def __init__(self):
        # Initialize extraction tool and MCP protocol
        self.extraction_tool = ExtractionTool()
        self.mcp = MCPFilesystemProtocol()

    def execute(self, state: dict) -> dict:
        # Guardrail: invoice filename must exist in state
        if "invoice_filename" not in state:
            raise ValueError("No invoice filename provided in state")

        invoice_filename = state["invoice_filename"]

        # MCP Tool 1: Read invoice file path via filesystem protocol
        logger.info(f"MCP Read: fetching invoice {invoice_filename}")
        mcp_result = self.mcp.read_invoice(invoice_filename)

        if mcp_result["status"] != "success":
            raise ValueError(f"MCP failed to read invoice: {invoice_filename}")

        filepath = mcp_result["filepath"]

        # Extract medicines from invoice using extraction tool
        medicines = self.extraction_tool.safe_run(filepath)

        # Guardrail: at least one medicine must be extracted
        if not medicines:
            raise ValueError("No medicines extracted from invoice")

        # Update state with extracted medicines for next agent
        state["extracted_medicines"] = medicines
        state["extraction_status"] = "success"
        state["invoice_filepath"] = filepath

        logger.info(f"Extraction Agent: extracted {len(medicines)} medicines")
        return state