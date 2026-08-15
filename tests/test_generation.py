"""
Unit tests for GenAR Generation layer (prompts, LLMClient, SectionGenerator, ReportGenerator)
"""

import os
import unittest
from src.evidence import AnalysisResults, EvidenceBuilder, SectionPacketBuilder
from src.generation import (
    SYSTEM_INSTRUCTION,
    PROMPT_VERSION,
    get_prompt_for_section,
    LLMClient,
    SectionGenerator,
    ReportGenerator
)


class TestGenerationLayer(unittest.TestCase):

    def setUp(self):
        self.analysis_results = AnalysisResults()
        self.registry = EvidenceBuilder.build_registry(self.analysis_results)
        self.packets = SectionPacketBuilder.get_all_section_packets(self.registry)
        self.llm_client = LLMClient(use_mock_fallback=True)

    def test_system_instruction_content(self):
        self.assertIn("You are generating a controlled safety-reporting section.", SYSTEM_INSTRUCTION)
        self.assertIn("The supplied evidence packet is the sole factual source for the section.", SYSTEM_INSTRUCTION)
        self.assertIn("Do not calculate statistics.", SYSTEM_INSTRUCTION)

    def test_prompt_generation_all_sections(self):
        for sec_name, packet in self.packets.items():
            prompt = get_prompt_for_section(sec_name, packet.formatted_evidence_text)
            self.assertIn(sec_name, prompt)
            self.assertIn(packet.dataset_identifier, prompt)

    def test_section_generator_metadata(self):
        generator = SectionGenerator(llm_client=self.llm_client, model_name="gemini-2.5-flash")
        rp_packet = self.packets["Reporting Period"]
        section = generator.generate_section(rp_packet, report_type="PADER")

        meta = section.metadata
        self.assertEqual(meta.report_type, "PADER")
        self.assertEqual(meta.section, "Reporting Period")
        self.assertEqual(meta.model, "gemini-2.5-flash")
        self.assertEqual(meta.prompt_version, PROMPT_VERSION)
        self.assertEqual(meta.dataset_identifier, rp_packet.dataset_identifier)
        self.assertEqual(meta.evidence_ids, rp_packet.evidence_ids)
        self.assertIsNotNone(meta.generation_timestamp)
        self.assertIn(meta.validation_status, ["APPROVED", "FLAGGED"])

    def test_full_report_generator(self):
        report_gen = ReportGenerator(llm_client=self.llm_client)
        report = report_gen.generate_from_analysis(self.analysis_results, report_type="PADER")

        self.assertEqual(len(report.sections), 8)
        self.assertIn(report.overall_validation_status, ["APPROVED", "FLAGGED"])
        full_doc = report.compile_full_document()
        self.assertIn("Periodic Adverse Drug Experience Report", full_doc)


if __name__ == "__main__":
    unittest.main()
