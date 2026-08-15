"""
GenAR Report Generator Module
Coordinates section-by-section generation across all 8 PADER sections and aggregates
the final validated report.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any

from src.evidence.evidence_builder import AnalysisResults, EvidenceBuilder
from src.evidence.evidence_registry import EvidenceRegistry
from src.evidence.section_packets import SectionPacketBuilder, SectionEvidencePacket
from src.generation.section_generator import SectionGenerator, GeneratedSection
from src.generation.llm_client import LLMClient


@dataclass
class GeneratedReport:
    """Aggregated generated report containing all 8 sections and metadata."""
    report_title: str
    report_type: str
    dataset_identifier: str
    sections: Dict[str, GeneratedSection] = field(default_factory=dict)
    overall_validation_status: str = "PENDING"
    generated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "report_title": self.report_title,
            "report_type": self.report_type,
            "dataset_identifier": self.dataset_identifier,
            "overall_validation_status": self.overall_validation_status,
            "generated_at": self.generated_at,
            "sections": {name: sec.to_dict() for name, sec in self.sections.items()}
        }

    def compile_full_document(self) -> str:
        """Compile complete report text document with header and sections."""
        doc_parts = [
            f"# {self.report_title}",
            f"**Report Type**: {self.report_type}",
            f"**Dataset Identifier**: {self.dataset_identifier}",
            f"**Overall Validation Status**: {self.overall_validation_status}",
            f"**Generated At**: {self.generated_at}",
            "---",
            ""
        ]
        for sec_name, section in self.sections.items():
            doc_parts.append(section.content)
            doc_parts.append("")
            doc_parts.append(f"*(Validation Status: {section.metadata.validation_status})*")
            doc_parts.append("\n---\n")

        return "\n".join(doc_parts)


class ReportGenerator:
    """Coordinates generation of full PADER safety report."""

    def __init__(self, llm_client: Optional[LLMClient] = None, model_name: str = "gemini-2.5-flash"):
        self.llm_client = llm_client or LLMClient(model_name=model_name)
        self.section_generator = SectionGenerator(llm_client=self.llm_client, model_name=model_name)

    def generate_from_analysis(self, analysis_results: AnalysisResults, report_type: str = "PADER") -> GeneratedReport:
        """Generate full report from AnalysisResults object."""
        registry = EvidenceBuilder.build_registry(analysis_results)
        return self.generate_from_registry(registry, report_type=report_type)

    def generate_from_registry(self, registry: EvidenceRegistry, report_type: str = "PADER") -> GeneratedReport:
        """Generate full report from an existing EvidenceRegistry."""
        packets = SectionPacketBuilder.get_all_section_packets(registry)
        
        rp_item = registry.get("EVD-RP-08")
        dataset_id = rp_item.value if rp_item else "UNKNOWN_DATASET"

        prod_item = registry.get("EVD-RP-01")
        prod_name = prod_item.value if prod_item else "Product"
        title = f"Periodic Adverse Drug Experience Report (PADER) - {prod_name}"

        generated_sections: Dict[str, GeneratedSection] = {}
        overall_status = "APPROVED"

        for section_name, packet in packets.items():
            section = self.section_generator.generate_section(packet, report_type=report_type)
            generated_sections[section_name] = section
            if section.metadata.validation_status == "FLAGGED":
                overall_status = "FLAGGED"

        report = GeneratedReport(
            report_title=title,
            report_type=report_type,
            dataset_identifier=dataset_id,
            sections=generated_sections,
            overall_validation_status=overall_status
        )

        # Run ReportValidator
        from src.validation.report_validator import ReportValidator
        ReportValidator().validate_report(report)

        return report
