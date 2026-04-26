"""Planner module for AURA agent system."""

from typing import List, Dict, Any, Optional, Set
from abc import ABC, abstractmethod


class PlanStep:
    """Represents a single step in a plan."""

    def __init__(self, action: str, parameters: Dict[str, Any], description: str, reasoning: str = "",
                 dependencies: Optional[List[str]] = None, step_id: Optional[str] = None):
        self.action = action
        self.parameters = parameters
        self.description = description
        self.reasoning = reasoning
        self.completed = False
        self.result = None
        self.dependencies = dependencies or []  # List of step IDs this step depends on
        self.step_id = step_id or f"{action}_{id(self)}"  # Unique identifier for the step

    def to_dict(self) -> Dict[str, Any]:
        """Convert step to dictionary."""
        return {
            "action": self.action,
            "parameters": self.parameters,
            "description": self.description,
            "reasoning": self.reasoning,
            "completed": self.completed,
            "result": self.result,
            "dependencies": self.dependencies,
            "step_id": self.step_id,
        }


class Plan:
    """Represents a complete plan with steps that can form a DAG."""

    def __init__(self, goal: str, steps: List[PlanStep]):
        self.goal = goal
        self.steps = steps
        self.completed_steps: Set[str] = set()  # Track completed step IDs
        self.step_results: Dict[str, Any] = {}  # Store results by step ID

    def get_executable_steps(self) -> List[PlanStep]:
        """Get steps that are ready to execute (all dependencies satisfied)."""
        executable = []
        for step in self.steps:
            if step.step_id not in self.completed_steps:
                # Check if all dependencies are completed
                deps_satisfied = all(dep_id in self.completed_steps for dep_id in step.dependencies)
                if deps_satisfied:
                    executable.append(step)
        return executable

    def complete_step(self, step_id: str, result: Any = None) -> None:
        """Mark a step as completed and store its result."""
        self.completed_steps.add(step_id)
        self.step_results[step_id] = result

        # Update the step object if it exists
        for step in self.steps:
            if step.step_id == step_id:
                step.completed = True
                step.result = result
                break

    def is_complete(self) -> bool:
        """Check if plan is fully executed."""
        return len(self.completed_steps) >= len(self.steps)

    def get_step_by_id(self, step_id: str) -> Optional[PlanStep]:
        """Get a step by its ID."""
        for step in self.steps:
            if step.step_id == step_id:
                return step
        return None

    def get_result(self, step_id: str) -> Any:
        """Get the result of a completed step."""
        return self.step_results.get(step_id)

    def to_dict(self) -> Dict[str, Any]:
        """Convert plan to dictionary."""
        return {
            "goal": self.goal,
            "steps": [step.to_dict() for step in self.steps],
            "completed_steps": list(self.completed_steps),
            "step_results": self.step_results,
        }


class Planner(ABC):
    """Abstract base class for planning systems."""

    @abstractmethod
    def create_plan(self, goal: str, context: Dict[str, Any]) -> Plan:
        """Create a plan to achieve the given goal."""
        pass


class SimplePlanner(Planner):
    """Simple planner that creates basic plans."""

    def create_plan(self, goal: str, context: Dict[str, Any]) -> Plan:
        """Create a simple plan with one step."""
        action = context.get("action", "execute_goal")
        # Remove action from parameters to avoid confusion
        parameters = {k: v for k, v in context.items() if k != "action"}
        step = PlanStep(
            action=action,
            parameters=parameters,
            description=f"Execute the goal: {goal}"
        )
        return Plan(goal, [step])


