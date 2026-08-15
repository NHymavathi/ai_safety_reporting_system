"""
GenAR Section Packets Module
Defines SectionEvidencePacket and SectionPacketBuilder for assembling isolated,
section-specific evidence packets containing strictly the required factual evidence.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from src.evidence.evidence_registry import EvidenceItem, EvidenceRegistry


@dataclass
class SectionEvidencePacket:
    """Isolated evidence packet delivered to LLM for section generation."""
    section_name: str
    dataset_identifier: str
    evidence_items: List[EvidenceItem] = field(default_factory=list)
    key_metrics: Dict[str, Any] = field(default_factory=dict)
    evidence_ids: List[str] = field(default_factory=list)

    @property
    def formatted_evidence_text(self) -> str:
        """Format evidence items into clean markdown bullet points for LLM prompt injection."""
        lines = [f"### EVIDENCE PACKET FOR: {self.section_name}", f"Dataset Identifier: {self.dataset_identifier}", ""]
        for item in self.evidence_items:
            unit_str = f" ({item.unit})" if item.unit else ""
            lines.append(f"- [{item.id}] {item.metric_name}{unit_str}: {item.value}")
            if item.context:
                lines.append(f"  Context: {item.context}")
        return "\n".join(lines)


class SectionPacketBuilder:
    """Extracts isolated section packets from an EvidenceRegistry."""

    SECTION_NAMES = [
        "Reporting Period",
        "Narrative Summary and Analysis",
        "Summary Analysis of Cases",
        "Reaction/Adverse Event Analysis",
        "Serious Cases / 15-Day Alerts",
        "Trends and Important Observations",
        "History of Actions",
        "Case Index / Listing"
    ]

    @classmethod
    def get_packet_for_section(cls, section_name: str, registry: EvidenceRegistry) -> SectionEvidencePacket:
        """Builds isolated evidence packet for a given section name."""
        section_clean = section_name.strip()
        
        # Get dataset identifier from RP items if available
        rp_item = registry.get("EVD-RP-08")
        dataset_id = rp_item.value if rp_item else "UNKNOWN_DATASET"

        # Determine evidence items required per section
        if section_clean == "Reporting Period":
            items = registry.get_by_section("Reporting Period")
        elif section_clean == "Narrative Summary and Analysis":
            # Requires Narrative Summary facts + high-level Reporting Period & Summary Case count
            items = registry.get_by_section("Narrative Summary and Analysis")
            for id_to_include in ["EVD-RP-01", "EVD-RP-05", "EVD-RP-06", "EVD-SC-01", "EVD-SC-02"]:
                item = registry.get(id_to_include)
                if item and item not in items:
                    items.append(item)
        elif section_clean == "Summary Analysis of Cases":
            items = registry.get_by_section("Summary Analysis of Cases")
        elif section_clean == "Reaction/Adverse Event Analysis":
            items = registry.get_by_section("Reaction/Adverse Event Analysis")
            # Include total cases count for percentage context
            sc_item = registry.get("EVD-SC-01")
            if sc_item and sc_item not in items:
                items.append(sc_item)
        elif section_clean == "Serious Cases / 15-Day Alerts":
            items = registry.get_by_section("Serious Cases / 15-Day Alerts")
        elif section_clean == "Trends and Important Observations":
            items = registry.get_by_section("Trends and Important Observations")
        elif section_clean == "History of Actions":
            items = registry.get_by_section("History of Actions")
        elif section_clean == "Case Index / Listing":
            items = registry.get_by_section("Case Index / Listing")
        else:
            # Fallback for generic section query
            items = registry.get_by_section(section_clean)

        key_metrics = {item.metric_name: item.value for item in items}
        evidence_ids = [item.id for item in items]

        return SectionEvidencePacket(
            section_name=section_clean,
            dataset_identifier=dataset_id,
            evidence_items=items,
            key_metrics=key_metrics,
            evidence_ids=evidence_ids
        )

    @classmethod
    def get_all_section_packets(cls, registry: EvidenceRegistry) -> Dict[str, SectionEvidencePacket]:
        """Builds evidence packets for all 8 standard PADER sections."""
        packets = {}
        for section in cls.SECTION_NAMES:
            packets[section] = cls.get_packet_for_section(section, registry)
        return packets
