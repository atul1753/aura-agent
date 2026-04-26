# Reconciliation Skill

## Overview
The Reconciliation skill compares two datasets to identify matches, differences, and discrepancies. It's commonly used for data validation, financial reconciliation, and consistency checking.

## Usage
This skill is essential for:
- Financial statement reconciliation
- Data migration validation
- Inventory reconciliation
- Account balance verification

## Input Schema
```json
{
  "source_data": {
    "type": "list",
    "required": true,
    "description": "Source dataset (list of dictionaries)"
  },
  "target_data": {
    "type": "list",
    "required": true,
    "description": "Target dataset (list of dictionaries)"
  },
  "key_field": {
    "type": "string",
    "required": false,
    "default": "id",
    "description": "Field name to use as reconciliation key"
  },
  "comparison_fields": {
    "type": "list",
    "required": false,
    "default": null,
    "description": "List of fields to compare (if null, compares all fields)"
  }
}
```

## Output Schema
```json
{
  "success": true,
  "data": {
    "total_source": 100,
    "total_target": 95,
    "matched_count": 90,
    "source_only_count": 10,
    "target_only_count": 5,
    "discrepancies_count": 3,
    "reconciliation_rate": 94.74,
    "matched_keys": ["key1", "key2", ...],
    "source_only_keys": ["key91", "key92", ...],
    "target_only_keys": ["key96", "key97", ...],
    "discrepancies": [
      {
        "key": "key1",
        "field": "amount",
        "source_value": 100.00,
        "target_value": 95.00
      }
    ]
  },
  "message": "Reconciliation completed. 90 matches, 3 discrepancies found."
}
```

## Example
```python
from aura.skills.reconciliation import ReconciliationSkill

skill = ReconciliationSkill()
result = skill.execute({
    "source_data": [
        {"id": "A001", "amount": 100.00, "date": "2024-01-01"},
        {"id": "A002", "amount": 200.00, "date": "2024-01-02"}
    ],
    "target_data": [
        {"id": "A001", "amount": 100.00, "date": "2024-01-01"},
        {"id": "A002", "amount": 195.00, "date": "2024-01-02"}
    ]
}, {})
print(f"Matched: {result.data['matched_count']}, Discrepancies: {result.data['discrepancies_count']}")
```

## Error Handling
- Validates that source and target data are lists
- Handles missing key fields gracefully
- Returns detailed error messages for invalid inputs
- Continues processing even with some invalid records