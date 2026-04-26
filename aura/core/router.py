"""Router module for AURA agent system."""

from typing import Dict, Any, List, Optional, Callable
from abc import ABC, abstractmethod


class Route:
    """Represents a routing decision."""

    def __init__(self, target: str, confidence: float, reasoning: str):
        self.target = target
        self.confidence = confidence
        self.reasoning = reasoning


class Router(ABC):
    """Abstract base class for routing systems."""

    @abstractmethod
    def route(self, task: str, context: Dict[str, Any]) -> Route:
        """Route a task to the appropriate handler."""
        pass


class RuleBasedRouter(Router):
    """Simple rule-based router."""

    def __init__(self):
        self.rules: List[Dict[str, Any]] = []

    def add_rule(self, condition: Callable[[str, Dict[str, Any]], bool],
                 target: str, priority: int = 0) -> None:
        """Add a routing rule."""
        self.rules.append({
            "condition": condition,
            "target": target,
            "priority": priority
        })
        # Sort by priority (higher first)
        self.rules.sort(key=lambda x: x["priority"], reverse=True)

    def route(self, task: str, context: Dict[str, Any]) -> Route:
        """Route based on rules."""
        for rule in self.rules:
            if rule["condition"](task, context):
                return Route(
                    target=rule["target"],
                    confidence=1.0,
                    reasoning=f"Matched rule for {rule['target']}"
                )

        # Default fallback
        return Route(
            target="default",
            confidence=0.0,
            reasoning="No matching rule found"
        )