"""Executor module for AURA agent system."""

from typing import Any, Dict, Optional, Callable, List, Set, Deque
from abc import ABC, abstractmethod
from dataclasses import dataclass
from collections import defaultdict, deque
import concurrent.futures
import threading
from .planner import Plan, PlanStep


@dataclass
class ExecutionStep:
    """Represents a single execution step with its result."""
    step: PlanStep
    success: bool
    result: Any = None
    error: Optional[str] = None
    context_snapshot: Optional[Dict[str, Any]] = None
    execution_order: int = 0  # Order in which step was executed


class ExecutionTrace:
    """Complete execution trace for a plan."""
    def __init__(self):
        self.steps: List[ExecutionStep] = []
        self.final_context: Dict[str, Any] = {}
        self.success: bool = True
        self.error: Optional[str] = None
        self.execution_order: int = 0

    def add_step(self, step: PlanStep, result: 'ExecutionResult', context: Dict[str, Any]) -> None:
        """Add a step to the execution trace."""
        execution_step = ExecutionStep(
            step=step,
            success=result.success,
            result=result.result,
            error=result.error,
            context_snapshot=context.copy(),
            execution_order=self.execution_order
        )
        self.steps.append(execution_step)
        self.execution_order += 1

        if not result.success:
            self.success = False
            self.error = result.error

    def get_final_context(self) -> Dict[str, Any]:
        """Get the final accumulated context."""
        return self.final_context.copy()


class ExecutionResult:
    """Result of executing a plan."""

    def __init__(self, success: bool, result: Any = None, error: Optional[str] = None, trace: Optional[ExecutionTrace] = None):
        self.success = success
        self.result = result  # The plan or final result
        self.error = error
        self.trace = trace  # Execution trace for detailed analysis


class Executor(ABC):
    """Abstract base class for execution systems."""

    @abstractmethod
    def execute_step(self, step: PlanStep, context: Dict[str, Any]) -> ExecutionResult:
        """Execute a single plan step."""
        pass

    @abstractmethod
    def execute_plan(self, plan: Plan, context: Dict[str, Any]) -> 'ExecutionResult':
        """Execute an entire plan and return execution trace."""
        pass


