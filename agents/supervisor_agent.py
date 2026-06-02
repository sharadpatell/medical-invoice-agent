# Supervisor Agent — Top of the hierarchy
# Orchestrates entire pipeline from invoice upload to voice summary
# Enforces all guardrails before delegating to sub-agents
# Controls sequential and parallel execution patterns
# Uses A2A Protocol for agent communication tracking
# This is the brain of the entire multi-agent system

from agents.base_agent import BaseAgent
from agents.extraction_agent import ExtractionAgent
from agents.validation_agent import ValidationAgent
from agents.web_research_agent import WebResearchAgent
from agents.order_agent import OrderAgent
from agents.voice_agent import VoiceAgent
from protocols.a2a_protocol import A2AProtocol
from utils.logger import get_logger
import concurrent.futures
import yaml

logger = get_logger(__name__)

def load_config():
    with open("configs/model_config.yaml", "r") as f:
        return yaml.safe_load(f)

class SupervisorAgent(BaseAgent):
    name = "supervisor_agent"
    description = "Orchestrates full invoice processing pipeline with hierarchy and guardrails"

    def __init__(self):
        # Initialize all sub-agents
        # Supervisor owns and manages all agents below it
        self.extraction_agent = ExtractionAgent()
        self.validation_agent = ValidationAgent()
        self.web_research_agent = WebResearchAgent()
        self.order_agent = OrderAgent()
        self.voice_agent = VoiceAgent()

        # A2A protocol for tracking inter-agent communication
        self.a2a = A2AProtocol()

        # Load guardrail config
        self.config = load_config()
        self.supported_file_types = self.config["guardrails"]["supported_file_types"]

    # ─────────────────────────────────────────
    # GUARDRAILS
    # ─────────────────────────────────────────

    def _validate_input(self, state: dict):
        # Guardrail 1: Invoice filename must be present
        if "invoice_filename" not in state or not state["invoice_filename"]:
            raise ValueError("Guardrail failed: No invoice file provided")

        # Guardrail 2: File extension must be supported
        filename = state["invoice_filename"]
        ext = "." + filename.split(".")[-1].lower()
        if ext not in self.supported_file_types:
            raise ValueError(
                f"Guardrail failed: Unsupported file type '{ext}'. "
                f"Supported: {self.supported_file_types}"
            )

        # Guardrail 3: Prompt injection check in filename
        dangerous_patterns = ["<", ">", "script", "ignore", "system"]
        for pattern in dangerous_patterns:
            if pattern.lower() in filename.lower():
                raise ValueError(f"Guardrail failed: Suspicious filename detected")

        logger.info("Supervisor: all input guardrails passed")

    # ─────────────────────────────────────────
    # A2A COMMUNICATION HELPER
    # ─────────────────────────────────────────

    def _send_a2a(self, from_agent: str, to_agent: str, payload: dict, status: str = "success"):
        # Track agent communication via A2A protocol
        # Provides full observability of agent handoffs
        self.a2a.send({
            "from_agent": from_agent,
            "to_agent": to_agent,
            "payload": payload,
            "status": status
        })

    # ─────────────────────────────────────────
    # PARALLEL EXECUTION
    # ─────────────────────────────────────────

    def _run_parallel_validation_and_research(self, state: dict) -> dict:
        # Run Validation Agent and Web Research Agent in parallel
        # Web Research needs validation results so we run validation first
        # Then run web research in parallel with order preparation
        # This is the fan-out pattern in action

        logger.info("Supervisor: running validation agent")
        state = self.validation_agent.safe_execute(state)

        self._send_a2a(
            from_agent="supervisor",
            to_agent="validation_agent",
            payload={"medicines_count": len(state.get("extracted_medicines", []))}
        )

        # Only run web research in parallel if out of stock medicines exist
        if state.get("requires_web_search", False):
            logger.info("Supervisor: running web research agent in parallel")

            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
                # Web research runs as parallel task
                web_future = executor.submit(
                    self.web_research_agent.safe_execute,
                    state.copy()
                )
                # Collect web research results
                web_result = web_future.result()
                state["vendor_results"] = web_result.get("vendor_results", [])
                state["web_research_status"] = web_result.get("web_research_status", "skipped")

            self._send_a2a(
                from_agent="supervisor",
                to_agent="web_research_agent",
                payload={"out_of_stock_count": len(state.get("out_of_stock_medicines", []))}
            )
        else:
            state["vendor_results"] = []
            state["web_research_status"] = "skipped"
            logger.info("Supervisor: web research skipped, all medicines in stock")

        return state

    # ─────────────────────────────────────────
    # MAIN PIPELINE EXECUTION
    # ─────────────────────────────────────────

    def execute(self, state: dict) -> dict:
        logger.info("=" * 50)
        logger.info("Supervisor Agent: pipeline started")
        logger.info("=" * 50)

        # ── GUARDRAILS CHECK ──
        self._validate_input(state)

        # ── STEP 1: SEQUENTIAL — Extraction Agent ──
        # Must run first — all other agents depend on extracted medicines
        logger.info("Supervisor: Step 1 — Extraction Agent (sequential)")
        state = self.extraction_agent.safe_execute(state)

        if state.get("extraction_status") != "success":
            raise ValueError("Pipeline failed at Extraction Agent")

        self._send_a2a(
            from_agent="extraction_agent",
            to_agent="supervisor",
            payload={"extracted_count": len(state.get("extracted_medicines", []))}
        )

        # ── STEP 2: PARALLEL — Validation + Web Research ──
        # Validation runs first, web research triggered in parallel if needed
        logger.info("Supervisor: Step 2 — Validation + Web Research (parallel)")
        state = self._run_parallel_validation_and_research(state)

        if state.get("validation_status") != "success":
            raise ValueError("Pipeline failed at Validation Agent")

        # ── STEP 3: SEQUENTIAL — Order Agent ──
        # Runs after both validation and web research complete
        logger.info("Supervisor: Step 3 — Order Agent (sequential)")
        state = self.order_agent.safe_execute(state)

        if state.get("order_status") != "success":
            raise ValueError("Pipeline failed at Order Agent")

        self._send_a2a(
            from_agent="order_agent",
            to_agent="supervisor",
            payload={"order_id": state.get("order_record", {}).get("order_id", "")}
        )

        # ── STEP 4: SEQUENTIAL — Voice Agent ──
        # Final step — inform user about order status
        logger.info("Supervisor: Step 4 — Voice Agent (sequential)")
        state = self.voice_agent.safe_execute(state)

        self._send_a2a(
            from_agent="voice_agent",
            to_agent="supervisor",
            payload={"voice_summary": state.get("voice_summary", "")}
        )

        # ── PIPELINE COMPLETE ──
        state["pipeline_status"] = "completed"
        state["a2a_message_history"] = self.a2a.get_all_messages()

        logger.info("=" * 50)
        logger.info("Supervisor Agent: pipeline completed successfully")
        logger.info("=" * 50)

        return state