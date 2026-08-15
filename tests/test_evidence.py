"""
Unit tests for GenAR Evidence layer (EvidenceRegistry, EvidenceBuilder, SectionPacketBuilder)
"""

import unittest
from src.evidence import AnalysisResults, EvidenceBuilder, EvidenceRegistry, SectionPacketBuilder, SectionEvidencePacket


class TestEvidenceLayer(unittest.TestCase):

    def setUp(self):
        self.analysis_results = AnalysisResults()
        self.registry = EvidenceBuilder.build_registry(self.analysis_results)

    def test_registry_registration_and_retrieval(self):
        item = self.registry.get("EVD-RP-01")
        self.assertIsNotNone(item)
        self.assertEqual(item.metric_name, "product_name")
        self.assertEqual(item.value, "Bisoprolol Fumarate")

    def test_section_packets_count(self):
        packets = SectionPacketBuilder.get_all_section_packets(self.registry)
        self.assertEqual(len(packets), 8)
        expected_sections = [
            "Reporting Period",
            "Narrative Summary and Analysis",
            "Summary Analysis of Cases",
            "Reaction/Adverse Event Analysis",
            "Serious Cases / 15-Day Alerts",
            "Trends and Important Observations",
            "History of Actions",
            "Case Index / Listing"
        ]
        for sec in expected_sections:
            self.assertIn(sec, packets)
            self.assertIsInstance(packets[sec], SectionEvidencePacket)
            self.assertTrue(len(packets[sec].evidence_items) > 0)

    def test_section_packet_isolation(self):
        # Verification that each section packet contains only target section evidence
        rp_packet = SectionPacketBuilder.get_packet_for_section("Reporting Period", self.registry)
        ha_packet = SectionPacketBuilder.get_packet_for_section("History of Actions", self.registry)

        rp_ids = set(rp_packet.evidence_ids)
        ha_ids = set(ha_packet.evidence_ids)

        # Ensure no overlap between unrelated packets
        self.assertEqual(len(rp_ids.intersection(ha_ids)), 0)
        self.assertTrue(all(id_.startswith("EVD-RP") for id_ in rp_ids))
        self.assertTrue(all(id_.startswith("EVD-HA") for id_ in ha_ids))


if __name__ == "__main__":
    unittest.main()
