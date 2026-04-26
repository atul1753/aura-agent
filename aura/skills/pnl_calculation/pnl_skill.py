"""PnL Calculation skill implementation."""

from typing import Dict, Any, List
from ..base import BaseSkill, SkillResult


class PnLCalculationSkill(BaseSkill):
    """Skill for calculating Profit and Loss."""

    def __init__(self):
        super().__init__(
            name="calculate_pnl",
            description="Calculates Profit and Loss from revenue and cost data"
        )
        self.parameters = {
            "revenues": {
                "type": "list",
                "required": True,
                "description": "List of revenue amounts"
            },
            "costs": {
                "type": "list",
                "required": True,
                "description": "List of cost amounts"
            },
            "currency": {
                "type": "string",
                "required": False,
                "default": "USD",
                "description": "Currency for the calculation"
            }
        }

    def execute(self, parameters: Dict[str, Any], context: Dict[str, Any]) -> SkillResult:
        """Execute PnL calculation."""
        errors = self.validate_parameters(parameters)
        if errors:
            return SkillResult(success=False, message="; ".join(errors))

        try:
            revenues = parameters["revenues"]
            costs = parameters["costs"]
            currency = parameters.get("currency", "USD")

            # Validate inputs
            if not isinstance(revenues, list) or not isinstance(costs, list):
                return SkillResult(
                    success=False,
                    message="Revenues and costs must be lists of numbers"
                )

            # Convert to float and sum
            total_revenue = sum(float(r) for r in revenues)
            total_cost = sum(float(c) for c in costs)
            pnl = total_revenue - total_cost

            result_data = {
                "total_revenue": total_revenue,
                "total_cost": total_cost,
                "pnl": pnl,
                "currency": currency,
                "is_profit": pnl > 0,
                "margin_percentage": (pnl / total_revenue * 100) if total_revenue != 0 else 0
            }

            return SkillResult(
                success=True,
                data=result_data,
                message=f"PnL calculated successfully: {pnl} {currency}"
            )

        except (ValueError, TypeError) as e:
            return SkillResult(
                success=False,
                message=f"Error in calculation: {str(e)}"
            )