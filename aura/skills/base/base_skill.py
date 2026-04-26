"""Base skill class for AURA skills system."""

from typing import Dict, Any, List, Optional
from abc import ABC, abstractmethod


class SkillResult:
    """Result returned by a skill execution."""

    def __init__(self, success: bool, data: Any = None, message: str = ""):
        self.success = success
        self.data = data
        self.message = message


class BaseSkill(ABC):
    """Abstract base class for all skills."""

    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.parameters: Dict[str, Dict[str, Any]] = {}

    @abstractmethod
    def execute(self, parameters: Dict[str, Any], context: Dict[str, Any]) -> SkillResult:
        """Execute the skill with given parameters."""
        pass

    def get_parameters_schema(self) -> Dict[str, Dict[str, Any]]:
        """Get the parameter schema for this skill."""
        return self.parameters

    def validate_parameters(self, parameters: Dict[str, Any]) -> List[str]:
        """Validate parameters against schema. Returns list of errors."""
        errors = []
        for param_name, param_info in self.parameters.items():
            if param_info.get("required", False) and param_name not in parameters:
                errors.append(f"Required parameter '{param_name}' is missing")
            # Add more validation logic as needed
        return errors

    def __str__(self) -> str:
        return f"{self.name}: {self.description}"