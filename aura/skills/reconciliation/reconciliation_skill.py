"""Reconciliation skill implementation."""

from typing import Dict, Any, List, Set
from ..base import BaseSkill, SkillResult


class ReconciliationSkill(BaseSkill):
    """Skill for reconciling two datasets."""

    def __init__(self):
        super().__init__(
            name="reconcile_data",
            description="Compares two datasets to identify matches, differences, and discrepancies"
        )
        self.parameters = {
            "source_data": {
                "type": "list",
                "required": True,
                "description": "Source dataset for reconciliation"
            },
            "target_data": {
                "type": "list",
                "required": True,
                "description": "Target dataset for reconciliation"
            },
            "key_field": {
                "type": "string",
                "required": False,
                "default": "id",
                "description": "Field name to use as reconciliation key"
            },
            "comparison_fields": {
                "type": "list",
                "required": False,
                "default": None,
                "description": "List of fields to compare (if None, compares all fields)"
            }
        }

    def execute(self, parameters: Dict[str, Any], context: Dict[str, Any]) -> SkillResult:
        """Execute reconciliation."""
        errors = self.validate_parameters(parameters)
        if errors:
            return SkillResult(success=False, message="; ".join(errors))

        try:
            source_data = parameters["source_data"]
            target_data = parameters["target_data"]
            key_field = parameters.get("key_field", "id")
            comparison_fields = parameters.get("comparison_fields")

            if not isinstance(source_data, list) or not isinstance(target_data, list):
                return SkillResult(
                    success=False,
                    message="Source and target data must be lists"
                )

            # Create lookup dictionaries
            source_lookup = {item.get(key_field): item for item in source_data if isinstance(item, dict)}
            target_lookup = {item.get(key_field): item for item in target_data if isinstance(item, dict)}

            # Find matches, source-only, target-only
            source_keys = set(source_lookup.keys())
            target_keys = set(target_lookup.keys())

            matched_keys = source_keys & target_keys
            source_only_keys = source_keys - target_keys
            target_only_keys = target_keys - source_keys

            # Check for discrepancies in matched items
            discrepancies = []
            for key in matched_keys:
                source_item = source_lookup[key]
                target_item = target_lookup[key]

                fields_to_check = comparison_fields if comparison_fields else set(source_item.keys()) | set(target_item.keys())

                for field in fields_to_check:
                    source_value = source_item.get(field)
                    target_value = target_item.get(field)

                    if source_value != target_value:
                        discrepancies.append({
                            "key": key,
                            "field": field,
                            "source_value": source_value,
                            "target_value": target_value
                        })

            result_data = {
                "total_source": len(source_data),
                "total_target": len(target_data),
                "matched_count": len(matched_keys),
                "source_only_count": len(source_only_keys),
                "target_only_count": len(target_only_keys),
                "discrepancies_count": len(discrepancies),
                "reconciliation_rate": len(matched_keys) / max(len(source_data), len(target_data)) * 100 if max(len(source_data), len(target_data)) > 0 else 0,
                "matched_keys": list(matched_keys),
                "source_only_keys": list(source_only_keys),
                "target_only_keys": list(target_only_keys),
                "discrepancies": discrepancies
            }

            return SkillResult(
                success=True,
                data=result_data,
                message=f"Reconciliation completed. {len(matched_keys)} matches, {len(discrepancies)} discrepancies found."
            )

        except Exception as e:
            return SkillResult(
                success=False,
                message=f"Error in reconciliation: {str(e)}"
            )