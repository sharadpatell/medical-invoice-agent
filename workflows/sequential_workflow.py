# Sequential Workflow — runs agents one after another
# Used for: Extraction → Validation → Order → Voice
# Each agent receives output state of previous agent as input
# If any agent fails, pipeline stops immediately

from workflows.base_workflow import BaseWorkflow
from utils.logger import get_logger

logger = get_logger(__name__)

class SequentialWorkflow(BaseWorkflow):
    name = "sequential_workflow"
    description = "Runs agents sequentially, passing state from one to the next"

    def __init__(self, agents: list):
        # Accept ordered list of agents to run sequentially
        self.agents = agents

    def execute(self, state: dict) -> dict:
        self.log_workflow(f"Starting with {len(self.agents)} agents")

        for agent in self.agents:
            self.log_workflow(f"Running agent: {agent.name}")

            # Pass state through each agent sequentially
            state = agent.safe_execute(state)

            # Stop pipeline if any agent reports error
            if state.get("error"):
                self.log_workflow(f"Pipeline stopped at agent: {agent.name}")
                break

        self.log_workflow("Sequential workflow completed")
        return state