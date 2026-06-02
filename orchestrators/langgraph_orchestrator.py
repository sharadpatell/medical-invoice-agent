# LangGraph Orchestrator — Defines the state machine for the pipeline
# Uses LangGraph to manage agent flow, state transitions and routing
# Implements hierarchical, sequential and parallel execution patterns
# State is passed between nodes (agents) via TypedDict
# Supervisor Agent is the controller — LangGraph is the execution engine

from langgraph.graph import StateGraph, END
# from langgraph.pregel import RetryPolicy
from typing import TypedDict, List, Optional, Any
from agents.supervisor_agent import SupervisorAgent
from utils.logger import get_logger

logger = get_logger(__name__)

# ─────────────────────────────────────────
# PIPELINE STATE DEFINITION
# ─────────────────────────────────────────

class PipelineState(TypedDict):
    # Input
    invoice_filename: str

    # Extraction Agent outputs
    extracted_medicines: Optional[List[dict]]
    extraction_status: Optional[str]
    invoice_filepath: Optional[str]

    # Validation Agent outputs
    in_stock_medicines: Optional[List[dict]]
    out_of_stock_medicines: Optional[List[dict]]
    validation_status: Optional[str]
    requires_web_search: Optional[bool]

    # Web Research Agent outputs
    vendor_results: Optional[List[dict]]
    web_research_status: Optional[str]

    # Order Agent outputs
    order_record: Optional[dict]
    order_file: Optional[str]
    order_status: Optional[str]

    # Voice Agent outputs
    voice_summary: Optional[str]
    voice_status: Optional[str]

    # Pipeline level
    pipeline_status: Optional[str]
    error: Optional[str]
    failed_agent: Optional[str]
    a2a_message_history: Optional[List[dict]]

# ─────────────────────────────────────────
# NODE FUNCTIONS
# ─────────────────────────────────────────

def run_supervisor(state: PipelineState) -> PipelineState:
    # Single node that runs entire supervised pipeline
    # Supervisor internally handles all agent orchestration
    # LangGraph manages state flow in and out of this node
    logger.info("LangGraph: Supervisor node triggered")
    supervisor = SupervisorAgent()
    return supervisor.safe_execute(dict(state))

def handle_error(state: PipelineState) -> PipelineState:
    # Error handler node — triggered when pipeline fails
    # Logs error and returns safe failure state
    logger.error(f"LangGraph: Pipeline error in agent [{state.get('failed_agent')}]: {state.get('error')}")
    state["pipeline_status"] = "failed"
    return state

# ─────────────────────────────────────────
# ROUTING FUNCTION
# ─────────────────────────────────────────

def route_after_supervisor(state: PipelineState) -> str:
    # Conditional routing based on pipeline state
    # If error occurred route to error handler
    # Otherwise route to END
    if state.get("error"):
        logger.warning("LangGraph: routing to error handler")
        return "error_handler"
    logger.info("LangGraph: routing to END")
    return "end"

# ─────────────────────────────────────────
# GRAPH BUILDER
# ─────────────────────────────────────────

def build_graph():
    # Initialize LangGraph state machine
    graph = StateGraph(PipelineState)

    
    graph.add_node(
    "supervisor",
    run_supervisor
)
    graph.add_node("error_handler", handle_error)

    # Set entry point — pipeline always starts at supervisor
    graph.set_entry_point("supervisor")

    # Conditional edge — route based on success or failure
    graph.add_conditional_edges(
        "supervisor",
        route_after_supervisor,
        {
            "error_handler": "error_handler",
            "end": END
        }
    )

    # Error handler always ends pipeline
    graph.add_edge("error_handler", END)

    logger.info("LangGraph: graph compiled successfully")
    return graph.compile()

# ─────────────────────────────────────────
# PIPELINE RUNNER
# ─────────────────────────────────────────

def run_pipeline(invoice_filename: str) -> dict:
    # Entry point to run the full pipeline
    # Called by Streamlit UI with invoice filename
    logger.info(f"LangGraph: starting pipeline for invoice: {invoice_filename}")

    # Build and compile graph
    app = build_graph()

    # Initial state — only invoice filename needed to start
    initial_state = {
        "invoice_filename": invoice_filename,
        "extracted_medicines": None,
        "extraction_status": None,
        "invoice_filepath": None,
        "in_stock_medicines": None,
        "out_of_stock_medicines": None,
        "validation_status": None,
        "requires_web_search": None,
        "vendor_results": None,
        "web_research_status": None,
        "order_record": None,
        "order_file": None,
        "order_status": None,
        "voice_summary": None,
        "voice_status": None,
        "pipeline_status": None,
        "error": None,
        "failed_agent": None,
        "a2a_message_history": None
    }

    # Run pipeline and return final state
    final_state = app.invoke(initial_state)
    logger.info(f"LangGraph: pipeline finished with status: {final_state.get('pipeline_status')}")
    return final_state



def stream_pipeline(invoice_filename: str):
    # Stream pipeline state updates in real time
    # Yields state after each node completes
    # Used by Streamlit for live UI updates
    logger.info(f"LangGraph: streaming pipeline for invoice: {invoice_filename}")
    
    app = build_graph()
    
    initial_state = {
        "invoice_filename": invoice_filename,
        "extracted_medicines": None,
        "extraction_status": None,
        "invoice_filepath": None,
        "in_stock_medicines": None,
        "out_of_stock_medicines": None,
        "validation_status": None,
        "requires_web_search": None,
        "vendor_results": None,
        "web_research_status": None,
        "order_record": None,
        "order_file": None,
        "order_status": None,
        "voice_summary": None,
        "voice_status": None,
        "pipeline_status": None,
        "error": None,
        "failed_agent": None,
        "a2a_message_history": None
    }
    
    # Stream mode "updates" yields state after each node
    for chunk in app.stream(initial_state, stream_mode="updates"):
        yield chunk