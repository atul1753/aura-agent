"""Agent module for AURA agent system."""

from typing import Dict, Any, Optional
from .memory import Memory, InMemoryStorage
from .planner import Planner, SimplePlanner
from .router import Router, RuleBasedRouter
from .executor import Executor, SimpleExecutor


class Agent:
    """Main AURA agent class that orchestrates all components."""

    def __init__(self,
                 memory: Optional[Memory] = None,
                 planner: Optional[Planner] = None,
                 router: Optional[Router] = None,
                 executor: Optional[Executor] = None,
                 available_skills: Optional[list] = None):
        self.memory = memory or InMemoryStorage()
        self.planner = planner or SimplePlanner()
        self.router = router or RuleBasedRouter()
        self.executor = executor or SimpleExecutor()
        self.available_skills = available_skills or []

        # If using LLMPlanner, set available skills
        if hasattr(self.planner, 'set_available_skills'):
            self.planner.set_available_skills(self.available_skills)

        # Register skill handlers with executor
        if isinstance(self.executor, SimpleExecutor):
            for skill in self.available_skills:
                if hasattr(skill, 'execute'):
                    # Use skill name as action
                    action_name = getattr(skill, 'name', skill.__class__.__name__.lower())
                    self.executor.register_handler(action_name, skill.execute)

    def process_task(self, task: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process a task through the agent pipeline."""
        context = context or {}

        # Store task in memory
        task_id = self.memory.store(f"Task: {task}", {"type": "task", "status": "started"})

        try:
            # Route the task
            route = self.router.route(task, context)

            # Create plan
            plan = self.planner.create_plan(task, {**context, "route": route})

            # Execute plan
            result = self.executor.execute_plan(plan, context)

            # Store result
            self.memory.store(
                f"Result for task {task_id}: {result.result}",
                {"type": "result", "task_id": task_id, "success": result.success}
            )

            return {
                "task_id": task_id,
                "success": result.success,
                "result": result.result,
                "trace": getattr(result, 'trace', None),
                "error": getattr(result, 'error', None)
            }

        except Exception as e:
            # Store error
            self.memory.store(
                f"Error for task {task_id}: {str(e)}",
                {"type": "error", "task_id": task_id}
            )
            return {
                "task_id": task_id,
                "success": False,
                "result": None,
                "error": str(e)
            }

    def get_memory(self, query: str, limit: int = 10) -> list:
        """Retrieve relevant memories."""
        entries = self.memory.retrieve(query, limit)
        return [entry.to_dict() for entry in entries]

    def clear_memory(self) -> None:
        """Clear all memories."""
        self.memory.clear()