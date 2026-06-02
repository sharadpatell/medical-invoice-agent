# Parallel Workflow — runs multiple agents simultaneously
# Used for: Validation + Web Research running at same time
# Fan-out: splits state to multiple agents
# Fan-in: merges results back into single state
# Uses ThreadPoolExecutor for true parallel execution

from workflows.base_workflow import BaseWorkflow
from utils.logger import get_logger
import concurrent.futures

logger = get_logger(__name__)

class ParallelWorkflow(BaseWorkflow):
    name = "parallel_workflow"
    description = "Runs multiple agents in parallel and merges results into single state"

    def __init__(self, agents: list):
        # Accept list of agents to run in parallel
        self.agents = agents

    def _merge_states(self, original_state: dict, results: list) -> dict:
        # Fan-in: merge all parallel agent results back into one state
        # Later results override earlier ones for same keys
        merged = original_state.copy()
        for result in results:
            if result:
                merged.update(result)
        return merged

    def execute(self, state: dict) -> dict:
        self.log_workflow(f"Starting {len(self.agents)} agents in parallel")

        results = []

        # Fan-out: submit all agents simultaneously
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(self.agents)) as executor:
            futures = {
                executor.submit(agent.safe_execute, state.copy()): agent
                for agent in self.agents
            }

            # Fan-in: collect results as they complete
            for future in concurrent.futures.as_completed(futures):
                agent = futures[future]
                try:
                    result = future.result()
                    results.append(result)
                    self.log_workflow(f"Agent {agent.name} completed")
                except Exception as e:
                    logger.error(f"Parallel agent {agent.name} failed: {e}")

        # Merge all results into single state
        merged_state = self._merge_states(state, results)
        self.log_workflow("Parallel workflow completed and states merged")
        return merged_state