"""
GenAR Generation Package
"""

from src.generation.prompts import SYSTEM_INSTRUCTION, PROMPT_VERSION, get_prompt_for_section
from src.generation.llm_client import LLMClient
from src.generation.section_generator import SectionGenerator, SectionMetadata, GeneratedSection
from src.generation.report_generator import ReportGenerator, GeneratedReport

__all__ = [
    "SYSTEM_INSTRUCTION",
    "PROMPT_VERSION",
    "get_prompt_for_section",
    "LLMClient",
    "SectionGenerator",
    "SectionMetadata",
    "GeneratedSection",
    "ReportGenerator",
    "GeneratedReport",
]
