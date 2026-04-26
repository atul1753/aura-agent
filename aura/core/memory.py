"""Memory module for AURA agent system."""

from typing import Any, Dict, List, Optional
from abc import ABC, abstractmethod
import json
from datetime import datetime


class MemoryEntry:
    """Represents a single memory entry."""

    def __init__(self, content: Any, metadata: Optional[Dict[str, Any]] = None):
        self.content = content
        self.metadata = metadata or {}
        self.timestamp = datetime.now()
        self.id = f"{self.timestamp.isoformat()}_{hash(str(content))}"

    def to_dict(self) -> Dict[str, Any]:
        """Convert memory entry to dictionary."""
        return {
            "id": self.id,
            "content": self.content,
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MemoryEntry":
        """Create memory entry from dictionary."""
        entry = cls(data["content"], data["metadata"])
        entry.timestamp = datetime.fromisoformat(data["timestamp"])
        entry.id = data["id"]
        return entry


class Memory(ABC):
    """Abstract base class for memory systems."""

    @abstractmethod
    def store(self, content: Any, metadata: Optional[Dict[str, Any]] = None) -> str:
        """Store content in memory and return entry ID."""
        pass

    @abstractmethod
    def retrieve(self, query: str, limit: int = 10) -> List[MemoryEntry]:
        """Retrieve relevant memories based on query."""
        pass

    @abstractmethod
    def get(self, entry_id: str) -> Optional[MemoryEntry]:
        """Get a specific memory entry by ID."""
        pass

    @abstractmethod
    def clear(self) -> None:
        """Clear all memories."""
        pass


class InMemoryStorage(Memory):
    """Simple in-memory storage implementation."""

    def __init__(self):
        self.entries: Dict[str, MemoryEntry] = {}

    def store(self, content: Any, metadata: Optional[Dict[str, Any]] = None) -> str:
        """Store content in memory."""
        entry = MemoryEntry(content, metadata)
        self.entries[entry.id] = entry
        return entry.id

    def retrieve(self, query: str, limit: int = 10) -> List[MemoryEntry]:
        """Retrieve memories containing the query string."""
        matching = [
            entry for entry in self.entries.values()
            if query.lower() in str(entry.content).lower()
        ]
        return sorted(matching, key=lambda x: x.timestamp, reverse=True)[:limit]

    def get(self, entry_id: str) -> Optional[MemoryEntry]:
        """Get memory entry by ID."""
        return self.entries.get(entry_id)

    def clear(self) -> None:
        """Clear all memories."""
        self.entries.clear()