class SimpleExecutor(Executor):
    """DAG-based executor that runs steps with dependencies and supports parallel execution."""

    def __init__(self, max_workers: int = 4):
        self.action_handlers: Dict[str, Callable[[Dict[str, Any], Dict[str, Any]], Any]] = {}
        self.max_workers = max_workers
        self._lock = threading.Lock()  # For thread-safe context updates

    def register_handler(self, action: str, handler: Callable[[Dict[str, Any], Dict[str, Any]], Any]) -> None:
        """Register a handler for a specific action."""
        self.action_handlers[action] = handler

    def execute_step(self, step: PlanStep, context: Dict[str, Any]) -> ExecutionResult:
        """Execute a single step with enhanced error handling."""
        try:
            handler = self.action_handlers.get(step.action)
            if not handler:
                return ExecutionResult(
                    success=False,
                    error=f"No handler registered for action: {step.action}. "
                          f"Available handlers: {list(self.action_handlers.keys())}"
                )

            # Execute the handler with step parameters and shared context
            result = handler(step.parameters, context)

            # Validate result if it's a SkillResult
            if hasattr(result, 'success') and hasattr(result, 'data'):
                if not result.success:
                    return ExecutionResult(
                        success=False,
                        error=f"Skill execution failed: {result.message}"
                    )
                return ExecutionResult(success=True, result=result)
            else:
                # For non-skill results, assume success
                return ExecutionResult(success=True, result=result)

        except Exception as e:
            return ExecutionResult(
                success=False,
                error=f"Step execution failed for '{step.action}': {str(e)}"
            )

    def execute_plan(self, plan: Plan, context: Dict[str, Any]) -> 'ExecutionResult':
        """Execute plan steps as a DAG with parallel execution where possible."""
        trace = ExecutionTrace()
        shared_context = context.copy()

        # Check for cycles in the dependency graph
        if self._has_cycles(plan):
            return ExecutionResult(
                success=False,
                result=plan,
                trace=trace,
                error="Plan contains cyclic dependencies and cannot be executed"
            )

        # Execute steps in topological order with parallelization
        try:
            with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                self._execute_dag(plan, shared_context, trace, executor)

            # Check if all steps completed successfully
            if not plan.is_complete():
                failed_steps = [step for step in plan.steps if not step.completed]
                return ExecutionResult(
                    success=False,
                    result=plan,
                    trace=trace,
                    error=f"Plan execution incomplete. Failed steps: {[s.step_id for s in failed_steps]}"
                )

            trace.final_context = shared_context
            return ExecutionResult(success=True, result=plan, trace=trace)

        except Exception as e:
            trace.final_context = shared_context
            return ExecutionResult(
                success=False,
                result=plan,
                trace=trace,
                error=f"Plan execution failed: {str(e)}"
            )

    def _has_cycles(self, plan: Plan) -> bool:
        """Check if the plan has cyclic dependencies."""
        # Build adjacency list
        graph = defaultdict(list)
        in_degree = defaultdict(int)

        for step in plan.steps:
            for dep in step.dependencies:
                graph[dep].append(step.step_id)
                in_degree[step.step_id] += 1
            if step.step_id not in in_degree:
                in_degree[step.step_id] = 0

        # Kahn's algorithm for cycle detection
        queue = deque([step_id for step_id in in_degree if in_degree[step_id] == 0])
        visited_count = 0

        while queue:
            current = queue.popleft()
            visited_count += 1

            for neighbor in graph[current]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)

        return visited_count != len(plan.steps)

    def _execute_dag(self, plan: Plan, shared_context: Dict[str, Any],
                    trace: ExecutionTrace, executor: concurrent.futures.ThreadPoolExecutor) -> None:
        """Execute the DAG using topological sort with parallel execution."""
        # Build graph structures
        graph = defaultdict(list)  # step_id -> list of dependent steps
        in_degree = defaultdict(int)
        step_map = {step.step_id: step for step in plan.steps}

        for step in plan.steps:
            for dep in step.dependencies:
                graph[dep].append(step.step_id)
                in_degree[step.step_id] += 1
            if step.step_id not in in_degree:
                in_degree[step.step_id] = 0

        # Queue for steps ready to execute
        ready_queue = deque([step_id for step_id in in_degree if in_degree[step_id] == 0])
        futures = {}  # step_id -> future

        while ready_queue or futures:
            # Submit all ready steps for parallel execution
            while ready_queue:
                step_id = ready_queue.popleft()
                step = step_map[step_id]
                future = executor.submit(self._execute_step_thread_safe, step, shared_context.copy())
                futures[step_id] = future

            # Wait for at least one future to complete
            if futures:
                completed_futures = []
                for step_id, future in futures.items():
                    if future.done():
                        completed_futures.append((step_id, future))

                # Process completed futures
                for step_id, future in completed_futures:
                    del futures[step_id]
                    step = step_map[step_id]

                    try:
                        result = future.result()
                        trace.add_step(step, result, shared_context)

                        if result.success:
                            # Update shared context thread-safely
                            with self._lock:
                                self._update_context(shared_context, step, result)
                            plan.complete_step(step_id, result.result)

                            # Add dependent steps to ready queue
                            for dependent_id in graph[step_id]:
                                in_degree[dependent_id] -= 1
                                if in_degree[dependent_id] == 0:
                                    ready_queue.append(dependent_id)
                        else:
                            # Step failed - don't add dependents
                            pass

                    except Exception as e:
                        # Handle execution exception
                        error_result = ExecutionResult(success=False, error=str(e))
                        trace.add_step(step, error_result, shared_context)

    def _execute_step_thread_safe(self, step: PlanStep, context: Dict[str, Any]) -> ExecutionResult:
        """Execute a step in a thread-safe manner."""
        return self.execute_step(step, context)

    def _update_context(self, shared_context: Dict[str, Any], step: PlanStep, result: ExecutionResult) -> None:
        """Update shared context with step results."""
        step_key = f"step_{step.step_id}"
        shared_context[step_key] = result.result

        # If result has data attribute, also store the data
        if hasattr(result.result, 'data'):
            shared_context[f"{step.action}_result"] = result.result.data

        # Store result by step ID for dependency resolution
        shared_context[f"result_{step.step_id}"] = result.result