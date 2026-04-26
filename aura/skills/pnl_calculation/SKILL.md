# PnL Calculation Skill

## Overview
The PnL (Profit and Loss) Calculation skill computes profit and loss by comparing total revenues against total costs.

## Usage
This skill is useful for financial analysis, business reporting, and performance evaluation.

## Input Schema
```json
{
  "revenues": {
    "type": "list",
    "required": true,
    "description": "List of revenue amounts (numbers)"
  },
  "costs": {
    "type": "list",
    "required": true,
    "description": "List of cost amounts (numbers)"
  },
  "currency": {
    "type": "string",
    "required": false,
    "default": "USD",
    "description": "Currency code for the amounts"
  }
}
```

## Output Schema
```json
{
  "success": true,
  "data": {
    "total_revenue": 1500.00,
    "total_cost": 1200.00,
    "pnl": 300.00,
    "currency": "USD",
    "is_profit": true,
    "margin_percentage": 20.0
  },
  "message": "PnL calculated successfully: 300.0 USD"
}
```

## Example
```python
from aura.skills.pnl_calculation import PnLCalculationSkill

skill = PnLCalculationSkill()
result = skill.execute({
    "revenues": [1000, 500],
    "costs": [800, 400]
}, {})
print(result.data)  # {'total_revenue': 1500.0, 'total_cost': 1200.0, 'pnl': 300.0, ...}
```

## Error Handling
- Returns validation errors if required parameters are missing
- Returns calculation errors if inputs cannot be converted to numbers
- Handles empty lists gracefully (returns 0)