"""Report Generation skill implementation."""

from typing import Dict, Any, List
import json
from datetime import datetime
from ..base import BaseSkill, SkillResult


class ReportGenerationSkill(BaseSkill):
    """Skill for generating reports from data."""

    def __init__(self):
        super().__init__(
            name="generate_report",
            description="Generates formatted reports from structured data"
        )
        self.parameters = {
            "data": {
                "type": "dict",
                "required": True,
                "description": "Data to include in the report"
            },
            "report_type": {
                "type": "string",
                "required": False,
                "default": "summary",
                "description": "Type of report (summary, detailed, financial)"
            },
            "format": {
                "type": "string",
                "required": False,
                "default": "text",
                "description": "Output format (text, json, html)"
            },
            "title": {
                "type": "string",
                "required": False,
                "default": "Report",
                "description": "Title for the report"
            },
            "include_timestamp": {
                "type": "boolean",
                "required": False,
                "default": True,
                "description": "Whether to include generation timestamp"
            }
        }

    def execute(self, parameters: Dict[str, Any], context: Dict[str, Any]) -> SkillResult:
        """Execute report generation."""
        errors = self.validate_parameters(parameters)
        if errors:
            return SkillResult(success=False, message="; ".join(errors))

        try:
            data = parameters["data"]
            report_type = parameters.get("report_type", "summary")
            format_type = parameters.get("format", "text")
            title = parameters.get("title", "Report")
            include_timestamp = parameters.get("include_timestamp", True)

            if not isinstance(data, dict):
                return SkillResult(
                    success=False,
                    message="Data must be a dictionary"
                )

            # Generate report based on type
            if report_type == "summary":
                report_content = self._generate_summary_report(data, title, include_timestamp)
            elif report_type == "detailed":
                report_content = self._generate_detailed_report(data, title, include_timestamp)
            elif report_type == "financial":
                report_content = self._generate_financial_report(data, title, include_timestamp)
            else:
                return SkillResult(
                    success=False,
                    message=f"Unknown report type: {report_type}"
                )

            # Format the report
            if format_type == "json":
                formatted_report = self._format_as_json(report_content)
            elif format_type == "html":
                formatted_report = self._format_as_html(report_content)
            else:  # text
                formatted_report = self._format_as_text(report_content)

            result_data = {
                "report_content": report_content,
                "formatted_report": formatted_report,
                "format": format_type,
                "report_type": report_type,
                "title": title
            }

            return SkillResult(
                success=True,
                data=result_data,
                message=f"Report generated successfully in {format_type} format"
            )

        except Exception as e:
            return SkillResult(
                success=False,
                message=f"Error generating report: {str(e)}"
            )

    def _generate_summary_report(self, data: Dict[str, Any], title: str, include_timestamp: bool) -> Dict[str, Any]:
        """Generate a summary report."""
        summary = {
            "title": title,
            "summary": {},
            "key_metrics": []
        }

        if include_timestamp:
            summary["generated_at"] = datetime.now().isoformat()

        # Extract summary information
        for key, value in data.items():
            if isinstance(value, (int, float)):
                summary["key_metrics"].append({"metric": key, "value": value})
            elif isinstance(value, list):
                summary["summary"][key] = f"Count: {len(value)}"
            elif isinstance(value, dict):
                summary["summary"][key] = f"Fields: {len(value)}"
            else:
                summary["summary"][key] = str(value)

        return summary

    def _generate_detailed_report(self, data: Dict[str, Any], title: str, include_timestamp: bool) -> Dict[str, Any]:
        """Generate a detailed report."""
        detailed = {
            "title": title,
            "sections": [],
            "metadata": {}
        }

        if include_timestamp:
            detailed["generated_at"] = datetime.now().isoformat()

        # Create sections for each data item
        for key, value in data.items():
            section = {
                "section_title": key.replace("_", " ").title(),
                "content": value,
                "type": type(value).__name__
            }
            detailed["sections"].append(section)

        return detailed

    def _generate_financial_report(self, data: Dict[str, Any], title: str, include_timestamp: bool) -> Dict[str, Any]:
        """Generate a financial report."""
        financial = {
            "title": title,
            "financial_summary": {},
            "period": "Current Period"
        }

        if include_timestamp:
            financial["generated_at"] = datetime.now().isoformat()

        # Look for financial indicators
        for key, value in data.items():
            if any(term in key.lower() for term in ["revenue", "income", "sales"]):
                financial["financial_summary"]["revenue"] = value
            elif any(term in key.lower() for term in ["cost", "expense"]):
                financial["financial_summary"]["costs"] = value
            elif any(term in key.lower() for term in ["profit", "pnl", "earnings"]):
                financial["financial_summary"]["profit"] = value

        return financial

    def _format_as_text(self, report_content: Dict[str, Any]) -> str:
        """Format report as plain text."""
        lines = []
        lines.append(f"= {report_content.get('title', 'Report')} =")
        lines.append("")

        if "generated_at" in report_content:
            lines.append(f"Generated: {report_content['generated_at']}")
            lines.append("")

        if "summary" in report_content:
            lines.append("Summary:")
            for key, value in report_content["summary"].items():
                lines.append(f"  {key}: {value}")
            lines.append("")

        if "key_metrics" in report_content:
            lines.append("Key Metrics:")
            for metric in report_content["key_metrics"]:
                lines.append(f"  {metric['metric']}: {metric['value']}")
            lines.append("")

        if "sections" in report_content:
            for section in report_content["sections"]:
                lines.append(f"{section['section_title']}:")
                lines.append(f"  {section['content']}")
                lines.append("")

        return "\n".join(lines)

    def _format_as_json(self, report_content: Dict[str, Any]) -> str:
        """Format report as JSON."""
        return json.dumps(report_content, indent=2, default=str)

    def _format_as_html(self, report_content: Dict[str, Any]) -> str:
        """Format report as HTML."""
        html = [f"<html><head><title>{report_content.get('title', 'Report')}</title></head><body>"]
        html.append(f"<h1>{report_content.get('title', 'Report')}</h1>")

        if "generated_at" in report_content:
            html.append(f"<p><em>Generated: {report_content['generated_at']}</em></p>")

        if "summary" in report_content:
            html.append("<h2>Summary</h2><ul>")
            for key, value in report_content["summary"].items():
                html.append(f"<li><strong>{key}:</strong> {value}</li>")
            html.append("</ul>")

        if "key_metrics" in report_content:
            html.append("<h2>Key Metrics</h2><ul>")
            for metric in report_content["key_metrics"]:
                html.append(f"<li><strong>{metric['metric']}:</strong> {metric['value']}</li>")
            html.append("</ul>")

        html.append("</body></html>")
        return "\n".join(html)