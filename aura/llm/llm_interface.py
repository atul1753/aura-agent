"""LLM interface for AURA agent system."""

from typing import Dict, Any, List, Optional
from abc import ABC, abstractmethod


class LLMResponse:
    """Response from LLM."""

    def __init__(self, text: str, metadata: Optional[Dict[str, Any]] = None):
        self.text = text
        self.metadata = metadata or {}


class LLMInterface(ABC):
    """Abstract interface for LLM interactions."""

    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> LLMResponse:
        """Generate text from prompt."""
        pass

    @abstractmethod
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> LLMResponse:
        """Chat with context."""
        pass


class MockLLM(LLMInterface):
    """Mock LLM for testing."""

    def generate(self, prompt: str, **kwargs) -> LLMResponse:
        """Mock text generation."""
        return LLMResponse(
            text=f"Mock response to: {prompt[:50]}...",
            metadata={"model": "mock", "tokens": len(prompt.split())}
        )

    def chat(self, messages: List[Dict[str, str]], **kwargs) -> LLMResponse:
        """Mock chat response."""
        last_message = messages[-1]["content"] if messages else ""
        return LLMResponse(
            text=f"Mock chat response to: {last_message[:50]}...",
            metadata={"model": "mock", "message_count": len(messages)}
        )