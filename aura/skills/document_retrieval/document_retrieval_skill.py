"""Document Retrieval skill implementation - simulates MCP."""

from typing import Dict, Any, List
from ..base import BaseSkill, SkillResult


class MockDocumentStore:
    """Mock document store with sample documents for simulation."""

    def __init__(self):
        self.documents = [
            {
                "id": "doc_001",
                "title": "AURA Agent Architecture",
                "content": "AURA is an Adaptive Unified Reasoning Agent system built with modular components including core modules, skills system, and tools layer. The architecture supports clean separation of concerns and production-quality code.",
                "metadata": {"category": "architecture", "tags": ["agent", "system", "modular"]}
            },
            {
                "id": "doc_002",
                "title": "Skill Framework Overview",
                "content": "The skills system provides extensible skill classes with base Skill abstract class. Each skill has name, description, and execute method. Skills can be easily added and integrated with the executor.",
                "metadata": {"category": "skills", "tags": ["framework", "skills", "executor"]}
            },
            {
                "id": "doc_003",
                "title": "Financial Analysis Tools",
                "content": "AURA includes financial skills such as PnL calculation, reconciliation, and report generation. These tools help with business intelligence and financial reporting tasks.",
                "metadata": {"category": "finance", "tags": ["pnl", "reconciliation", "reports"]}
            },
            {
                "id": "doc_004",
                "title": "API Integration Guide",
                "content": "The tools layer provides API integration capabilities with REST API tools. These can be used to connect with external services and retrieve data programmatically.",
                "metadata": {"category": "tools", "tags": ["api", "integration", "rest"]}
            },
            {
                "id": "doc_005",
                "title": "Memory Management",
                "content": "AURA's memory system stores and retrieves information using various storage implementations. This enables the agent to maintain context and learn from interactions.",
                "metadata": {"category": "core", "tags": ["memory", "storage", "context"]}
            }
        ]

    def search(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Search documents for relevant content based on query."""
        query_lower = query.lower()
        relevant_docs = []

        for doc in self.documents:
            # Simple relevance scoring based on content and title matches
            score = 0
            content_lower = doc["content"].lower()
            title_lower = doc["title"].lower()

            # Exact phrase match gets highest score
            if query_lower in content_lower:
                score += 10
            if query_lower in title_lower:
                score += 5

            # Keyword matches
            query_words = query_lower.split()
            for word in query_words:
                if word in content_lower:
                    score += 2
                if word in title_lower:
                    score += 1

            # Tag matches
            if "tags" in doc["metadata"]:
                for tag in doc["metadata"]["tags"]:
                    if tag.lower() in query_lower:
                        score += 3

            if score > 0:
                relevant_docs.append({
                    "document": doc,
                    "relevance_score": score
                })

        # Sort by relevance score and return top results
        relevant_docs.sort(key=lambda x: x["relevance_score"], reverse=True)
        return [item["document"] for item in relevant_docs[:limit]]


class DocumentRetrievalSkill(BaseSkill):
    """Skill for retrieving relevant documents - simulates MCP document retrieval."""

    def __init__(self):
        super().__init__(
            name="retrieve_documents",
            description="Retrieves relevant documents from a knowledge base based on query - simulates MCP functionality"
        )
        self.parameters = {
            "query": {
                "type": "string",
                "required": True,
                "description": "Search query to find relevant documents"
            },
            "limit": {
                "type": "integer",
                "required": False,
                "default": 5,
                "description": "Maximum number of documents to return"
            }
        }
        # Initialize mock document store
        self.document_store = MockDocumentStore()

    def execute(self, parameters: Dict[str, Any], context: Dict[str, Any]) -> SkillResult:
        """Execute document retrieval."""
        errors = self.validate_parameters(parameters)
        if errors:
            return SkillResult(success=False, message="; ".join(errors))

        try:
            query = parameters["query"]
            limit = parameters.get("limit", 5)

            # Search for relevant documents
            relevant_documents = self.document_store.search(query, limit)

            result_data = {
                "query": query,
                "total_found": len(relevant_documents),
                "documents": relevant_documents,
                "limit": limit
            }

            message = f"Found {len(relevant_documents)} relevant documents for query: '{query}'"

            return SkillResult(
                success=True,
                data=result_data,
                message=message
            )

        except Exception as e:
            return SkillResult(
                success=False,
                message=f"Error retrieving documents: {str(e)}"
            )