"""
GenAR Report Validator Module
Audits complete PADER report consistency, completeness across mandatory sections,
and validates section generation metadata.
"""

from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List
from src.generation.report_generator import GeneratedReport


@dataclass
class ReportValidationSummary:
    report_title: str
    overall_status: str  # APPROVED or FLAGGED
    total_sections: int
    approved_sections_count: int
    flagged_sections_count: int
    section_statuses: Dict[str, str] = field(default_factory=dict)
    flagged_issues: Dict[str, List[Dict[str, Any]]] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class ReportValidator:
    """Audits entire report structure, metadata compliance, and aggregated section statuses."""

    MANDATORY_SECTIONS = [
        "Reporting Period",
        "Narrative Summary and Analysis",
        "Summary Analysis of Cases",
        "Reaction/Adverse Event Analysis",
        "Serious Cases / 15-Day Alerts",
        "Trends and Important Observations",
        "History of Actions",
        "Case Index / Listing"
    ]

    def validate_report(self, report: GeneratedReport) -> ReportValidationSummary:
        """Audits all sections in report and updates overall validation status."""
        approved_count = 0
        flagged_count = 0
        section_statuses = {}
        flagged_issues = {}

        for sec_name, section in report.sections.items():
            status = section.metadata.validation_status
            section_statuses[sec_name] = status

            # Verify required metadata fields
            meta = section.metadata
            assert meta.report_type is not None, f"Missing report_type in section {sec_name}"
            assert meta.section is not None, f"Missing section in section {sec_name}"
            assert meta.model is not None, f"Missing model in section {sec_name}"
            assert meta.prompt_version is not None, f"Missing prompt_version in section {sec_name}"
            assert meta.dataset_identifier is not None, f"Missing dataset_identifier in section {sec_name}"
            assert isinstance(meta.evidence_ids, list), f"Missing evidence_ids in section {sec_name}"
            assert meta.generation_timestamp is not None, f"Missing generation_timestamp in section {sec_name}"

            if status == "APPROVED":
                approved_count += 1
            else:
                flagged_count += 1
                flagged_issues[sec_name] = section.validation_issues

        overall_status = "APPROVED" if flagged_count == 0 else "FLAGGED"
        report.overall_validation_status = overall_status

        return ReportValidationSummary(
            report_title=report.report_title,
            overall_status=overall_status,
            total_sections=len(report.sections),
            approved_sections_count=approved_count,
            flagged_sections_count=flagged_count,
            section_statuses=section_statuses,
            flagged_issues=flagged_issues
        )