class LLMPlanner(Planner):
    """Advanced planner that uses mock LLM logic to create multi-step plans."""

    def __init__(self):
        self.available_skills = []
        self.available_tools = []

    def set_available_skills(self, skills: List[Dict[str, Any]]) -> None:
        """Set the available skills metadata."""
        self.available_skills = skills

    def set_available_tools(self, tools: List[Dict[str, Any]]) -> None:
        """Set the available tools metadata."""
        self.available_tools = tools

    def create_plan(self, goal: str, context: Dict[str, Any]) -> Plan:
        """Create a structured plan using mock LLM reasoning."""
        query = context.get("query", goal).lower()

        # Use mock LLM logic to analyze query and create plan
        plan_steps = self._mock_llm_plan(query, goal, context)

        return Plan(goal, plan_steps)

    def _mock_llm_plan(self, query: str, goal: str, context: Dict[str, Any]) -> List[PlanStep]:
        """Mock LLM logic to create planning steps based on query analysis with dependencies."""
        steps = []
        step_counter = 0

        # Analyze query for keywords and intent
        query_lower = query.lower()

        # Check for document retrieval needs
        doc_retrieval_step = None
        if any(word in query_lower for word in ["find", "search", "lookup", "retrieve", "information about"]):
            doc_retrieval_step = PlanStep(
                action="retrieve_documents",
                parameters={"query": query, "limit": 3},
                description="Search for relevant documents to provide context",
                reasoning="The query indicates a need for information retrieval. Using document retrieval to gather relevant context before proceeding with the main task.",
                step_id=f"retrieve_docs_{step_counter}"
            )
            steps.append(doc_retrieval_step)
            step_counter += 1

        # Check for financial analysis needs
        pnl_step = None
        if any(word in query_lower for word in ["calculate", "pnl", "profit", "loss", "financial"]):
            # If we have data in context, use it
            if "revenues" in context or "costs" in context:
                pnl_step = PlanStep(
                    action="calculate_pnl",
                    parameters={
                        "revenues": context.get("revenues", []),
                        "costs": context.get("costs", []),
                        "currency": context.get("currency", "USD")
                    },
                    description="Calculate profit and loss from financial data",
                    reasoning="Financial calculation keywords detected. The available PnL calculation skill can process the revenue and cost data to provide financial insights.",
                    step_id=f"calculate_pnl_{step_counter}"
                )
                steps.append(pnl_step)
                step_counter += 1
            else:
                # Need to get data first - create dependent steps
                if not doc_retrieval_step:
                    doc_retrieval_step = PlanStep(
                        action="retrieve_documents",
                        parameters={"query": "financial data analysis", "limit": 2},
                        description="Gather financial data for analysis",
                        reasoning="Financial analysis requested but no data provided. Retrieving relevant financial documents to understand the context.",
                        step_id=f"retrieve_financial_data_{step_counter}"
                    )
                    steps.append(doc_retrieval_step)
                    step_counter += 1

                pnl_step = PlanStep(
                    action="calculate_pnl",
                    parameters={"revenues": [], "costs": []},  # Would be filled from previous step
                    description="Calculate profit and loss after data retrieval",
                    reasoning="With financial data now available, perform PnL calculation to complete the financial analysis.",
                    dependencies=[doc_retrieval_step.step_id] if doc_retrieval_step else [],
                    step_id=f"calculate_pnl_{step_counter}"
                )
                steps.append(pnl_step)
                step_counter += 1

        # Check for reconciliation needs
        reconcile_step = None
        if any(word in query_lower for word in ["compare", "reconcile", "match", "discrepancy", "difference"]):
            if "source_data" in context and "target_data" in context:
                reconcile_step = PlanStep(
                    action="reconcile_data",
                    parameters={
                        "source_data": context["source_data"],
                        "target_data": context["target_data"],
                        "key_field": context.get("key_field", "id")
                    },
                    description="Compare datasets to identify matches and discrepancies",
                    reasoning="Reconciliation keywords detected with source and target data available. Using reconciliation skill to compare datasets and identify any differences.",
                    step_id=f"reconcile_data_{step_counter}"
                )
                steps.append(reconcile_step)
                step_counter += 1
            else:
                if not doc_retrieval_step:
                    doc_retrieval_step = PlanStep(
                        action="retrieve_documents",
                        parameters={"query": "data reconciliation examples", "limit": 2},
                        description="Find examples of data reconciliation",
                        reasoning="Reconciliation requested but insufficient data provided. Retrieving examples to understand the reconciliation requirements.",
                        step_id=f"retrieve_reconciliation_examples_{step_counter}"
                    )
                    steps.append(doc_retrieval_step)
                    step_counter += 1

        # Check for reporting needs
        report_step = None
        if any(word in query_lower for word in ["report", "generate", "create", "summary"]):
            # Create dependencies based on previous analysis steps
            report_deps = []
            if pnl_step:
                report_deps.append(pnl_step.step_id)
            if reconcile_step:
                report_deps.append(reconcile_step.step_id)

            # If we have data from previous steps, use it for reporting
            report_data = context.copy()
            if steps and any(step.action in ["calculate_pnl", "reconcile_data"] for step in steps):
                # Would use results from previous steps
                report_data["analysis_results"] = "Results from previous analysis steps"

            report_step = PlanStep(
                action="generate_report",
                parameters={
                    "data": report_data,
                    "report_type": "summary",
                    "format": "text",
                    "title": f"Report for: {goal}"
                },
                description="Generate a comprehensive report based on analysis",
                reasoning="Reporting keywords detected. Creating a structured report to summarize findings and provide actionable insights.",
                dependencies=report_deps,
                step_id=f"generate_report_{step_counter}"
            )
            steps.append(report_step)
            step_counter += 1

        # If no specific skills matched, provide a general response
        if not steps:
            steps.append(PlanStep(
                action="retrieve_documents",
                parameters={"query": query, "limit": 5},
                description="Search for information related to the query",
                reasoning="No specific analysis skills matched the query. Using document retrieval to find relevant information and provide helpful context.",
                step_id=f"retrieve_general_{step_counter}"
            ))

        # Ensure we have at least one step
        if not steps:
            steps.append(PlanStep(
                action="execute_goal",
                parameters=context,
                description=f"Execute the goal: {goal}",
                reasoning="Fallback action when no specific skills can be applied to the query.",
                step_id=f"execute_goal_{step_counter}"
            ))

        return steps