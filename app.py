import os
import time
import streamlit as st
from dotenv import load_dotenv
from pipeline import run_research_pipeline

load_dotenv()

try:
    for key, val in st.secrets.items():
        if isinstance(val, str) and key not in os.environ:
            os.environ[key] = val
except Exception:
    pass

st.set_page_config(
    page_title="Multi-Agent Research Assistant",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header[data-testid="stHeader"] {background: transparent;}

    .stApp {
        background-color: #EEF2FF;
    }

    section[data-testid="stSidebar"] {
        background-color: #F8FAFF;
        border-right: 1px solid #C7D2FE;
    }

    .header-card {
        background-color: #FFFFFF;
        border: 1px solid #C7D2FE;
        border-top: 4px solid #1D4ED8;
        border-radius: 12px;
        padding: 1.5rem 2rem;
        margin-bottom: 1.1rem;
        box-shadow: 0 2px 10px rgba(29, 78, 216, 0.04);
    }
    .header-kicker {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #1D4ED8;
        margin-bottom: 0.3rem;
    }
    .header-title {
        font-size: 1.85rem;
        font-weight: 700;
        color: #111827;
        letter-spacing: -0.02em;
        margin: 0 0 0.35rem 0;
    }
    .header-sub {
        font-size: 0.96rem;
        color: #4B5563;
        margin: 0;
        line-height: 1.55;
    }

    .pipeline-bar {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 0.75rem;
        margin-bottom: 1.25rem;
    }
    @media (max-width: 820px) {
        .pipeline-bar {
            grid-template-columns: repeat(2, 1fr);
        }
    }
    .step-card {
        background-color: #FFFFFF;
        border: 1px solid #DBEAFE;
        border-radius: 10px;
        padding: 0.85rem 1rem;
        transition: all 0.2s ease;
    }
    .step-card.done {
        border-color: #A7F3D0;
        background-color: #F0FDF4;
    }
    .step-num {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        font-weight: 600;
        color: #1D4ED8;
        margin-bottom: 0.2rem;
    }
    .step-card.done .step-num {
        color: #047857;
    }
    .step-name {
        font-size: 0.94rem;
        font-weight: 600;
        color: #111827;
        margin-bottom: 0.2rem;
    }
    .step-detail {
        font-size: 0.81rem;
        color: #6B7280;
        margin: 0;
        line-height: 1.4;
    }

    div.stButton > button[kind="secondary"] {
        background-color: #FFFFFF;
        border: 1px solid #C7D2FE;
        color: #1E3A8A;
        border-radius: 8px;
        font-size: 0.83rem;
        font-weight: 500;
        padding: 0.45rem 0.75rem;
        transition: all 0.15s ease;
    }
    div.stButton > button[kind="secondary"]:hover {
        background-color: #DBEAFE;
        border-color: #1D4ED8;
        color: #1D4ED8;
    }

    .report-surface {
        background-color: #FFFFFF;
        border: 1px solid #C7D2FE;
        border-radius: 12px;
        padding: 2rem 2.25rem;
        color: #111827;
        line-height: 1.7;
        box-shadow: 0 2px 8px rgba(17, 24, 39, 0.03);
    }
    .report-surface p, .report-surface li {
        max-width: 78ch;
    }

    .empty-state {
        background-color: rgba(255, 255, 255, 0.65);
        border: 1.5px dashed #C7D2FE;
        border-radius: 12px;
        padding: 2.25rem 1.5rem;
        text-align: center;
        color: #6B7280;
        margin-top: 1rem;
    }
    .empty-state strong {
        color: #1E3A8A;
        display: block;
        font-size: 0.98rem;
        margin-bottom: 0.25rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "research_result" not in st.session_state:
    st.session_state.research_result = None
if "last_topic" not in st.session_state:
    st.session_state.last_topic = ""
if "elapsed_time" not in st.session_state:
    st.session_state.elapsed_time = 0.0
if "topic_input" not in st.session_state:
    st.session_state.topic_input = ""

# --- SIDEBAR ---
with st.sidebar:
    st.markdown("### System Status")
    if os.getenv("GROQ_API_KEY") and os.getenv("TAVILY_API_KEY"):
        st.success("All API keys connected")
    else:
        st.warning("API keys missing in environment")

    st.divider()
    st.markdown("### Architecture")
    st.markdown(
        """
        1. **Search Agent** — Discovers live web sources via Tavily search tools
        2. **Reader Agent** — Extracts primary article text with BeautifulSoup
        3. **Writer Chain** — Synthesizes a structured, source-cited report
        4. **Critic Chain** — Audits factual coverage and clarity
        """
    )
    st.divider()
    st.caption("Free-tier TPM rate pacing takes ~45–60s per full research run.")

# --- HEADER ---
st.markdown(
    """
    <div class="header-card">
        <div class="header-kicker">Autonomous Research Workbench</div>
        <div class="header-title">Multi-Agent AI Research Assistant</div>
        <p class="header-sub">
            Orchestrates a four-stage research workflow: live web discovery, full-text article scraping,
            structured Markdown synthesis, and an automated quality critique.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- 4-STAGE STEP BAR ---
done_cls = "done" if st.session_state.research_result else ""
status_tag = "COMPLETED" if st.session_state.research_result else "STAGE"

st.markdown(
    f"""
    <div class="pipeline-bar">
        <div class="step-card {done_cls}">
            <div class="step-num">{status_tag} 01</div>
            <div class="step-name">Search</div>
            <p class="step-detail">Queries live web sources for current URLs.</p>
        </div>
        <div class="step-card {done_cls}">
            <div class="step-num">{status_tag} 02</div>
            <div class="step-name">Scrape</div>
            <p class="step-detail">Extracts clean article text within token limits.</p>
        </div>
        <div class="step-card {done_cls}">
            <div class="step-num">{status_tag} 03</div>
            <div class="step-name">Synthesize</div>
            <p class="step-detail">Drafts a structured Markdown report with links.</p>
        </div>
        <div class="step-card {done_cls}">
            <div class="step-num">{status_tag} 04</div>
            <div class="step-name">Audit</div>
            <p class="step-detail">Evaluates accuracy, depth, and missing angles.</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- SAMPLE PROMPTS ---
st.markdown("**Sample Research Queries**")
samples = [
    "Impact of Agentic AI workflows on software engineering in 2026",
    "Retrieval-Augmented Generation (RAG) vs Long-Context LLMs",
    "FastAPI vs Flask for serving production Generative AI APIs",
]
s_cols = st.columns(3)
for i, sample in enumerate(samples):
    if s_cols[i].button(sample, use_container_width=True):
        st.session_state.topic_input = sample

# --- RESEARCH INPUT FORM ---
with st.form("research_form", border=True):
    col_in, col_btn = st.columns([4, 1], vertical_alignment="bottom")
    with col_in:
        topic = st.text_input(
            "Research Topic",
            value=st.session_state.topic_input,
            placeholder="e.g., Enterprise adoption of open-weight LLMs in 2026",
        )
    with col_btn:
        submitted = st.form_submit_button("Generate Report", type="primary", use_container_width=True)

if submitted:
    if not topic.strip():
        st.warning("Please enter a research topic first.")
    elif not os.getenv("GROQ_API_KEY"):
        st.error("Missing GROQ_API_KEY in Streamlit Secrets or .env.")
    else:
        start_ts = time.time()
        with st.status(
            "Running 4-stage research pipeline (~45–60s with rate-limit pacing)...",
            expanded=True,
        ) as status:
            st.write("Stage 01–02: Searching web sources and scraping primary content...")
            st.write("Stage 03–04: Writing structured report and running Critic review...")
            result = run_research_pipeline(topic)
            status.update(label="Research report ready", state="complete", expanded=False)

        st.session_state.research_result = result
        st.session_state.last_topic = topic
        st.session_state.elapsed_time = round(time.time() - start_ts, 1)
        st.rerun()

# --- RESULTS OR EMPTY STATE ---
if st.session_state.research_result:
    res = st.session_state.research_result
    st.write("")

    m1, m2, m3 = st.columns(3)
    m1.metric("Pipeline Status", "4 / 4 Complete")
    m2.metric("Total Runtime", f"{st.session_state.elapsed_time}s")
    m3.metric("Word Count", f"{len(res.get('report', '').split())} words")

    tab_report, tab_critic, tab_sources, tab_raw_md = st.tabs(
        ["Final Research Report", "Critic Agent Audit", "Raw Search & Scraped Sources", "Copy Markdown"]
    )

    with tab_report:
        st.markdown(
            f'<div class="report-surface">\n\n{res.get("report", "No report generated.")}\n\n</div>',
            unsafe_allow_html=True,
        )
        st.write("")
        dl_col1, dl_col2 = st.columns([1, 1])
        with dl_col1:
            st.download_button(
                label="Download Report (.md)",
                data=res.get("report", ""),
                file_name=f"{st.session_state.last_topic[:30].strip().replace(' ', '_')}_report.md",
                mime="text/markdown",
                type="primary",
                use_container_width=True,
            )
        with dl_col2:
            full_bundle = (
                f"# Research Report: {st.session_state.last_topic}\n\n"
                f"{res.get('report', '')}\n\n---\n\n"
                f"## Critic Agent Audit\n\n{res.get('feedback', '')}"
            )
            st.download_button(
                label="Download Report + Critic Audit (.md)",
                data=full_bundle,
                file_name=f"{st.session_state.last_topic[:30].strip().replace(' ', '_')}_full_audit.md",
                mime="text/markdown",
                use_container_width=True,
            )

    with tab_critic:
        st.markdown(
            f'<div class="report-surface">\n\n{res.get("feedback", "No critic feedback available.")}\n\n</div>',
            unsafe_allow_html=True,
        )

    with tab_sources:
        with st.expander("Stage 01 — Search Agent Results", expanded=True):
            st.markdown(res.get("search_results", ""))
        with st.expander("Stage 02 — Reader Agent Scraped Text", expanded=False):
            st.markdown(res.get("scraped_content", ""))

    with tab_raw_md:
        st.caption("Click the copy icon in the top-right corner of the box below to copy raw Markdown:")
        st.code(res.get("report", ""), language="markdown")
else:
    st.markdown(
        """
        <div class="empty-state">
            <strong>Ready to start a research run</strong>
            Select one of the sample queries above or enter your own topic to generate a cited report and critic audit.
        </div>
        """,
        unsafe_allow_html=True,
    )