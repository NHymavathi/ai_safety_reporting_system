"""
GenAR Streamlit Web Dashboard
Interactive web interface for Controlled Safety-Reporting Generation and Claim Validation (PADER).
"""

import sys
import os
import streamlit as st

# Ensure workspace root is importable
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from src.evidence import AnalysisResults, EvidenceBuilder, SectionPacketBuilder
from src.generation import LLMClient, ReportGenerator, get_prompt_for_section
from src.validation import ClaimValidator, ReportValidator


st.set_page_config(
    page_title="GenAR - Controlled Safety Report Generator",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for polished, modern aesthetics
st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem;
        font-weight: 800;
        color: #1E293B;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        font-size: 1.05rem;
        color: #64748B;
        margin-bottom: 1.5rem;
    }
    .badge-approved {
        background-color: #DCFCE7;
        color: #166534;
        font-weight: 700;
        padding: 0.35rem 0.8rem;
        border-radius: 8px;
        border: 1px solid #86EFAC;
        display: inline-block;
    }
    .badge-flagged {
        background-color: #FEE2E2;
        color: #991B1B;
        font-weight: 700;
        padding: 0.35rem 0.8rem;
        border-radius: 8px;
        border: 1px solid #FCA5A5;
        display: inline-block;
    }
    .metric-card {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
    }
    .metric-num {
        font-size: 1.8rem;
        font-weight: 700;
        color: #0F172A;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
</style>
""", unsafe_allow_html=True)


# Initialize session state for analysis and generated report
if "analysis_results" not in st.session_state:
    st.session_state["analysis_results"] = AnalysisResults()

if "registry" not in st.session_state:
    st.session_state["registry"] = EvidenceBuilder.build_registry(st.session_state["analysis_results"])

if "packets" not in st.session_state:
    st.session_state["packets"] = SectionPacketBuilder.get_all_section_packets(st.session_state["registry"])

if "generated_report" not in st.session_state:
    llm_client = LLMClient(use_mock_fallback=True)
    st.session_state["generated_report"] = ReportGenerator(llm_client=llm_client).generate_from_analysis(st.session_state["analysis_results"])


# --- SIDEBAR CONTROLS ---
with st.sidebar:
    st.image("https://img.icons8.com/color/96/000000/shield-with-signature.png", width=64)
    st.title("GenAR Controls")
    st.caption("Controlled Pharmacovigilance Report Generation")

    st.subheader("Dataset Configuration")
    dataset_id = st.text_input("Dataset Identifier", value=st.session_state["analysis_results"].reporting_period.dataset_identifier, disabled=True)
    product_name = st.text_input("Product Name", value=st.session_state["analysis_results"].reporting_period.product_name, disabled=True)
    total_cases = st.number_input("Total Cases", value=st.session_state["analysis_results"].summary_cases.total_cases, disabled=True)

    st.divider()

    report_type = st.selectbox("Report Standard", ["PADER (FDA)", "PSUR / PBRER (EMA)"])
    model_choice = st.selectbox("LLM Architecture", ["gemini-2.5-flash (Mock Fallback Active)", "gemini-2.5-pro"])

    if st.button("🚀 Re-Generate Full Report", use_container_width=True, type="primary"):
        with st.spinner("Generating controlled section narratives & running claim validation..."):
            client = LLMClient(use_mock_fallback=True)
            st.session_state["generated_report"] = ReportGenerator(llm_client=client).generate_from_analysis(st.session_state["analysis_results"])
        st.success("Report successfully generated & validated!")


# --- MAIN UI BODY ---
st.markdown('<div class="main-title">🛡️ GenAR Controlled Safety Reporting Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Automated Periodic Adverse Drug Experience Report (PADER) Generation with Strict Fact Auditing</div>', unsafe_allow_html=True)


# --- TOP SUMMARY METRICS ---
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-num">{st.session_state["analysis_results"].summary_cases.total_cases}</div>
        <div class="metric-label">Total ICSR Cases</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-num">{st.session_state["analysis_results"].summary_cases.serious_cases_count}</div>
        <div class="metric-label">Serious Cases</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-num">{len(st.session_state["registry"].get_all())}</div>
        <div class="metric-label">Registered Evidence Items</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    status = st.session_state["generated_report"].overall_validation_status
    badge_class = "badge-approved" if status == "APPROVED" else "badge-flagged"
    st.markdown(f"""
    <div class="metric-card">
        <div style="margin-top: 5px;"><span class="{badge_class}">{status}</span></div>
        <div class="metric-label" style="margin-top: 12px;">Overall Validation</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)


# --- NAVIGATION TABS ---
tab_report, tab_registry, tab_sandbox, tab_packets = st.tabs([
    "📄 Compiled PADER Report",
    "🔍 Evidence Registry Inspector",
    "🧪 Claim Validation & Tamper Sandbox",
    "📦 Section Packets Viewer"
])


