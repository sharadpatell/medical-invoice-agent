# Web Research Agent — Runs in PARALLEL with Validation Agent results
# Only triggered when medicines are out of stock or not found in DB
# Uses Tavily API via SearchTool to find external vendors
# This is what differentiates from simple ChatGPT — real web action
# Results passed to Order Agent for final decision

from agents.base_agent import BaseAgent
from tools.search_tool import SearchTool
from utils.logger import get_logger
import concurrent.futures

logger = get_logger(__name__)

class WebResearchAgent(BaseAgent):
    name = "web_research_agent"
    description = "Searches web for external vendors for out of stock medicines using Tavily"

    def __init__(self):
        # Initialize Tavily search tool
        self.search_tool = SearchTool()

    def _search_single_medicine(self, medicine: dict) -> dict:
        # Search vendors for a single medicine
        # Called in parallel for each out of stock medicine
        medicine_name = medicine.get("medicine_name", "")
        logger.info(f"Searching vendors for: {medicine_name}")

        vendors = self.search_tool.safe_run(
            medicine_name=medicine_name,
            location="India"
        )

        return {
            "medicine_name": medicine_name,
            "required_quantity": medicine.get("quantity", 0),
            "vendors": vendors,
            "search_status": "found" if vendors else "not_found"
        }

    def execute(self, state: dict) -> dict:
        # Guardrail: only run if web search is required
        if not state.get("requires_web_search", False):
            logger.info("Web Research Agent: no out of stock medicines, skipping")
            state["vendor_results"] = []
            state["web_research_status"] = "skipped"
            return state

        out_of_stock = state.get("out_of_stock_medicines", [])

        # Guardrail: must have out of stock medicines to search
        if not out_of_stock:
            state["vendor_results"] = []
            state["web_research_status"] = "skipped"
            return state

        logger.info(f"Web Research Agent: searching vendors for {len(out_of_stock)} medicines")

        # PARALLEL EXECUTION — search all out of stock medicines simultaneously
        # This is a key agentic pattern — fan-out across multiple medicines
        vendor_results = []
        with concurrent.futures.ThreadPoolExecutor() as executor:
            futures = {
                executor.submit(self._search_single_medicine, medicine): medicine
                for medicine in out_of_stock
            }
            for future in concurrent.futures.as_completed(futures):
                try:
                    result = future.result()
                    vendor_results.append(result)
                except Exception as e:
                    medicine = futures[future]
                    logger.error(f"Vendor search failed for {medicine.get('medicine_name')}: {e}")

        # Update state with vendor search results
        state["vendor_results"] = vendor_results
        state["web_research_status"] = "success"

        logger.info(f"Web Research Agent: found vendors for {len(vendor_results)} medicines")
        return state