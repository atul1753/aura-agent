# AURA: Adaptive Unified Reasoning Agent

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

A modular, extensible AI agent framework for orchestrating skills, tools, and reasoning capabilities. AURA enables complex multi-step task execution through intelligent planning, shared context management, and comprehensive evaluation.

## Problem Statement

Modern AI applications require sophisticated orchestration of multiple capabilities to solve complex, multi-step problems. However, existing agent frameworks often suffer from:

- **Tight Coupling**: Skills and tools are tightly integrated, making extension difficult
- **Limited Planning**: Simple rule-based approaches lack sophisticated reasoning
- **Poor Observability**: Limited insight into execution flow and decision-making
- **Evaluation Gaps**: Lack of systematic performance measurement and improvement tracking
- **Context Management**: Inadequate handling of shared state across execution steps

AURA addresses these challenges by providing a modular architecture that separates planning, execution, and evaluation concerns while maintaining comprehensive observability and extensibility.

## System Architecture

AURA follows a clean, layered architecture that promotes separation of concerns and extensibility:

```
┌─────────────────────────────────────────────────────────────┐
│                    User Interface                           │
│  ┌─────────────────────────────────────────────────────┐    │
│  │                 Agent Orchestrator                  │    │
│  │  ┌─────────────┬─────────────┬─────────────────┐   │    │
│  │  │   Router    │   Planner   │    Executor      │   │    │
│  │  └─────────────┴─────────────┴─────────────────┘   │    │
│  └─────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
                                │
┌─────────────────────────────────────────────────────────────┐
│                    Skills & Tools Layer                     │
│  ┌─────────────┬─────────────┬─────────────┬──────────┐    │
│  │  Financial  │   Data      │  Document   │   API     │    │
│  │  Skills     │   Skills    │  Skills     │  Tools    │    │
│  └─────────────┴─────────────┴─────────────┴──────────┘    │
└─────────────────────────────────────────────────────────────┘
                                │
┌─────────────────────────────────────────────────────────────┐
│                 Evaluation & Memory Layer                   │
│  ┌─────────────┬─────────────────────────────────────┐     │
│  │   Memory    │          Evaluation                │     │
│  │  Storage    │    Framework & Metrics             │     │
│  └─────────────┴─────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

### Core Components

#### Agent (`aura/core/agent.py`)
The central orchestrator that coordinates all components:
- **Task Processing**: Accepts natural language queries and context
- **Component Integration**: Routes tasks through planning and execution
- **Result Aggregation**: Collects and returns comprehensive results
- **Error Handling**: Graceful failure management with detailed error reporting

#### Planner (`aura/core/planner.py`)
Intelligent planning engines for task decomposition:
- **SimplePlanner**: Direct execution for single-step tasks
- **LLMPlanner**: Multi-step reasoning using mock LLM logic for complex workflows
- **Plan Generation**: Creates structured execution plans with reasoning
- **Skill Selection**: Matches available capabilities to task requirements

#### Executor (`aura/core/executor.py`)
Robust execution engine with comprehensive tracing:
- **Step Execution**: Sequential execution with error recovery
- **Context Management**: Shared state accumulation across steps
- **Execution Tracing**: Complete audit trail with context snapshots
- **Result Aggregation**: Structured result collection and validation

#### Router (`aura/core/router.py`)
Task classification and routing:
- **Rule-Based Routing**: Pattern matching for task categorization
- **Context Awareness**: Considers input context for routing decisions
- **Extensibility**: Pluggable routing strategies

#### Memory (`aura/core/memory.py`)
Persistent storage and retrieval:
- **Task History**: Execution tracking and result caching
- **Context Storage**: Intermediate state preservation
- **Performance Data**: Metrics collection for evaluation

### Skills Framework

AURA's skill system provides a standardized interface for capabilities:

#### BaseSkill (`aura/skills/base/base_skill.py`)
Abstract foundation for all skills:
- **Parameter Validation**: Schema-based input validation
- **Execution Contract**: Standardized execute() method
- **Result Format**: Consistent SkillResult structure
- **Metadata**: Name, description, and parameter specifications

#### Built-in Skills

**Financial Skills** (`aura/skills/pnl_calculation/`)
- **PnL Calculation**: Profit/loss analysis with currency support
- **Validation**: Revenue/cost data validation and error handling

**Data Skills** (`aura/skills/reconciliation/`)
- **Reconciliation**: Dataset comparison with discrepancy detection
- **Matching Logic**: Configurable key-based matching algorithms

**Content Skills** (`aura/skills/report_generation/`)
- **Report Generation**: Multi-format output (text, JSON, HTML)
- **Templating**: Structured report creation with metadata

**Retrieval Skills** (`aura/skills/document_retrieval/`)
- **Document Search**: MCP-simulated document retrieval
- **Relevance Scoring**: Query-based result ranking

## Design Decisions

### Modular Architecture
**Decision**: Strict separation of planning, execution, and evaluation concerns
**Rationale**: Enables independent development, testing, and optimization of each component
**Benefits**: Easier maintenance, better testability, and cleaner interfaces

### Abstract Base Classes
**Decision**: Comprehensive ABCs for all major components
**Rationale**: Ensures consistent interfaces while allowing implementation flexibility
**Benefits**: Type safety, IDE support, and clear extension points

### Context Accumulation
**Decision**: Shared context that accumulates across execution steps
**Rationale**: Enables complex workflows where later steps depend on earlier results
**Benefits**: Supports sophisticated multi-step reasoning and data flow

### Mock LLM Implementation
**Decision**: Rule-based planning instead of external LLM dependency
**Rationale**: Enables local execution, deterministic testing, and clear reasoning
**Benefits**: No API costs, predictable behavior, and transparent decision-making

### Comprehensive Tracing
**Decision**: Detailed execution traces with context snapshots
**Rationale**: Critical for debugging, optimization, and user understanding
**Benefits**: Full observability, performance analysis, and issue diagnosis

### Evaluation-First Design
**Decision**: Built-in evaluation framework from project inception
**Rationale**: Enables systematic performance measurement and improvement
**Benefits**: Data-driven development, quantifiable progress, and quality assurance

## Installation

### Prerequisites
- Python 3.8+
- pip package manager

### Setup
```bash
# Clone the repository
git clone https://github.com/your-org/aura-agent.git
cd aura-agent

