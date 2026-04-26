"""Tests for DAG execution in the executor."""

import unittest

from aura.core.executor import SimpleExecutor
from aura.core.planner import Plan, PlanStep


class ExecutorDAGTests(unittest.TestCase):
    """Verify DAG-based execution behavior."""

    def setUp(self) -> None:
        self.executor = SimpleExecutor(max_workers=2)
        self.executor.register_handler("root", self._root_handler)
        self.executor.register_handler("child", self._child_handler)
        self.executor.register_handler("parallel", self._parallel_handler)
        self.executor.register_handler("failing", self._failing_handler)

    def _root_handler(self, parameters, context):
        return {"value": parameters["value"]}

    def _child_handler(self, parameters, context):
        parent_value = context["result_root"].get("value", 0)
        return {"value": parent_value + parameters["increment"]}

    def _parallel_handler(self, parameters, context):
        return {"label": parameters["label"]}

    def _failing_handler(self, parameters, context):
        raise RuntimeError("boom")

    def test_executes_dag_with_dependencies(self):
        plan = Plan(
            "dag success",
            [
                PlanStep("root", {"value": 2}, "Root step", step_id="root"),
                PlanStep(
                    "child",
                    {"increment": 3},
                    "Child step",
                    dependencies=["root"],
                    step_id="child",
                ),
            ],
        )

        result = self.executor.execute_plan(plan, {})

        self.assertTrue(result.success)
        self.assertTrue(plan.is_complete())
        self.assertEqual(plan.get_result("child")["value"], 5)
        self.assertEqual(result.trace.final_context["result_root"]["value"], 2)
        self.assertEqual(result.trace.final_context["result_child"]["value"], 5)

    def test_executes_independent_steps_in_same_plan(self):
        plan = Plan(
            "parallel ready steps",
            [
                PlanStep("parallel", {"label": "a"}, "Parallel A", step_id="a"),
                PlanStep("parallel", {"label": "b"}, "Parallel B", step_id="b"),
            ],
        )

        result = self.executor.execute_plan(plan, {})

        self.assertTrue(result.success)
        self.assertEqual(2, len(result.trace.steps))
        self.assertCountEqual(plan.completed_steps, ["a", "b"])

    def test_blocks_downstream_steps_after_failure(self):
        plan = Plan(
            "dag failure",
            [
                PlanStep("failing", {}, "Will fail", step_id="failed_root"),
                PlanStep(
                    "child",
                    {"increment": 1},
                    "Blocked child",
                    dependencies=["failed_root"],
                    step_id="blocked_child",
                ),
            ],
        )

        result = self.executor.execute_plan(plan, {})

        self.assertFalse(result.success)
        self.assertIn("Failed steps: ['failed_root']", result.error)
        self.assertIn("Blocked steps: ['blocked_child']", result.error)
        self.assertFalse(plan.get_step_by_id("blocked_child").completed)

    def test_rejects_unknown_dependencies(self):
        plan = Plan(
            "missing dependency",
            [
                PlanStep(
                    "root",
                    {"value": 1},
                    "Invalid dependency",
                    dependencies=["missing_step"],
                    step_id="root",
                ),
            ],
        )

        result = self.executor.execute_plan(plan, {})

        self.assertFalse(result.success)
        self.assertEqual(
            "Plan contains unknown dependencies: ['missing_step']",
            result.error,
        )

    def test_rejects_cycles(self):
        plan = Plan(
            "cyclic graph",
            [
                PlanStep("root", {"value": 1}, "Step A", dependencies=["b"], step_id="a"),
                PlanStep("child", {"increment": 1}, "Step B", dependencies=["a"], step_id="b"),
            ],
        )

        result = self.executor.execute_plan(plan, {})

        self.assertFalse(result.success)
        self.assertEqual(
            "Plan contains cyclic dependencies and cannot be executed",
            result.error,
        )


if __name__ == "__main__":
    unittest.main()
