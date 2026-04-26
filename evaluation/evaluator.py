"""Evaluation framework for AURA agent system."""

import json
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from pathlib import Path

from aura import Agent
from aura.core import LLMPlanner, SimplePlanner


@dataclass
class EvaluationResult:
    """Result of evaluating a single query."""
    query_id: str
    query: str
    expected_success: bool
    actual_success: bool
    expected_skills: List[str]
    actual_skills: List[str]
    execution_time: float
    error: Optional[str] = None
    plan_steps: Optional[List[Dict[str, Any]]] = None

    @property
    def skill_accuracy(self) -> float:
        """Calculate accuracy of skill selection (0.0 to 1.0)."""
        if not self.expected_skills:
            return 1.0 if not self.actual_skills else 0.0

        expected_set = set(self.expected_skills)
        actual_set = set(self.actual_skills)

        # Calculate Jaccard similarity (intersection over union)
        intersection = len(expected_set & actual_set)
        union = len(expected_set | actual_set)

        return intersection / union if union > 0 else 0.0

    @property
    def success_match(self) -> bool:
        """Check if actual success matches expected success."""
        return self.actual_success == self.expected_success


@dataclass
class EvaluationMetrics:
    """Overall evaluation metrics."""
    total_queries: int
    successful_queries: int
    failed_queries: int
    success_rate: float
    average_skill_accuracy: float
    average_execution_time: float
    skill_accuracy_distribution: Dict[str, float]

    def __str__(self) -> str:
        return f"""
Evaluation Results:
==================
Total Queries: {self.total_queries}
Successful Queries: {self.successful_queries}
Failed Queries: {self.failed_queries}
Success Rate: {self.success_rate:.2%}
Average Skill Accuracy: {self.average_skill_accuracy:.2%}
Average Execution Time: {self.average_execution_time:.3f}s

Skill Accuracy Distribution:
{chr(10).join(f"  {k}: {v:.2%}" for k, v in self.skill_accuracy_distribution.items())}
"""


