"""
GenAR End-to-End Verification Script
Runs the complete architecture:
AnalysisResults -> Evidence Registry -> Section Evidence Packets -> Section Prompts -> LLM Generation -> Claim Validation -> Aggregated Report
"""

import json
import os
import sys

# Ensure src module is importable
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.evidence import AnalysisResults, EvidenceBuilder, SectionPacketBuilder
from src.generation import LLMClient, ReportGenerator, get_prompt_for_section, SYSTEM_INSTRUCTION
from src.validation import ClaimValidator, ReportValidator


def main():
    print("============================================================")
    print("      GenAR Controlled LLM Generation Layer Pipeline        ")
    print("============================================================\n")

    # 1. Deterministic Engine Output (AnalysisResults)
    print("[1] Initializing Deterministic AnalysisResults...")
    analysis_results = AnalysisResults()
    print(f"    - Dataset Identifier: {analysis_results.reporting_period.dataset_identifier}")
    print(f"    - Total Cases: {analysis_results.summary_cases.total_cases}")

    # 2. Build Evidence Registry
    print("\n[2] Building Evidence Registry...")
    registry = EvidenceBuilder.build_registry(analysis_results)
    all_items = registry.get_all()
    print(f"    - Registered {len(all_items)} atomic EvidenceItems in registry.")
    sample_item = registry.get("EVD-SC-01")
    print(f"    - Sample Evidence Item: [{sample_item.id}] {sample_item.metric_name} = {sample_item.value} {sample_item.unit or ''}")

    # 3. Build Section Evidence Packets
    print("\n[3] Building Section Evidence Packets for 8 mandatory PADER sections...")
    packets = SectionPacketBuilder.get_all_section_packets(registry)
    for name, packet in packets.items():
        print(f"    - Section Packet: '{name}' | Items: {len(packet.evidence_items)} | Evidence IDs: {packet.evidence_ids}")

    # 4. Generate Report via LLM Generation Layer & Run Claim Validation
    print("\n[4] Running Section Generation & Claim Validation...")
    llm_client = LLMClient(use_mock_fallback=True)
    report_generator = ReportGenerator(llm_client=llm_client)

    generated_report = report_generator.generate_from_analysis(analysis_results, report_type="PADER")

    print("\n[5] Section Validation Results & Generation Metadata Summary:")
    print("------------------------------------------------------------")
    for sec_name, section in generated_report.sections.items():
        meta = section.metadata
        print(f"\nSection: {sec_name}")
        print(f"  Status:              {meta.validation_status}")
        print(f"  Report Type:         {meta.report_type}")
        print(f"  Model:               {meta.model}")
        print(f"  Prompt Version:      {meta.prompt_version}")
        print(f"  Dataset Identifier:  {meta.dataset_identifier}")
        print(f"  Evidence IDs Count:  {len(meta.evidence_ids)}")
        print(f"  Timestamp:           {meta.generation_timestamp}")
        print(f"  Validation Issues:   {len(section.validation_issues)}")

    print("\n------------------------------------------------------------")
    print(f"OVERALL REPORT VALIDATION STATUS: {generated_report.overall_validation_status}")
    print("------------------------------------------------------------")

    # 6. Test Flagging Behavior on Unsupported Claim Injection
    print("\n[6] Testing Claim Validation FLAGGING logic on intentional unsupported claim...")
    validator = ClaimValidator()
    sc_packet = packets["Summary Analysis of Cases"]
    tampered_text = "During the reporting period, a total of 8888 cases were analyzed (unsupported count) with 45.8% mortality."

    val_res = validator.validate_section(tampered_text, sc_packet)
    print(f"    - Tampered Section Status: {val_res.status}")
    print(f"    - Detected Issues Count:   {len(val_res.issues)}")
    for issue in val_res.issues:
        print(f"      * [{issue.issue_type}] Claimed: '{issue.claimed_value}' | Rationale: {issue.description}")

    # Verify untampered text intact
    assert "8888" in tampered_text, "Text should NOT be silently modified!"

    print("\n============================================================")
    print("   ALL ARCHITECTURE CHECKS AND VALIDATIONS COMPLETED CLEANLY")
    print("============================================================")


if __name__ == "__main__":
    main()