# Install dependencies
pip install -r requirements.txt

# Run basic validation
python -c "import aura; print('AURA installed successfully')"
```

## Example Usage

### Basic Agent Usage

```python
from aura import Agent
from aura.core import LLMPlanner

# Create agent with advanced planning
agent = Agent(planner=LLMPlanner())

# Process a complex financial analysis task
result = agent.process_task(
    "Analyze financial performance and generate a report",
    {
        "revenues": [100000, 150000, 120000],
        "costs": [70000, 80000, 75000]
    }
)

print(f"Success: {result['success']}")
print(f"Plan steps: {len(result['result'].steps)}")
```

### Custom Skill Development

```python
from aura.skills.base import BaseSkill, SkillResult

class CustomAnalysisSkill(BaseSkill):
    def __init__(self):
        super().__init__(
            name="custom_analysis",
            description="Perform custom data analysis"
        )
        self.parameters = {
            "data": {"type": "list", "required": True},
            "method": {"type": "string", "required": False}
        }

    def execute(self, parameters, context):
        data = parameters["data"]
        method = parameters.get("method", "default")

        # Custom analysis logic
        result = perform_analysis(data, method)

        return SkillResult(
            success=True,
            data={"analysis_result": result},
            message="Analysis completed successfully"
        )

# Register with agent
agent = Agent(available_skills=[CustomAnalysisSkill()])
```

### Command-Line Examples

```bash
# Financial analysis example
python examples/financial_analysis_example.py "Calculate PnL and generate report"

# Basic functionality demonstration
python examples/basic_example.py

# Run evaluation suite
python evaluation/evaluate.py --output results.json
```

### Advanced Execution Tracing

```python
result = agent.process_task("Complex multi-step analysis")

