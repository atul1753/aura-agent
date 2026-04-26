# Report Generation Skill

## Overview
The Report Generation skill creates formatted reports from structured data. It supports multiple report types and output formats for various business and analytical needs.

## Usage
This skill is ideal for:
- Business intelligence reporting
- Financial statement generation
- Data analysis summaries
- Automated report creation

## Input Schema
```json
{
  "data": {
    "type": "dict",
    "required": true,
    "description": "Data to include in the report"
  },
  "report_type": {
    "type": "string",
    "required": false,
    "default": "summary",
    "description": "Type of report (summary, detailed, financial)"
  },
  "format": {
    "type": "string",
    "required": false,
    "default": "text",
    "description": "Output format (text, json, html)"
  },
  "title": {
    "type": "string",
    "required": false,
    "default": "Report",
    "description": "Title for the report"
  },
  "include_timestamp": {
    "type": "boolean",
    "required": false,
    "default": true,
    "description": "Whether to include generation timestamp"
  }
}
```

## Output Schema
```json
{
  "success": true,
  "data": {
    "report_content": {
      "title": "Financial Report",
      "generated_at": "2024-01-15T10:30:00",
      "summary": {
        "total_revenue": "Count: 3",
        "total_cost": "Count: 2"
      },
      "key_metrics": [
        {"metric": "pnl", "value": 300.0}
      ]
    },
    "formatted_report": "= Financial Report =\n\nGenerated: 2024-01-15T10:30:00\n\nSummary:\n  total_revenue: Count: 3\n  total_cost: Count: 2\n\nKey Metrics:\n  pnl: 300.0\n",
    "format": "text",
    "report_type": "summary",
    "title": "Financial Report"
  },
  "message": "Report generated successfully in text format"
}
```

## Report Types

### Summary Report
- Provides high-level overview of data
- Extracts key metrics and counts
- Best for executive summaries

### Detailed Report
- Shows all data in structured sections
- Includes metadata about data types
- Best for comprehensive analysis

### Financial Report
- Focuses on financial indicators
- Identifies revenue, costs, and profit metrics
- Best for financial analysis

## Output Formats

### Text
- Plain text with clear structure
- Easy to read in terminals or logs
- No special formatting required

### JSON
- Structured data format
- Easy to parse programmatically
- Preserves data types

### HTML
- Web-ready formatted output
- Includes basic styling
- Can be displayed in browsers

## Example
```python
from aura.skills.report_generation import ReportGenerationSkill

skill = ReportGenerationSkill()
result = skill.execute({
    "data": {
        "total_revenue": [1000, 1500, 800],
        "total_cost": [700, 600],
        "pnl": 300.0
    },
    "report_type": "financial",
    "format": "html",
    "title": "Monthly Financial Report"
}, {})

print(result.data["formatted_report"])  # HTML formatted report
```

## Error Handling
- Validates that data is a dictionary
- Returns errors for unknown report types
- Handles missing or invalid data gracefully
- Provides detailed error messages