#!/usr/bin/env python3
"""Financial Analysis Example for AURA Agent System.

This example demonstrates how to use AURA for financial analysis tasks,
showing the planning, execution, and results in detail.
"""

import sys
from typing import Dict, Any
from aura import Agent
from aura.skills import PnLCalculationSkill, ReconciliationSkill, ReportGenerationSkill
from aura.core import LLMPlanner


def get_sample_financial_data() -> Dict[str, Any]:
    """Get sample financial data for analysis."""
    return {
        "company_name": "TechCorp Inc.",
        "period": "Q1 2024",
        "revenues": [100000, 150000, 120000, 180000],  # Monthly revenues
        "costs": [70000, 80000, 75000, 90000],        # Monthly costs
        "transactions": [
            {"id": "TXN001", "amount": 10000.00, "type": "revenue"},
            {"id": "TXN002", "amount": 8500.00, "type": "cost"},
            {"id": "TXN003", "amount": 15000.00, "type": "revenue"},
            {"id": "TXN004", "amount": 7500.00, "type": "cost"},
            {"id": "TXN005", "amount": 12000.00, "type": "revenue"},
        ],
        "reconciliation_source": [
            {"id": "TXN001", "amount": 10000.00},
            {"id": "TXN002", "amount": 8500.00},
            {"id": "TXN003", "amount": 15000.00}
        ],
        "reconciliation_target": [
            {"id": "TXN001", "amount": 10000.00},
            {"id": "TXN002", "amount": 8500.00},
            {"id": "TXN004", "amount": 20000.00}  # Different transaction
        ]
    }


def print_plan_details(plan) -> None:
    """Print detailed information about the execution plan."""
    print("\n" + "="*60)
    print("EXECUTION PLAN")
    print("="*60)
    print(f"Goal: {plan.goal}")
    print(f"Number of steps: {len(plan.steps)}")
    print()

    for i, step in enumerate(plan.steps, 1):
        print(f"Step {i}: {step.action}")
        print(f"  Description: {step.description}")
        if hasattr(step, 'reasoning') and step.reasoning:
            print(f"  Reasoning: {step.reasoning}")
        print(f"  Parameters: {step.parameters}")
        print()


def print_execution_trace(trace) -> None:
    """Print detailed execution trace."""
    print("\n" + "="*60)
    print("EXECUTION TRACE")
    print("="*60)
    print(f"Total steps executed: {len(trace.steps)}")
    print(f"Overall success: {trace.success}")
    if not trace.success and trace.error:
        print(f"Error: {trace.error}")
    print()

    for i, exec_step in enumerate(trace.steps, 1):
        print(f"Step {i}: {exec_step.step.action}")
        print(f"  Status: {'✓ SUCCESS' if exec_step.success else '✗ FAILED'}")
        if exec_step.error:
            print(f"  Error: {exec_step.error}")

        # Print result details based on step type
        if exec_step.success and exec_step.result:
            if hasattr(exec_step.result, 'data') and exec_step.result.data:
                data = exec_step.result.data
                if exec_step.step.action == "calculate_pnl":
                    print(f"  Result: PnL = ${data.get('pnl', 'N/A')} {data.get('currency', 'USD')}")
                elif exec_step.step.action == "reconcile_data":
                    print(f"  Result: {data.get('matched_count', 0)} matches, {data.get('discrepancies_count', 0)} discrepancies")
                elif exec_step.step.action == "generate_report":
                    report_content = data.get('formatted_report', '')
                    print(f"  Result: Generated report ({len(report_content)} characters)")
                    # Show first 200 characters of report
                    if len(report_content) > 200:
                        print(f"  Preview: {report_content[:200]}...")

        print(f"  Context keys: {len(exec_step.context_snapshot)}")
        print()


