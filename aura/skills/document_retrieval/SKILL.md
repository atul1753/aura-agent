# Document Retrieval Skill

## Overview
The Document Retrieval skill simulates MCP (Model Context Protocol) functionality by providing document search and retrieval capabilities. It searches through a mock knowledge base to find relevant documents based on user queries.

## Usage
This skill is designed to be easily replaceable with real MCP implementations. It provides contextual information retrieval for the AURA agent, enabling knowledge-augmented responses and task execution.

## Input Schema
```json
{
  "query": {
    "type": "string",
    "required": true,
    "description": "Search query to find relevant documents"
  },
  "limit": {
    "type": "integer",
    "required": false,
    "default": 5,
    "description": "Maximum number of documents to return (1-10)"
  }
}
```

## Output Schema
```json
{
  "success": true,
  "data": {
    "query": "agent architecture",
    "total_found": 2,
    "documents": [
      {
        "id": "doc_001",
        "title": "AURA Agent Architecture",
        "content": "AURA is an Adaptive Unified Reasoning Agent system...",
        "metadata": {
          "category": "architecture",
          "tags": ["agent", "system", "modular"]
        }
      }
    ],
    "limit": 5
  },
  "message": "Found 2 relevant documents for query: 'agent architecture'"
}
```

## MCP Simulation
This skill is designed to simulate MCP tool calling:

- **Tool Name**: `document_retrieval`
- **Description**: Retrieves relevant documents from knowledge base
- **Input**: Query string and optional limit
- **Output**: Structured document results

## Mock Dataset
The skill includes a built-in mock dataset with documents about:
- AURA Agent Architecture
- Skill Framework Overview
- Financial Analysis Tools
- API Integration Guide
- Memory Management

## Search Algorithm
- **Relevance Scoring**: Combines exact matches, keyword matches, and tag matching
- **Ranking**: Results sorted by relevance score
- **Content Search**: Searches both title and content fields
- **Metadata Filtering**: Considers category and tags for better matching

## Example
```python
from aura.skills.document_retrieval import DocumentRetrievalSkill

skill = DocumentRetrievalSkill()
result = skill.execute({
    "query": "skill framework",
    "limit": 3
}, {})

for doc in result.data["documents"]:
    print(f"Title: {doc['title']}")
    print(f"Content: {doc['content'][:100]}...")
    print("---")
```

## Integration with Executor
This skill integrates seamlessly with the AURA executor:

```python
# Register the skill
executor.register_handler("retrieve_documents", skill.execute)

# Use in agent tasks
result = agent.process_task("Find information about skills", {
    "action": "retrieve_documents",
    "query": "skill framework"
})
```

## Future MCP Integration
To replace with real MCP:
1. Update the `execute` method to call actual MCP tools
2. Maintain the same input/output interface
3. Replace mock dataset with real document sources
4. Update search algorithm to use MCP's retrieval capabilities

## Error Handling
- Validates required query parameter
- Handles search errors gracefully
- Returns empty results for no matches
- Provides detailed error messages for failures