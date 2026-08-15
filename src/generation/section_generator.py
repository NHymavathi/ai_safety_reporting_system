"""
GenAR Section Generator Module
Generates individual report sections using SectionEvidencePackets, section-specific prompts,
and LLMClient, capturing full generation metadata and triggering claim validation.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from src.evidence.section_packets import SectionEvidencePacket
from src.generation.prompts import SYSTEM_INSTRUCTION, PROMPT_VERSION, get_prompt_for_section
from src.generation.llm_client import LLMClient


@dataclass
class SectionMetadata:
    report_type: str
    section: str
    model: str
    prompt_version: str
    dataset_identifier: str
    evidence_ids: List[str]
    generation_timestamp: str
    validation_status: str = "PENDING"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class GeneratedSection:
    section_name: str
    content: str
    metadata: SectionMetadata
    validation_issues: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "section_name": self.section_name,
            "content": self.content,
            "metadata": self.metadata.to_dict(),
            "validation_issues": self.validation_issues,
        }


class SectionGenerator:
    """Coordinates generation of a single report section and runs claim validation."""

    def __init__(self, llm_client: Optional[LLMClient] = None, model_name: str = "gemini-2.5-flash"):
        self.llm_client = llm_client or LLMClient(model_name=model_name)
        self.model_name = model_name

    def generate_section(self, packet: SectionEvidencePacket, report_type: str = "PADER") -> GeneratedSection:
        """Generates section text, attaches metadata, and invokes claim validation."""
        # 1. Format section-specific prompt
        prompt_text = get_prompt_for_section(packet.section_name, packet.formatted_evidence_text)

        # 2. Invoke LLM generation
        content = self.llm_client.generate(
            system_instruction=SYSTEM_INSTRUCTION,
            prompt=prompt_text
        )

        timestamp_iso = datetime.now(timezone.utc).isoformat()

        # 3. Create metadata container
        metadata = SectionMetadata(
            report_type=report_type,
            section=packet.section_name,
            model=self.model_name,
            prompt_version=PROMPT_VERSION,
            dataset_identifier=packet.dataset_identifier,
            evidence_ids=packet.evidence_ids,
            generation_timestamp=timestamp_iso,
            validation_status="PENDING"
        )

        # 4. Import & Run ClaimValidator
        from src.validation.claim_validator import ClaimValidator
        validator = ClaimValidator()
        val_result = validator.validate_section(content, packet)

        # Update metadata status and validation issues
        metadata.validation_status = val_result.status
        issues_dict = [issue.to_dict() for issue in val_result.issues]

        return GeneratedSection(
            section_name=packet.section_name,
            content=content,
            metadata=metadata,
            validation_issues=issues_dict
        )
