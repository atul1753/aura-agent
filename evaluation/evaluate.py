#!/usr/bin/env python3
"""CLI script for running AURA evaluation."""

import argparse
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from evaluation.evaluator import AURAEvaluator


def main():
    """Main function for CLI evaluation."""
    parser = argparse.ArgumentParser(
        description="Evaluate AURA agent system performance",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python evaluate.py                          # Run evaluation with default settings
  python evaluate.py --planner simple         # Use SimplePlanner instead of LLMPlanner
  python evaluate.py --output results.json    # Save results to custom file
  python evaluate.py --dataset custom.json    # Use custom dataset
        """
    )

    parser.add_argument(
        '--dataset',
        type=str,
        default='evaluation/dataset.json',
        help='Path to evaluation dataset JSON file (default: evaluation/dataset.json)'
    )

    parser.add_argument(
        '--planner',
        type=str,
        choices=['llm', 'simple'],
        default='llm',
        help='Type of planner to use for evaluation (default: llm)'
    )

    parser.add_argument(
        '--output',
        type=str,
        default='evaluation_results.json',
        help='Path to save evaluation results (default: evaluation_results.json)'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose output during evaluation'
    )

    args = parser.parse_args()

    # Validate dataset path
    dataset_path = Path(args.dataset)
    if not dataset_path.exists():
        print(f"Error: Dataset file not found: {dataset_path}")
        sys.exit(1)

    print("AURA Evaluation Framework")
    print("=" * 40)
    print(f"Dataset: {dataset_path}")
    print(f"Planner: {args.planner}")
    print(f"Output: {args.output}")
    print()

    try:
        # Create evaluator
        evaluator = AURAEvaluator(
            dataset_path=str(dataset_path),
            planner_type=args.planner
        )

        # Run evaluation
        metrics = evaluator.run_evaluation()

        # Save results
        evaluator.save_results(args.output)

        print(f"\nEvaluation completed successfully!")
        print(f"Results saved to: {args.output}")

        # Exit with success/failure code based on performance
        if metrics.success_rate >= 0.8 and metrics.average_skill_accuracy >= 0.7:
            print("✓ Evaluation passed quality thresholds")
            sys.exit(0)
        else:
            print("✗ Evaluation failed to meet quality thresholds")
            sys.exit(1)

    except Exception as e:
        print(f"Error during evaluation: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()