def print_final_result(result: Dict[str, Any]) -> None:
    """Print the final result summary."""
    print("\n" + "="*60)
    print("FINAL RESULT")
    print("="*60)
    print(f"Task ID: {result.get('task_id', 'N/A')}")
    print(f"Success: {result.get('success', False)}")

    if result.get('error'):
        print(f"Error: {result['error']}")

    plan = result.get('result')
    if plan and hasattr(plan, 'steps'):
        print(f"Plan completed with {len(plan.steps)} steps")
        print("Step results:")

        for i, step in enumerate(plan.steps, 1):
            if step.result and hasattr(step.result, 'data'):
                data = step.result.data
                if step.action == "calculate_pnl":
                    pnl = data.get('pnl', 0)
                    currency = data.get('currency', 'USD')
                    print(f"  {i}. PnL Calculation: ${pnl} {currency}")
                elif step.action == "reconcile_data":
                    matched = data.get('matched_count', 0)
                    discrepancies = data.get('discrepancies_count', 0)
                    print(f"  {i}. Data Reconciliation: {matched} matches, {discrepancies} discrepancies")
                elif step.action == "generate_report":
                    report = data.get('formatted_report', '')
                    print(f"  {i}. Report Generation: {len(report)} characters generated")

    print()


def main():
    """Main function to run the financial analysis example."""
    if len(sys.argv) < 2:
        print("Usage: python financial_analysis_example.py \"<query>\"")
        print("Example: python financial_analysis_example.py \"Analyze financial performance and generate a report\"")
        sys.exit(1)

    query = sys.argv[1]
    print(f"AURA Financial Analysis Example")
    print(f"Query: {query}")
    print()

    # Get sample financial data
    financial_data = get_sample_financial_data()
    print("Sample financial data loaded:")
    print(f"  Company: {financial_data['company_name']}")
    print(f"  Period: {financial_data['period']}")
    print(f"  Monthly revenues: {financial_data['revenues']}")
    print(f"  Monthly costs: {financial_data['costs']}")
    print(f"  Transactions: {len(financial_data['transactions'])}")
    print()

    # Create skills
    pnl_skill = PnLCalculationSkill()
    recon_skill = ReconciliationSkill()
    report_skill = ReportGenerationSkill()

    # Define available skills metadata
    available_skills_metadata = [
        {
            "name": "calculate_pnl",
            "description": "Calculate profit and loss from revenue and cost data",
            "parameters": {
                "revenues": {"type": "list", "required": True},
                "costs": {"type": "list", "required": True},
                "currency": {"type": "string", "required": False}
            }
        },
        {
            "name": "reconcile_data",
            "description": "Compare two datasets to find matches and discrepancies",
            "parameters": {
                "source_data": {"type": "list", "required": True},
                "target_data": {"type": "list", "required": True},
                "key_field": {"type": "string", "required": False}
            }
        },
        {
            "name": "generate_report",
            "description": "Generate formatted reports from data",
            "parameters": {
                "data": {"type": "dict", "required": True},
                "report_type": {"type": "string", "required": False},
                "format": {"type": "string", "required": False}
            }
        }
    ]

    # Create agent with LLMPlanner
    llm_planner = LLMPlanner()
    agent = Agent(planner=llm_planner, available_skills=[pnl_skill, recon_skill, report_skill])
    llm_planner.set_available_skills(available_skills_metadata)

    # Process the query
    print("Processing query with AURA agent...")

    # Prepare context with proper parameter names for reconciliation
    context = financial_data.copy()
    if 'reconciliation_source' in context and 'reconciliation_target' in context:
        context['source_data'] = context.pop('reconciliation_source')
        context['target_data'] = context.pop('reconciliation_target')

    result = agent.process_task(query, context)

    # Print plan details
    if result.get('result'):
        print_plan_details(result['result'])

    # Print execution trace
    if result.get('trace'):
        print_execution_trace(result['trace'])

    # Print final result
    print_final_result(result)

    print("Financial analysis complete!")


if __name__ == "__main__":
    main()