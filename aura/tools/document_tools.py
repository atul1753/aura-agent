"""Document retrieval tools for AURA agent system."""

import os
from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod
import json


class Document:
    """Represents a document with metadata."""

    def __init__(self, content: str, metadata: Optional[Dict[str, Any]] = None, doc_id: Optional[str] = None):
        self.content = content
        self.metadata = metadata or {}
        self.doc_id = doc_id or f"doc_{hash(content)}"

    def to_dict(self) -> Dict[str, Any]:
        """Convert document to dictionary."""
        return {
            "doc_id": self.doc_id,
            "content": self.content,
            "metadata": self.metadata
        }


class RetrievalResult:
    """Result of a document retrieval operation."""

    def __init__(self, success: bool, documents: List[Document] = None, error: str = ""):
        self.success = success
        self.documents = documents or []
        self.error = error


class DocumentRetrievalTool(ABC):
    """Abstract base class for document retrieval tools."""

    @abstractmethod
    def store_document(self, document: Document) -> bool:
        """Store a document in the retrieval system."""
        pass

    @abstractmethod
    def retrieve_documents(self, query: str, limit: int = 10) -> RetrievalResult:
        """Retrieve relevant documents based on query."""
        pass

    @abstractmethod
    def delete_document(self, doc_id: str) -> bool:
        """Delete a document by ID."""
        pass


class InMemoryDocumentStore(DocumentRetrievalTool):
    """Simple in-memory document storage and retrieval."""

    def __init__(self):
        self.documents: Dict[str, Document] = {}

    def store_document(self, document: Document) -> bool:
        """Store document in memory."""
        self.documents[document.doc_id] = document
        return True

    def retrieve_documents(self, query: str, limit: int = 10) -> RetrievalResult:
        """Retrieve documents containing the query string."""
        matching_docs = [
            doc for doc in self.documents.values()
            if query.lower() in doc.content.lower()
        ]

        # Sort by relevance (simple: content length as proxy)
        matching_docs.sort(key=lambda x: len(x.content), reverse=True)

        return RetrievalResult(success=True, documents=matching_docs[:limit])

    def delete_document(self, doc_id: str) -> bool:
        """Delete document by ID."""
        if doc_id in self.documents:
            del self.documents[doc_id]
            return True
        return False


class FileBasedDocumentStore(DocumentRetrievalTool):
    """File-based document storage."""

    def __init__(self, storage_dir: str = "documents"):
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)

    def _get_file_path(self, doc_id: str) -> str:
        """Get file path for document."""
        return os.path.join(self.storage_dir, f"{doc_id}.json")

    def store_document(self, document: Document) -> bool:
        """Store document to file."""
        try:
            file_path = self._get_file_path(document.doc_id)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(document.to_dict(), f, indent=2, ensure_ascii=False)
            return True
        except Exception:
            return False

    def retrieve_documents(self, query: str, limit: int = 10) -> RetrievalResult:
        """Retrieve documents from files."""
        matching_docs = []

        try:
            for filename in os.listdir(self.storage_dir):
                if filename.endswith('.json'):
                    file_path = os.path.join(self.storage_dir, filename)
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        doc = Document(
                            content=data["content"],
                            metadata=data["metadata"],
                            doc_id=data["doc_id"]
                        )
                        if query.lower() in doc.content.lower():
                            matching_docs.append(doc)
        except Exception as e:
            return RetrievalResult(success=False, error=str(e))

        # Sort by relevance
        matching_docs.sort(key=lambda x: len(x.content), reverse=True)

        return RetrievalResult(success=True, documents=matching_docs[:limit])

    def delete_document(self, doc_id: str) -> bool:
        """Delete document file."""
        try:
            file_path = self._get_file_path(doc_id)
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception:
            return False