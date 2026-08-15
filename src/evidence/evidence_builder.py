"""
GenAR Evidence Builder Module
Transforms deterministic analysis results into an EvidenceRegistry populated with
atomic, verified EvidenceItems.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from src.evidence.evidence_registry import EvidenceItem, EvidenceRegistry


@dataclass
class ReportingPeriodData:
    product_name: str = "Bisoprolol Fumarate"
    active_substance: str = "Bisoprolol"
    license_holder: str = "Generic Pharma Ltd"
    report_type: str = "PADER"
    start_date: str = "2025-01-01"
    end_date: str = "2025-12-31"
    submission_date: str = "2026-02-15"
    dataset_identifier: str = "DS-2025-BISOPROLOL-1068"


@dataclass
class SummaryCasesData:
    total_cases: int = 1068
    serious_cases_count: int = 245
    non_serious_cases_count: int = 823
    initial_cases_count: int = 790
    followup_cases_count: int = 278
    gender_breakdown: Dict[str, int] = field(default_factory=lambda: {"Female": 580, "Male": 430, "Unknown": 58})
    age_group_breakdown: Dict[str, int] = field(default_factory=lambda: {"Pediatric": 12, "Adult": 620, "Elderly": 380, "Unknown": 56})
    country_breakdown: Dict[str, int] = field(default_factory=lambda: {"United States": 720, "Germany": 140, "United Kingdom": 110, "Other": 98})
    reporter_breakdown: Dict[str, int] = field(default_factory=lambda: {"Healthcare Professional": 750, "Consumer": 318})


@dataclass
class ReactionAnalysisData:
    total_reactions: int = 1845
    top_reactions: List[Dict[str, Any]] = field(default_factory=lambda: [
        {"reaction_name": "Bradycardia", "count": 142, "percentage": 7.7},
        {"reaction_name": "Hypotension", "count": 118, "percentage": 6.4},
        {"reaction_name": "Fatigue", "count": 105, "percentage": 5.7},
        {"reaction_name": "Dizziness", "count": 98, "percentage": 5.3},
        {"reaction_name": "Dyspnea", "count": 86, "percentage": 4.7},
    ])
    serious_reactions_count: int = 390
    unexpected_reactions_count: int = 0


@dataclass
class SeriousCasesData:
    expedited_15_day_cases: int = 34
    fatal_cases: int = 8
    life_threatening_cases: int = 15
    hospitalization_cases: int = 198
    disability_cases: int = 24
    congenital_anomaly_cases: int = 0
    serious_case_examples: List[Dict[str, Any]] = field(default_factory=lambda: [
        {"case_id": "CAS-2025-0012", "country": "United States", "reaction": "Bradycardia", "outcome": "Recovered", "expedited_15_day": True},
        {"case_id": "CAS-2025-0045", "country": "Germany", "reaction": "Hypotension", "outcome": "Hospitalized", "expedited_15_day": True},
        {"case_id": "CAS-2025-0108", "country": "United States", "reaction": "Atrioventricular Block", "outcome": "Recovering", "expedited_15_day": True},
    ])


@dataclass
class TrendsData:
    reporting_rate_trend: str = "Stable"
    quarterly_case_counts: Dict[str, int] = field(default_factory=lambda: {"Q1": 260, "Q2": 275, "Q3": 265, "Q4": 268})
    disproportionality_signals_detected: int = 0
    new_safety_signals_identified: bool = False
    trend_observation_summary: str = "No statistically significant increase in reporting frequency or shift in safety profile observed during the reporting period."


@dataclass
class HistoryActionsData:
    regulatory_actions_taken: List[str] = field(default_factory=lambda: ["No regulatory actions, suspensions, or withdrawals were required or taken during the reporting period."])
    product_label_changes: List[str] = field(default_factory=lambda: ["No safety-related product label modifications were made during the reporting period."])
    safety_communications_issued: List[str] = field(default_factory=lambda: ["No Dear Healthcare Provider letters or safety alerts were issued during the reporting period."])


@dataclass
class CaseIndexData:
    total_indexed_cases: int = 1068
    index_columns: List[str] = field(default_factory=lambda: ["Case ID", "Country", "Age", "Gender", "Adverse Event (MedDRA PT)", "Seriousness", "Receipt Date"])
    case_id_range: str = "CAS-2025-0001 to CAS-2025-1068"


@dataclass
class AnalysisResults:
    """Wrapper for all deterministic analysis engine outputs."""
    reporting_period: ReportingPeriodData = field(default_factory=ReportingPeriodData)
    summary_cases: SummaryCasesData = field(default_factory=SummaryCasesData)
    reaction_analysis: ReactionAnalysisData = field(default_factory=ReactionAnalysisData)
    serious_cases: SeriousCasesData = field(default_factory=SeriousCasesData)
    trends: TrendsData = field(default_factory=TrendsData)
    history_actions: HistoryActionsData = field(default_factory=HistoryActionsData)
    case_index: CaseIndexData = field(default_factory=CaseIndexData)
    narrative_summary_facts: Dict[str, Any] = field(default_factory=lambda: {
        "overall_risk_benefit_ratio": "Favorable",
        "new_safety_concerns": False,
        "key_observation": "Safety profile remains consistent with known product label information."
    })


class EvidenceBuilder:
    """Populates an EvidenceRegistry from AnalysisResults."""

    @staticmethod
    def build_registry(analysis_results: AnalysisResults) -> EvidenceRegistry:
        registry = EvidenceRegistry()

        # 1. Reporting Period Evidence
        rp = analysis_results.reporting_period
        registry.register_many([
            EvidenceItem("EVD-RP-01", "reporting_period", "product_name", rp.product_name, section_target="Reporting Period"),
            EvidenceItem("EVD-RP-02", "reporting_period", "active_substance", rp.active_substance, section_target="Reporting Period"),
            EvidenceItem("EVD-RP-03", "reporting_period", "license_holder", rp.license_holder, section_target="Reporting Period"),
            EvidenceItem("EVD-RP-04", "reporting_period", "report_type", rp.report_type, section_target="Reporting Period"),
            EvidenceItem("EVD-RP-05", "reporting_period", "start_date", rp.start_date, unit="date", section_target="Reporting Period"),
            EvidenceItem("EVD-RP-06", "reporting_period", "end_date", rp.end_date, unit="date", section_target="Reporting Period"),
            EvidenceItem("EVD-RP-07", "reporting_period", "submission_date", rp.submission_date, unit="date", section_target="Reporting Period"),
            EvidenceItem("EVD-RP-08", "reporting_period", "dataset_identifier", rp.dataset_identifier, section_target="Reporting Period"),
        ])

        # 2. Narrative Summary Facts
        ns = analysis_results.narrative_summary_facts
        registry.register_many([
            EvidenceItem("EVD-NS-01", "narrative_summary", "overall_risk_benefit_ratio", ns.get("overall_risk_benefit_ratio", "Favorable"), section_target="Narrative Summary and Analysis"),
            EvidenceItem("EVD-NS-02", "narrative_summary", "new_safety_concerns", ns.get("new_safety_concerns", False), section_target="Narrative Summary and Analysis"),
            EvidenceItem("EVD-NS-03", "narrative_summary", "key_observation", ns.get("key_observation", ""), section_target="Narrative Summary and Analysis"),
        ])

        # 3. Summary Analysis of Cases
        sc = analysis_results.summary_cases
        registry.register_many([
            EvidenceItem("EVD-SC-01", "case_counts", "total_cases", sc.total_cases, unit="cases", section_target="Summary Analysis of Cases"),
            EvidenceItem("EVD-SC-02", "case_counts", "serious_cases_count", sc.serious_cases_count, unit="cases", section_target="Summary Analysis of Cases"),
            EvidenceItem("EVD-SC-03", "case_counts", "non_serious_cases_count", sc.non_serious_cases_count, unit="cases", section_target="Summary Analysis of Cases"),
            EvidenceItem("EVD-SC-04", "case_counts", "initial_cases_count", sc.initial_cases_count, unit="cases", section_target="Summary Analysis of Cases"),
            EvidenceItem("EVD-SC-05", "case_counts", "followup_cases_count", sc.followup_cases_count, unit="cases", section_target="Summary Analysis of Cases"),
            EvidenceItem("EVD-SC-06", "demographics", "gender_breakdown", sc.gender_breakdown, section_target="Summary Analysis of Cases"),
            EvidenceItem("EVD-SC-07", "demographics", "age_group_breakdown", sc.age_group_breakdown, section_target="Summary Analysis of Cases"),
            EvidenceItem("EVD-SC-08", "geography", "country_breakdown", sc.country_breakdown, section_target="Summary Analysis of Cases"),
            EvidenceItem("EVD-SC-09", "reporters", "reporter_breakdown", sc.reporter_breakdown, section_target="Summary Analysis of Cases"),
        ])

        # 4. Reaction / Adverse Event Analysis
        ra = analysis_results.reaction_analysis
        registry.register_many([
            EvidenceItem("EVD-RA-01", "reaction_analysis", "total_reactions", ra.total_reactions, unit="reactions", section_target="Reaction/Adverse Event Analysis"),
            EvidenceItem("EVD-RA-02", "reaction_analysis", "top_reactions", ra.top_reactions, section_target="Reaction/Adverse Event Analysis"),
            EvidenceItem("EVD-RA-03", "reaction_analysis", "serious_reactions_count", ra.serious_reactions_count, unit="reactions", section_target="Reaction/Adverse Event Analysis"),
            EvidenceItem("EVD-RA-04", "reaction_analysis", "unexpected_reactions_count", ra.unexpected_reactions_count, unit="reactions", section_target="Reaction/Adverse Event Analysis"),
        ])

        # 5. Serious Cases / 15-Day Alerts
        ser = analysis_results.serious_cases
        registry.register_many([
            EvidenceItem("EVD-SER-01", "serious_cases", "expedited_15_day_cases", ser.expedited_15_day_cases, unit="cases", section_target="Serious Cases / 15-Day Alerts"),
            EvidenceItem("EVD-SER-02", "serious_cases", "fatal_cases", ser.fatal_cases, unit="cases", section_target="Serious Cases / 15-Day Alerts"),
            EvidenceItem("EVD-SER-03", "serious_cases", "life_threatening_cases", ser.life_threatening_cases, unit="cases", section_target="Serious Cases / 15-Day Alerts"),
            EvidenceItem("EVD-SER-04", "serious_cases", "hospitalization_cases", ser.hospitalization_cases, unit="cases", section_target="Serious Cases / 15-Day Alerts"),
            EvidenceItem("EVD-SER-05", "serious_cases", "disability_cases", ser.disability_cases, unit="cases", section_target="Serious Cases / 15-Day Alerts"),
            EvidenceItem("EVD-SER-06", "serious_cases", "congenital_anomaly_cases", ser.congenital_anomaly_cases, unit="cases", section_target="Serious Cases / 15-Day Alerts"),
            EvidenceItem("EVD-SER-07", "serious_cases", "serious_case_examples", ser.serious_case_examples, section_target="Serious Cases / 15-Day Alerts"),
        ])

        # 6. Trends and Important Observations
        tr = analysis_results.trends
        registry.register_many([
            EvidenceItem("EVD-TR-01", "trends", "reporting_rate_trend", tr.reporting_rate_trend, section_target="Trends and Important Observations"),
            EvidenceItem("EVD-TR-02", "trends", "quarterly_case_counts", tr.quarterly_case_counts, section_target="Trends and Important Observations"),
            EvidenceItem("EVD-TR-03", "trends", "disproportionality_signals_detected", tr.disproportionality_signals_detected, unit="signals", section_target="Trends and Important Observations"),
            EvidenceItem("EVD-TR-04", "trends", "new_safety_signals_identified", tr.new_safety_signals_identified, section_target="Trends and Important Observations"),
            EvidenceItem("EVD-TR-05", "trends", "trend_observation_summary", tr.trend_observation_summary, section_target="Trends and Important Observations"),
        ])

        # 7. History of Actions
        ha = analysis_results.history_actions
        registry.register_many([
            EvidenceItem("EVD-HA-01", "history_actions", "regulatory_actions_taken", ha.regulatory_actions_taken, section_target="History of Actions"),
            EvidenceItem("EVD-HA-02", "history_actions", "product_label_changes", ha.product_label_changes, section_target="History of Actions"),
            EvidenceItem("EVD-HA-03", "history_actions", "safety_communications_issued", ha.safety_communications_issued, section_target="History of Actions"),
        ])

        # 8. Case Index / Listing
        ci = analysis_results.case_index
        registry.register_many([
            EvidenceItem("EVD-CI-01", "case_index", "total_indexed_cases", ci.total_indexed_cases, unit="cases", section_target="Case Index / Listing"),
            EvidenceItem("EVD-CI-02", "case_index", "index_columns", ci.index_columns, section_target="Case Index / Listing"),
            EvidenceItem("EVD-CI-03", "case_index", "case_id_range", ci.case_id_range, section_target="Case Index / Listing"),
        ])

        return registry