# Access execution trace
if result.get('trace'):
    trace = result['trace']
    print(f"Executed {len(trace.steps)} steps")

    for i, step in enumerate(trace.steps, 1):
        print(f"Step {i}: {step.step.action} - {'✓' if step.success else '✗'}")
        if step.result and hasattr(step.result, 'data'):
            print(f"  Result: {step.result.data}")
```

## Evaluation Results

AURA includes a comprehensive evaluation framework that measures performance across multiple dimensions. Recent evaluation results demonstrate strong performance:

### Performance Metrics (LLMPlanner)

```
Evaluation Results (Dataset: 10 queries)
=========================================
Total Queries: 10
Successful Queries: 10
Failed Queries: 0
Success Rate: 100.00%
Average Skill Accuracy: 83.33%
Average Execution Time: 0.000s

Skill Accuracy Distribution:
  calculate_pnl: 100.00%
  generate_report: 70.83%
  reconcile_data: 83.33%
  retrieve_documents: 75.00%
```

### Key Findings

- **Perfect Success Rate**: All queries execute successfully with proper error handling
- **High Skill Accuracy**: 83.33% average accuracy in skill selection
- **Fast Execution**: Sub-millisecond execution times for local processing
- **Consistent Performance**: Strong performance across different skill types

### Evaluation Framework Features

- **Comprehensive Metrics**: Success rate, skill accuracy, execution time
- **Skill-wise Analysis**: Performance breakdown by individual capabilities
- **Result Persistence**: JSON export for analysis and comparison
- **Multiple Planners**: Compare LLMPlanner vs SimplePlanner performance

### Running Evaluations

```bash
# Standard evaluation
python evaluation/evaluate.py

# Compare planners
python evaluation/evaluate.py --planner simple

# Custom evaluation
python evaluation/evaluate.py --dataset custom.json --output analysis.json
```

## Future Work

### Short-term (3-6 months)
- **Real LLM Integration**: Replace mock logic with actual LLM APIs (OpenAI, Anthropic)
- **Enhanced Skills**: Add more domain-specific skills (healthcare, legal, scientific)
- **Performance Optimization**: Parallel execution, caching, and memory optimization
- **Web Interface**: Browser-based UI for interactive task execution

### Medium-term (6-12 months)
- **Multi-agent Coordination**: Support for multiple agents working together
- **Persistent Memory**: Long-term memory with vector databases
- **Plugin Ecosystem**: Third-party skill and tool marketplace
- **Cloud Deployment**: Containerized deployment with orchestration

### Long-term (1-2 years)
- **Self-Improvement**: Agents that learn from evaluation results
- **Cross-domain Reasoning**: Transfer learning across different domains
- **Human-AI Collaboration**: Advanced interaction patterns and feedback loops
- **Enterprise Integration**: Native support for enterprise systems and APIs

### Research Directions
- **Advanced Planning**: Hierarchical planning and goal decomposition
- **Uncertainty Handling**: Probabilistic reasoning and confidence scoring
- **Ethical AI**: Bias detection, fairness evaluation, and safety constraints
- **Scalability**: Distributed execution and resource optimization

## Contributing

We welcome contributions to AURA! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Setup
```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
python -m pytest

# Run evaluation
python evaluation/evaluate.py

# Format code
black aura/ evaluation/ examples/
```

### Code Quality
- **Type Hints**: Full type annotation coverage
- **Documentation**: Comprehensive docstrings and examples
- **Testing**: Unit tests for all components
- **Linting**: Automated code quality checks

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Citation

If you use AURA in your research or applications, please cite:

```bibtex
@software{aura_agent,
  title = {AURA: Adaptive Unified Reasoning Agent},
  author = {Your Organization},
  year = {2024},
  url = {https://github.com/your-org/aura-agent}
}
```

## Acknowledgments

- Built with inspiration from modern agent frameworks and research in autonomous systems
- Special thanks to the open-source community for foundational libraries and tools
- Evaluation framework design influenced by best practices in ML evaluation and benchmarking