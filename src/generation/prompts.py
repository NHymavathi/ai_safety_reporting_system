"""
GenAR Prompts Module
Defines the mandatory system instruction and section-specific prompt templates for controlled
safety report generation.
"""

from typing import Dict

SYSTEM_INSTRUCTION = """You are generating a controlled safety-reporting section.

The supplied evidence packet is the sole factual source for the section.

Do not calculate statistics.
Do not introduce facts outside the evidence packet.
Do not infer causality.
Do not infer expectedness.
Do not infer System Organ Class.
Do not invent product-label information.
Do not invent regulatory actions.
Do not invent patient narratives.
Do not turn numerical observations into confirmed safety signals.
Do not make claims that cannot be supported by the supplied evidence.

Use neutral, precise regulatory language.

When required information is not available, explicitly state that it was not supplied or that the analysis was not performed."""

PROMPT_VERSION = "v1.0.0"

# Section-specific user prompts

SECTION_PROMPTS: Dict[str, str] = {
    "Reporting Period": """Draft the '1. Reporting Period' section for the PADER safety report.

{evidence_text}

Instructions:
1. State the exact reporting period start date, end date, product name, active substance, license holder, and report type using only the evidence provided.
2. Format clearly with headings or concise paragraphs.
3. Include the dataset identifier as supplied in the evidence packet.
4. Do not state any dates or product details not present in the evidence.""",

    "Narrative Summary and Analysis": """Draft the '2. Narrative Summary and Analysis' section for the PADER safety report.

{evidence_text}

Instructions:
1. Summarize the high-level findings and risk-benefit status strictly based on the supplied evidence packet.
2. Explicitly note whether any new safety concerns were identified.
3. State the overall risk-benefit ratio as documented in the evidence packet.
4. Maintain a neutral regulatory narrative without adding external context or medical opinions.""",

    "Summary Analysis of Cases": """Draft the '3. Summary Analysis of Cases' section for the PADER safety report.

{evidence_text}

Instructions:
1. Report the total number of cases, serious vs non-serious breakdown, and initial vs follow-up counts strictly as given.
2. Present the gender breakdown, age group breakdown, geographic/country breakdown, and reporter type breakdown.
3. Use exact numbers provided in the evidence packet. Do not re-calculate percentages or totals.
4. If demographic breakdown fields are unlisted, explicitly state that the analysis was not performed or not supplied.""",

    "Reaction/Adverse Event Analysis": """Draft the '4. Reaction/Adverse Event Analysis' section for the PADER safety report.

{evidence_text}

Instructions:
1. Report total reactions, top adverse event terms (MedDRA PTs), and reaction counts/percentages strictly from the evidence packet.
2. List serious vs unexpected reaction counts as provided.
3. Do not infer System Organ Class (SOC), causality, or expectedness if not explicitly present in the evidence.
4. Report terms and numbers exactly as stated in the evidence packet.""",

    "Serious Cases / 15-Day Alerts": """Draft the '5. Serious Cases / 15-Day Alerts' section for the PADER safety report.

{evidence_text}

Instructions:
1. State the total number of expedited 15-day alert cases, fatal cases, life-threatening cases, hospitalizations, disability cases, and congenital anomaly cases using exact counts from the evidence packet.
2. Summarize the serious case examples listed in the evidence packet (Case ID, reaction, country, outcome).
3. Do not invent patient narratives, clinical course details, or medical histories not present in the evidence.""",

    "Trends and Important Observations": """Draft the '6. Trends and Important Observations' section for the PADER safety report.

{evidence_text}

Instructions:
1. Report the quarterly case counts and reporting rate trend strictly as provided in the evidence packet.
2. State whether disproportionality signals or new safety signals were detected according to the evidence packet.
3. Summarize the trend observation finding using neutral regulatory language.
4. Do not turn numerical observations into confirmed safety signals.""",

    "History of Actions": """Draft the '7. History of Actions' section for the PADER safety report.

{evidence_text}

Instructions:
1. State regulatory actions taken, product label modifications, and safety communications issued strictly from the evidence packet.
2. If no actions or label changes occurred during the reporting period, state this clearly as documented.
3. Do not invent regulatory actions or product-label information.""",

    "Case Index / Listing": """Draft the '8. Case Index / Listing' section for the PADER safety report.

{evidence_text}

Instructions:
1. State the total number of indexed cases, listing table columns, and case ID range strictly from the evidence packet.
2. Specify the availability of the complete case listing attachment.
3. Do not alter case IDs or column definitions."""
}


def get_prompt_for_section(section_name: str, formatted_evidence_text: str) -> str:
    """Retrieves the section-specific prompt populated with the section's evidence text."""
    template = SECTION_PROMPTS.get(section_name)
    if not template:
        # Fallback template
        template = """Draft the '{section_name}' section for the PADER safety report.

{evidence_text}

Instructions:
Write a clear, neutral regulatory summary using ONLY the facts present in the evidence packet."""
    
    return template.format(section_name=section_name, evidence_text=formatted_evidence_text)
