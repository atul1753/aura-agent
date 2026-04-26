#!/usr/bin/env python3
"""Basic example of using AURA agent with skills."""

from aura import Agent
from aura.skills import PnLCalculationSkill, ReconciliationSkill, ReportGenerationSkill, DocumentRetrievalSkill
from aura.tools import ExampleAPITool, InMemoryDocumentStore, Document
from aura.core import SimpleExecutor, LLMPlanner, SimplePlanner


def main():
    """Run basic agent example with skills."""

    # Define available skills metadata for the planner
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
        },
        {
            "name": "retrieve_documents",
            "description": "Search for relevant documents based on query",
            "parameters": {
                "query": {"type": "string", "required": True},
                "limit": {"type": "integer", "required": False}
            }
        }
    ]

    # Create skill instances
    pnl_skill = PnLCalculationSkill()
    recon_skill = ReconciliationSkill()
    report_skill = ReportGenerationSkill()
    doc_retrieval_skill = DocumentRetrievalSkill()

    # Create skill instances list
    available_skills = [pnl_skill, recon_skill, report_skill, doc_retrieval_skill]

    # Create agent with LLMPlanner
    llm_planner = LLMPlanner()
    agent = Agent(planner=llm_planner, available_skills=available_skills)
    llm_planner.set_available_skills(available_skills_metadata)

    # Create simple agent for individual skill demos
    simple_agent = Agent(planner=SimplePlanner(), available_skills=available_skills)

    # Keep skill instances for direct use in examples
    # (handlers are now registered automatically by Agent)

    # Demonstrate PnL calculation
    print("=== PnL Calculation ===")
    pnl_result = simple_agent.process_task("Calculate profit and loss", {
        "action": "calculate_pnl",
        "revenues": [1000, 1500, 800],
        "costs": [700, 600, 500]
    })
    pnl_data = pnl_result['result'].steps[0].result.data
    print(f"PnL Result: ${pnl_data['pnl']} {pnl_data['currency']}")

    # Demonstrate reconciliation
    print("\n=== Data Reconciliation ===")
    recon_result = simple_agent.process_task("Reconcile datasets", {
        "action": "reconcile_data",
        "source_data": [
            {"id": "TXN001", "amount": 100.00},
            {"id": "TXN002", "amount": 200.00},
            {"id": "TXN003", "amount": 150.00}
        ],
        "target_data": [
            {"id": "TXN001", "amount": 100.00},
            {"id": "TXN002", "amount": 195.00},
            {"id": "TXN004", "amount": 250.00}
        ]
    })
    recon_data = recon_result['result'].steps[0].result.data
    print(f"Reconciliation: {recon_data['matched_count']} matches, {recon_data['discrepancies_count']} discrepancies")

    # Demonstrate report generation
    print("\n=== Report Generation ===")
    report_data = {
        "company": "TechCorp Inc.",
        "period": "Q1 2024",
        "total_revenue": 3300,
        "total_costs": 1800,
        "net_profit": 1500,
        "reconciliation_summary": {
            "matched": recon_data['matched_count'],
            "discrepancies": recon_data['discrepancies_count']
        }
    }

    report_result = simple_agent.process_task("Generate financial report", {
        "action": "generate_report",
        "data": report_data,
        "report_type": "financial",
        "format": "text",
        "title": "Q1 Financial Summary"
    })
    report_output = report_result['result'].steps[0].result.data['formatted_report']
    print("Generated Report:")
    print(report_output)

    # Demonstrate LLMPlanner with complex query
    print("\n=== LLM Planner - Complex Financial Analysis ===")
    complex_result = agent.process_task(
        "Analyze financial performance and generate a report",
        {
            "query": "Analyze financial performance and generate a report",
            "revenues": [1000, 1500, 800],
            "costs": [700, 600, 500]
        }
    )

    plan = complex_result['result']
    print(f"Generated plan with {len(plan.steps)} steps:")
    for i, step in enumerate(plan.steps, 1):
        print(f"  Step {i}: {step.action}")
        print(f"    Description: {step.description}")
        print(f"    Reasoning: {step.reasoning}")
        print()

    # Execute the plan and show results
    print("Plan execution results:")
    for i, step in enumerate(plan.steps, 1):
        if step.result:
            if step.action == "calculate_pnl":
                data = step.result.data
                print(f"  PnL Calculation: ${data['pnl']} {data['currency']}")
            elif step.action == "generate_report":
                print(f"  Report Generated: {len(step.result.data['formatted_report'])} characters")
            elif step.action == "retrieve_documents":
                data = step.result.data
                print(f"  Documents Found: {data['total_found']} relevant documents")

    # Demonstrate simple planner comparison
    print("\n=== Comparison with Simple Planner ===")
    simple_agent = Agent(planner=SimplePlanner(), available_skills=available_skills)
    simple_executor = simple_agent.executor
    if isinstance(simple_executor, SimpleExecutor):
        simple_executor.register_handler("calculate_pnl", pnl_skill.execute)

    simple_result = simple_agent.process_task(
        "Calculate PnL",
        {
            "action": "calculate_pnl",
            "revenues": [1000, 1500, 800],
            "costs": [700, 600, 500]
        }
    )

    simple_plan = simple_result['result']
    print(f"Simple planner created plan with {len(simple_plan.steps)} step(s)")
    for i, step in enumerate(simple_plan.steps, 1):
        print(f"  Step {i}: {step.action} - {step.description}")

    # Demonstrate execution trace (if available)
    print("\n=== Execution Trace Analysis ===")
    if 'trace' in complex_result and complex_result['trace']:
        trace = complex_result['trace']
        print(f"Complex task execution completed with {len(trace.steps)} steps:")
        for i, exec_step in enumerate(trace.steps, 1):
            print(f"  Step {i}: {exec_step.step.action}")
            print(f"    Success: {exec_step.success}")
            if exec_step.result and hasattr(exec_step.result, 'data'):
                if exec_step.step.action == "calculate_pnl":
                    print(f"    PnL: ${exec_step.result.data['pnl']}")
                elif exec_step.step.action == "generate_report":
                    print(f"    Report length: {len(exec_step.result.data['formatted_report'])} chars")
            print(f"    Context keys: {list(exec_step.context_snapshot.keys())[:3]}...")  # Show first 3 keys
        print(f"Final context has {len(trace.final_context)} keys")
    else:
        print("Execution trace not available")

    # Original demonstrations (keeping for completeness)
    print("\n=== Document Storage ===")
    doc_store = InMemoryDocumentStore()
    doc = Document("Financial analysis report for Q1 2024 showing positive growth trends.")
    doc_store.store_document(doc)

    results = doc_store.retrieve_documents("financial")
    print(f"Found {len(results.documents)} financial documents")

    # Demonstrate API tool (unchanged)
    print("\n=== API Integration ===")
    api_tool = ExampleAPITool()
    posts = api_tool.get_posts()
    if posts.success:
        print(f"Retrieved {len(posts.data)} sample posts from API")
    else:
        print("API call failed:", posts.error)


if __name__ == "__main__":
    main()