# --- TAB 1: COMPILED PADER REPORT ---
with tab_report:
    report = st.session_state["generated_report"]
    st.subheader(f"{report.report_title}")
    st.caption(f"Dataset ID: **{report.dataset_identifier}** | Generated At: `{report.generated_at}`")

    # Download compiled report button
    compiled_text = report.compile_full_document()
    st.download_button(
        label="📥 Download Full Validated Report (.md)",
        data=compiled_text,
        file_name=f"PADER_Report_{report.dataset_identifier}.md",
        mime="text/markdown",
        use_container_width=False
    )

    st.divider()

    for idx, (sec_name, section) in enumerate(report.sections.items(), start=1):
        status = section.metadata.validation_status
        badge_html = '✅ <span style="color:#166534; font-weight:bold;">APPROVED</span>' if status == "APPROVED" else '❌ <span style="color:#991B1B; font-weight:bold;">FLAGGED</span>'
        
        with st.expander(f"**Section {idx}: {sec_name}** — Status: {status}", expanded=True):
            col_left, col_right = st.columns([3, 1])

            with col_left:
                st.markdown(section.content)

            with col_right:
                st.markdown("##### Metadata")
                st.markdown(f"- **Status**: {badge_html}", unsafe_allow_html=True)
                st.markdown(f"- **Report Type**: `{section.metadata.report_type}`")
                st.markdown(f"- **Model**: `{section.metadata.model}`")
                st.markdown(f"- **Prompt Version**: `{section.metadata.prompt_version}`")
                st.markdown(f"- **Evidence IDs**: {len(section.metadata.evidence_ids)} items")
                st.caption(f"Timestamp: {section.metadata.generation_timestamp[:19]}")

                if section.validation_issues:
                    st.error(f"{len(section.validation_issues)} Validation Issues Found!")
                    for issue in section.validation_issues:
                        st.markdown(f"- **[{issue['issue_type']}]**: `{issue['claimed_value']}`\n  *{issue['description']}*")


# --- TAB 2: EVIDENCE REGISTRY INSPECTOR ---
with tab_registry:
    st.subheader("Deterministic Evidence Registry (42 Verified Atomic Items)")
    st.caption("All factual claims in generated report sections are checked against these registered items.")

    search_query = st.text_input("Search Evidence Registry", placeholder="e.g. total_cases, Bradycardia, Bisoprolol...")
    category_filter = st.multiselect("Filter by Category", options=list(set(item.category for item in st.session_state["registry"].get_all())))

    items = st.session_state["registry"].get_all()
    if category_filter:
        items = [item for item in items if item.category in category_filter]
    if search_query:
        q = search_query.lower()
        items = [item for item in items if q in item.id.lower() or q in item.metric_name.lower() or q in str(item.value).lower()]

    data_rows = []
    for item in items:
        data_rows.append({
            "Evidence ID": item.id,
            "Category": item.category,
            "Metric Name": item.metric_name,
            "Value": str(item.value),
            "Unit": item.unit or "-",
            "Target Section": item.section_target,
            "Source Ref": item.source_ref
        })

    st.dataframe(data_rows, use_container_width=True, height=450)


# --- TAB 3: CLAIM VALIDATION & TAMPER SANDBOX ---
with tab_sandbox:
    st.subheader("🧪 Live Claim Validation & Tamper Testing Sandbox")
    st.caption("Test how the ClaimValidator detects unsupported numerical values, fake dates, or ungrounded regulatory assertions.")

    sc_packet = st.session_state["packets"]["Summary Analysis of Cases"]

    col_btn1, col_btn2 = st.columns(2)
    
    sample_valid = "During the reporting period, a total of 1068 cases were analyzed, comprising 245 serious cases and 823 non-serious cases. A total of 790 initial cases and 278 follow-up reports were processed."
    sample_tampered = "During the reporting period, a total of 8888 cases were analyzed (unsupported count) with 45.8% mortality."

    if "sandbox_text" not in st.session_state:
        st.session_state["sandbox_text"] = sample_valid

    with col_btn1:
        if st.button("Load Compliant Narrative Sample", use_container_width=True):
            st.session_state["sandbox_text"] = sample_valid

    with col_btn2:
        if st.button("Load Tampered Narrative Sample (Inject Fake Claims)", use_container_width=True):
            st.session_state["sandbox_text"] = sample_tampered

    user_text = st.text_area("Input Section Narrative Text to Audit", value=st.session_state["sandbox_text"], height=150)

    if st.button("🔍 Run Claim Validation Audit", type="primary"):
        validator = ClaimValidator()
        result = validator.validate_section(user_text, sc_packet)

        st.divider()
        if result.status == "APPROVED":
            st.success(f"STATUS: APPROVED — All {result.verified_claims_count} numerical/factual claims verified against evidence packet!")
        else:
            st.error(f"STATUS: FLAGGED — {len(result.issues)} Unsupported Claims Detected!")
            
            issue_rows = []
            for issue in result.issues:
                issue_rows.append({
                    "Issue Type": issue.issue_type,
                    "Claimed Value": issue.claimed_value,
                    "Context Sentence": issue.context_sentence,
                    "Rationale Description": issue.description
                })
            st.table(issue_rows)


# --- TAB 4: SECTION PACKETS VIEWER ---
with tab_packets:
    st.subheader("Isolated Section Evidence Packets")
    st.caption("Packets delivered as the sole factual context for each section prompt.")

    selected_sec = st.selectbox("Select Section Packet", list(st.session_state["packets"].keys()))
    packet = st.session_state["packets"][selected_sec]

    st.markdown(f"**Section**: `{packet.section_name}` | **Dataset ID**: `{packet.dataset_identifier}`")
    st.markdown(f"**Evidence IDs Count**: {len(packet.evidence_ids)}")

    st.code(packet.formatted_evidence_text, language="markdown")
