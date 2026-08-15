"""
Unit tests for GenAR Validation layer (ClaimValidator, ReportValidator)
"""

import unittest
from src.evidence import AnalysisResults, EvidenceBuilder, SectionPacketBuilder
from src.validation import ClaimValidator, ReportValidator, ValidationIssue


class TestValidationLayer(unittest.TestCase):

    def setUp(self):
        self.analysis_results = AnalysisResults()
        self.registry = EvidenceBuilder.build_registry(self.analysis_results)
        self.packets = SectionPacketBuilder.get_all_section_packets(self.registry)
        self.validator = ClaimValidator()

    def test_valid_section_text_approved(self):
        packet = self.packets["Summary Analysis of Cases"]
        valid_text = (
            "During the reporting period, a total of 1068 cases were analyzed, comprising 245 serious cases "
            "and 823 non-serious cases. A total of 790 initial cases and 278 follow-up reports were processed."
        )
        res = self.validator.validate_section(valid_text, packet)
        self.assertEqual(res.status, "APPROVED")
        self.assertEqual(len(res.issues), 0)

    def test_unsupported_integer_flagged(self):
        packet = self.packets["Summary Analysis of Cases"]
        # 9999 cases is NOT in evidence
        invalid_text = (
            "During the reporting period, a total of 9999 cases were analyzed, comprising 245 serious cases."
        )
        res = self.validator.validate_section(invalid_text, packet)
        self.assertEqual(res.status, "FLAGGED")
        self.assertTrue(any(issue.issue_type == "unsupported_integer" for issue in res.issues))
        # Ensure unsupported text is NOT silently modified
        self.assertIn("9999", invalid_text)

    def test_unsupported_percentage_flagged(self):
        packet = self.packets["Reaction/Adverse Event Analysis"]
        # 45.8% is NOT in evidence
        invalid_text = (
            "Bradycardia occurred in 45.8% of cases."
        )
        res = self.validator.validate_section(invalid_text, packet)
        self.assertEqual(res.status, "FLAGGED")
        self.assertTrue(any(issue.issue_type == "unsupported_percentage" for issue in res.issues))

    def test_unsupported_regulatory_claim_flagged(self):
        packet = self.packets["History of Actions"]
        # Evidence says no regulatory actions taken, text claims product recalled
        invalid_text = (
            "The product was recalled from the market following regulatory suspension."
        )
        res = self.validator.validate_section(invalid_text, packet)
        self.assertEqual(res.status, "FLAGGED")
        self.assertTrue(any(issue.issue_type == "unsupported_regulatory_claim" for issue in res.issues))


if __name__ == "__main__":
    unittest.main()
