# Tool to search for external medical vendors/suppliers via Tavily API
# Triggered only when medicine is out of stock or not found in warehouse
# Returns list of potential vendors with contact and location details
# This is where web search agent gets its real-time external data

from tavily import TavilyClient
from tools.base_tool import BaseTool
from utils.logger import get_logger
from dotenv import load_dotenv
import os

load_dotenv()

logger = get_logger(__name__)

class SearchTool(BaseTool):
    name = "search_tool"
    description = "Searches web for external vendors supplying out-of-stock medicines"

    def __init__(self):
        # Initialize Tavily client with API key from .env
        api_key = os.getenv("TAVILY_API_KEY")
        if not api_key:
            raise ValueError("TAVILY_API_KEY not found in .env file")
        self.client = TavilyClient(api_key=api_key)

    def run(self, medicine_name: str, location: str = "India") -> list:
        # Guardrail: medicine name must be provided
        if not medicine_name:
            raise ValueError("Medicine name is required for vendor search")

        # Build search query for finding medical vendors
        query = f"medical supplier vendor for {medicine_name} in {location} wholesale pharmacy"
        logger.info(f"Searching vendors for: {medicine_name}")

        response = self.client.search(
            query=query,
            max_results=3,
            search_depth="basic"
        )

        vendors = []
        for result in response.get("results", []):
            # Extract relevant vendor information from search results
            vendors.append({
                "medicine_name": medicine_name,
                "vendor_name": result.get("title", "Unknown"),
                "vendor_url": result.get("url", ""),
                "description": result.get("content", "")[:200],
                "source": "tavily_web_search"
            })

        logger.info(f"Found {len(vendors)} vendors for {medicine_name}")
        return vendors