class AURAEvaluator:
    """Evaluator for AURA agent system."""

    def __init__(self, dataset_path: str, planner_type: str = "llm"):
        """
        Initialize evaluator.

        Args:
            dataset_path: Path to the evaluation dataset JSON file
            planner_type: Type of planner to use ("llm" or "simple")
        """
        self.dataset_path = Path(dataset_path)
        self.planner_type = planner_type
        self.dataset: List[Dict[str, Any]] = []
        self.results: List[EvaluationResult] = []

        # Load dataset
        self._load_dataset()

        # Create agent
        self._create_agent()

    def _load_dataset(self) -> None:
        """Load evaluation dataset from JSON file."""
        if not self.dataset_path.exists():
            raise FileNotFoundError(f"Dataset file not found: {self.dataset_path}")

        with open(self.dataset_path, 'r') as f:
            self.dataset = json.load(f)

        print(f"Loaded {len(self.dataset)} evaluation queries from {self.dataset_path}")

    def _create_agent(self) -> None:
        """Create AURA agent with appropriate skills."""
        from aura.skills import PnLCalculationSkill, ReconciliationSkill, ReportGenerationSkill, DocumentRetrievalSkill

        # Create skills
        skills = [
            PnLCalculationSkill(),
            ReconciliationSkill(),
            ReportGenerationSkill(),
            DocumentRetrievalSkill()
        ]

        # Create planner
        if self.planner_type == "llm":
            planner = LLMPlanner()
            # Set up skill metadata for LLM planner
            skill_metadata = [
                {
                    "name": "calculate_pnl",
                    "description": "Calculate profit and loss from revenue and cost data",
                    "parameters": {
                        "revenues": {"type": "list", "required": True},
                        "costs": {"type": "list", "required": True}
                    }
                },
                {
                    "name": "reconcile_data",
                    "description": "Compare two datasets to find matches and discrepancies",
                    "parameters": {
                        "source_data": {"type": "list", "required": True},
                        "target_data": {"type": "list", "required": True}
                    }
                },
                {
                    "name": "generate_report",
                    "description": "Generate formatted reports from data",
                    "parameters": {
                        "data": {"type": "dict", "required": True},
                        "format": {"type": "string", "required": False}
                    }
                },
                {
                    "name": "retrieve_documents",
                    "description": "Search for relevant documents",
                    "parameters": {
                        "query": {"type": "string", "required": True},
                        "limit": {"type": "integer", "required": False}
                    }
                }
            ]
            planner.set_available_skills(skill_metadata)
        else:
            planner = SimplePlanner()

        # Create agent
        self.agent = Agent(planner=planner, available_skills=skills)

    def _extract_actual_skills(self, result: Dict[str, Any]) -> List[str]:
        """Extract the skills that were actually used from the result."""
        skills = []

        # Check if we have a plan with steps
        if result.get('result') and hasattr(result['result'], 'steps'):
            plan = result['result']
            skills = list(set(step.action for step in plan.steps))

        return skills

    def evaluate_query(self, query_data: Dict[str, Any]) -> EvaluationResult:
        """Evaluate a single query."""
        query_id = query_data['id']
        query = query_data['query']
        context = query_data.get('context', {})
        expected_skills = query_data.get('expected_skills', [])
        expected_success = query_data.get('expected_success', True)

        print(f"Evaluating query {query_id}: {query[:50]}...")

        # Time the execution
        start_time = time.time()

        try:
            # Execute the query
            result = self.agent.process_task(query, context)
            execution_time = time.time() - start_time

            # Extract actual results
            actual_success = result.get('success', False)
            actual_skills = self._extract_actual_skills(result)

            # Extract plan steps for analysis
            plan_steps = None
            if result.get('result') and hasattr(result['result'], 'steps'):
                plan_steps = [
                    {
                        'action': step.action,
                        'description': step.description,
                        'parameters': step.parameters
                    }
                    for step in result['result'].steps
                ]

            return EvaluationResult(
                query_id=query_id,
                query=query,
                expected_success=expected_success,
                actual_success=actual_success,
                expected_skills=expected_skills,
                actual_skills=actual_skills,
                execution_time=execution_time,
                plan_steps=plan_steps
            )

        except Exception as e:
            execution_time = time.time() - start_time
            return EvaluationResult(
                query_id=query_id,
                query=query,
                expected_success=expected_success,
                actual_success=False,
                expected_skills=expected_skills,
                actual_skills=[],
                execution_time=execution_time,
                error=str(e)
            )

    def run_evaluation(self) -> EvaluationMetrics:
        """Run evaluation on all queries in the dataset."""
        print(f"Starting AURA evaluation with {self.planner_type} planner...")
        print("=" * 60)

        self.results = []

        for query_data in self.dataset:
            result = self.evaluate_query(query_data)
            self.results.append(result)

            # Print immediate result
            status = "✓" if result.success_match else "✗"
            print(f"  {status} {result.query_id}: Success={result.actual_success}, "
                  f"Skill Accuracy={result.skill_accuracy:.2f}")

        print("\n" + "=" * 60)

        # Calculate metrics
        metrics = self._calculate_metrics()
        print(metrics)

        return metrics

    def _calculate_metrics(self) -> EvaluationMetrics:
        """Calculate overall evaluation metrics."""
        total_queries = len(self.results)
        successful_queries = sum(1 for r in self.results if r.success_match)
        failed_queries = total_queries - successful_queries

        success_rate = successful_queries / total_queries if total_queries > 0 else 0.0

        skill_accuracies = [r.skill_accuracy for r in self.results]
        average_skill_accuracy = sum(skill_accuracies) / len(skill_accuracies) if skill_accuracies else 0.0

        execution_times = [r.execution_time for r in self.results]
        average_execution_time = sum(execution_times) / len(execution_times) if execution_times else 0.0

        # Skill accuracy distribution
        skill_accuracy_distribution = {}
        for result in self.results:
            for skill in result.expected_skills:
                if skill not in skill_accuracy_distribution:
                    skill_accuracy_distribution[skill] = []
                skill_accuracy_distribution[skill].append(result.skill_accuracy)

        # Average accuracy per skill
        for skill in skill_accuracy_distribution:
            accuracies = skill_accuracy_distribution[skill]
            skill_accuracy_distribution[skill] = sum(accuracies) / len(accuracies) if accuracies else 0.0

        return EvaluationMetrics(
            total_queries=total_queries,
            successful_queries=successful_queries,
            failed_queries=failed_queries,
            success_rate=success_rate,
            average_skill_accuracy=average_skill_accuracy,
            average_execution_time=average_execution_time,
            skill_accuracy_distribution=skill_accuracy_distribution
        )

    def save_results(self, output_path: str) -> None:
        """Save evaluation results to JSON file."""
        def make_serializable(obj):
            """Convert objects to JSON-serializable format."""
            if hasattr(obj, '__dict__'):
                return str(obj)  # Convert objects to string representation
            elif isinstance(obj, dict):
                return {k: make_serializable(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [make_serializable(item) for item in obj]
            else:
                return obj

        results_dict = {
            'metadata': {
                'dataset_path': str(self.dataset_path),
                'planner_type': self.planner_type,
                'evaluation_timestamp': time.time()
            },
            'results': [
                {
                    'query_id': r.query_id,
                    'query': r.query,
                    'expected_success': r.expected_success,
                    'actual_success': r.actual_success,
                    'expected_skills': r.expected_skills,
                    'actual_skills': r.actual_skills,
                    'execution_time': r.execution_time,
                    'skill_accuracy': r.skill_accuracy,
                    'success_match': r.success_match,
                    'error': r.error,
                    'plan_steps': make_serializable(r.plan_steps) if r.plan_steps else None
                }
                for r in self.results
            ]
        }

        output_path = Path(output_path)
        with open(output_path, 'w') as f:
            json.dump(results_dict, f, indent=2)

        print(f"Results saved to {output_path}")