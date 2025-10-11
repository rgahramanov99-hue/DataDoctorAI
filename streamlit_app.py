"""Streamlit front-end for the CRM cleaning prototype with Tailwind-like styling."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from crm_cleaner import (
    compute_quality_scores,
    find_duplicates,
    load_csv,
    merge_duplicates,
    pipeline,
    save_csv,
    suggest_ai_fix,
)

st.set_page_config(
    page_title="CRM AI Data Cleaner",
    page_icon="🧼",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(show_spinner=False)
def _load_default_csv() -> pd.DataFrame:
    """Fetch the bundled CSV just once per session."""
    return load_csv("messy_salesforce_data.csv")


st.markdown(
    """
    <style>
    :root {
        --slate-950: #020617;
        --slate-900: #0f172a;
        --slate-800: #1e293b;
        --slate-700: #334155;
        --slate-100: #f1f5f9;
        --sky-400: #38bdf8;
        --sky-500: #0ea5e9;
        --indigo-600: #4f46e5;
        --amber-400: #fbbf24;
        --success-500: #22c55e;
        --card-blur: rgba(15, 23, 42, 0.65);
    }

    html, body, [data-testid="stAppViewContainer"] {
        background: radial-gradient(circle at top left, rgba(14,165,233,0.25), transparent 55%),
                    radial-gradient(circle at bottom right, rgba(251,191,36,0.2), transparent 65%),
                    linear-gradient(135deg, var(--slate-950) 0%, var(--slate-900) 65%, var(--slate-800) 100%);
        color: var(--slate-100);
        font-family: 'Inter', sans-serif;
    }

    [data-testid="stAppViewContainer"] > .main {
        padding: 2.5rem 4rem;
    }

    [data-testid="block-container"] {
        padding-top: 0;
        padding-bottom: 4rem;
    }

    [data-testid="stSidebar"] {
        background: rgba(2, 6, 23, 0.92);
        border-right: 1px solid rgba(148, 163, 184, 0.1);
    }

    [data-testid="stSidebar"] h2 {
        font-size: 1rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: rgba(148, 163, 184, 0.85);
    }

    [data-testid="stFileUploaderDropzone"] {
        border: 1px dashed rgba(148, 163, 184, 0.45);
        background: rgba(15, 23, 42, 0.4);
        border-radius: 1rem;
        padding: 2rem 1.5rem;
        box-shadow: inset 0 0 0 1px rgba(148, 163, 184, 0.15);
    }

    [data-testid="stFileUploaderDropzone"] > div div {
        color: rgba(226, 232, 240, 0.9);
    }

    [data-testid="stFileUploaderDropzone"] button {
        border-radius: 0.75rem;
        border: none;
        background: linear-gradient(135deg, var(--sky-400), var(--sky-500));
        color: var(--slate-100);
        font-weight: 600;
        box-shadow: 0px 10px 28px rgba(14, 165, 233, 0.4);
    }

    [data-testid="stMetric"] {
        background: var(--card-blur);
        border: 1px solid rgba(148, 163, 184, 0.15);
        border-radius: 1rem;
        padding: 1rem 1.5rem;
        box-shadow: 0 18px 45px rgba(15, 23, 42, 0.35);
    }

    [data-testid="stMetricValue"] {
        color: var(--sky-400);
        font-weight: 700;
    }

    [data-testid="stMetricDelta"] {
        color: var(--success-500) !important;
    }

    [data-testid="stDataFrameContainer"] {
        border-radius: 1rem;
        border: 1px solid rgba(148, 163, 184, 0.15);
        overflow: hidden;
        background: rgba(2, 6, 23, 0.55);
    }

    thead tr th {
        background: rgba(15, 23, 42, 0.92) !important;
        color: rgba(226, 232, 240, 0.88) !important;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-size: 0.72rem;
    }

    .hero {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 2.5rem;
        padding: 2.75rem 3rem;
        margin-bottom: 2rem;
        border-radius: 2rem;
        border: 1px solid rgba(148, 163, 184, 0.15);
        background: linear-gradient(145deg, rgba(148, 163, 184, 0.08), rgba(15, 23, 42, 0.75));
        box-shadow: 0 35px 70px rgba(15, 23, 42, 0.45);
    }

    .hero .eyebrow {
        text-transform: uppercase;
        letter-spacing: 0.3em;
        font-size: 0.75rem;
        color: rgba(148, 163, 184, 0.8);
    }

    .hero h1 {
        font-size: 2.6rem;
        line-height: 1.1;
        margin-top: 0.6rem;
        color: var(--slate-100);
    }

    .hero p {
        color: rgba(226, 232, 240, 0.75);
        font-size: 1rem;
        margin-top: 1rem;
    }

    .hero .badge {
        background: rgba(14, 165, 233, 0.15);
        border: 1px solid rgba(14, 165, 233, 0.25);
        color: var(--sky-400);
        padding: 0.5rem 1rem;
        border-radius: 999px;
        font-weight: 600;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        font-size: 0.75rem;
    }

    .hero .meta-block {
        display: flex;
        flex-direction: column;
        align-items: flex-end;
        gap: 1rem;
        min-width: 200px;
    }

    .hero .meta-block span {
        font-size: 0.9rem;
        color: rgba(226, 232, 240, 0.68);
    }

    .pill {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.35rem 0.85rem;
        border-radius: 999px;
        background: rgba(14, 165, 233, 0.15);
        color: var(--sky-400);
        font-weight: 600;
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 0.12em;
    }

    .card {
        padding: 1.75rem;
        border-radius: 1.5rem;
        background: rgba(2, 6, 23, 0.6);
        border: 1px solid rgba(148, 163, 184, 0.12);
        box-shadow: 0 30px 60px rgba(15, 23, 42, 0.35);
    }

    .section-title {
        font-size: 1.4rem;
        font-weight: 600;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }

    .section-title::before {
        content: "";
        width: 38px;
        height: 2px;
        background: linear-gradient(90deg, var(--sky-500), rgba(14, 165, 233, 0));
    }

    [data-testid="stButton"] button {
        border-radius: 999px;
        padding: 0.65rem 1.75rem;
        font-weight: 600;
        letter-spacing: 0.03em;
        color: var(--slate-100);
        border: none;
        background: linear-gradient(135deg, var(--sky-500), var(--indigo-600));
        box-shadow: 0 20px 38px rgba(14, 165, 233, 0.28);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    [data-testid="stButton"] button:hover {
        transform: translateY(-1px);
        box-shadow: 0 26px 46px rgba(14, 165, 233, 0.35);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
        <div>
            <p class="eyebrow">RevOps Workflow</p>
            <h1>CRM AI Data Cleaner — Prototype</h1>
            <p>Upload Salesforce exports, score data health, and triage duplicate records with an AI-first workflow inspired by Tailwind aesthetics.</p>
            <div class="pill">Fast · Opinionated · Secure</div>
        </div>
        <div class="meta-block">
            <div class="badge">Live Preview</div>
            <span>Optimized for Revenue and Ops teams</span>
            <span>Ships with sample dataset for instant testing</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

upload_col, info_col = st.columns([2, 1])
with upload_col:
    uploaded = st.file_uploader(
        "Upload a CSV export",
        type=["csv"],
        help="Drag and drop Salesforce exports up to 200MB for instant analysis.",
    )
with info_col:
    st.markdown(
        """
        <div class="card">
            <div class="section-title">How It Works</div>
            <ul style="color: rgba(226,232,240,0.72); padding-left: 1.2rem; line-height: 1.6;">
                <li>Upload your CRM export as CSV</li>
                <li>Tune the duplicate similarity threshold in the sidebar</li>
                <li>Inspect the health dashboard & duplicate matches</li>
                <li>Export a cleaned dataset in one click</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

if uploaded is None:
    st.info(
        "Tip: Try the bundled sample file `messy_salesforce_data.csv` to explore the full workflow."
    )

st.sidebar.header("Deduplication Options")
threshold = st.sidebar.slider(
    "Duplicate threshold",
    min_value=60,
    max_value=100,
    value=85,
    help="Higher values demand stronger similarity before flagging a pair as a duplicate.",
)

if uploaded:
    df = pd.read_csv(uploaded, dtype=str).fillna("")
    data_signature = (uploaded.name, uploaded.size, threshold)
else:
    df = _load_default_csv()
    data_signature = ("__sample__", len(df), threshold)

total_rows = len(df)
columns = df.columns.size
null_pct = (
    round((df == "").sum().sum() / max(total_rows * columns, 1) * 100, 1)
    if total_rows
    else 0.0
)

metric_col1, metric_col2, metric_col3 = st.columns(3)
metric_col1.metric("Rows Ingested", f"{total_rows:,}")
metric_col2.metric("Field Coverage", f"{100 - null_pct:.1f}%", delta=f"-{null_pct:.1f}% missing")
metric_col3.metric("Active Threshold", f"{threshold}")

st.markdown('<div class="section-title">Preview</div>', unsafe_allow_html=True)
st.dataframe(df.head(200), use_container_width=True)
st.markdown("---")

if "analysis_ready" not in st.session_state:
    st.session_state.analysis_ready = False
    st.session_state.analysis_payload = None
    st.session_state.analysis_signature = None

if st.session_state.analysis_signature != data_signature:
    st.session_state.analysis_ready = False
    st.session_state.analysis_payload = None
    st.session_state.analysis_signature = data_signature


action_col1, action_col2, action_col3 = st.columns([1, 1, 1])
run_clicked = action_col1.button(
    "Run duplicate detection & scoring",
    use_container_width=True,
)
suggest_clicked = action_col2.button(
    "AI suggestions (first 20 rows)",
    use_container_width=True,
)
merge_clicked = action_col3.button(
    "Merge duplicates & export",
    use_container_width=True,
)

if run_clicked:
    with st.spinner("Detecting duplicates and scoring..."):
        dup_pairs = find_duplicates(df, threshold=threshold)
        scored = compute_quality_scores(df)
    st.session_state.analysis_ready = True
    st.session_state.analysis_payload = {
        "dup_pairs": dup_pairs,
        "scored": scored,
        "threshold": threshold,
    }

analysis_ready = st.session_state.analysis_ready
analysis_payload = st.session_state.analysis_payload or {}

if analysis_ready and analysis_payload:
    dup_pairs = analysis_payload["dup_pairs"]
    scored = analysis_payload["scored"]
    st.success(f"Found {len(dup_pairs)} potential duplicate pairs at threshold {threshold}.")
    st.markdown('<div class="section-title">Data Health (top 50)</div>', unsafe_allow_html=True)
    st.dataframe(
        scored.sort_values("data_health_score", ascending=False).head(50),
        use_container_width=True,
    )

    if st.checkbox(
        "Show duplicate pairs",
        help="Inspect the raw duplicate matches flagging row indices and similarity score.",
    ):
        rows = [
            {
                "row_i": i,
                "row_j": j,
                "score": score,
                "i_record": str(df.iloc[i].to_dict()),
                "j_record": str(df.iloc[j].to_dict()),
            }
            for i, j, score in dup_pairs
        ]
        st.dataframe(pd.DataFrame(rows), use_container_width=True)

    if suggest_clicked:
        suggestions = [suggest_ai_fix(row) for _, row in df.head(20).iterrows()]
        st.markdown('<div class="section-title">AI Suggestions</div>', unsafe_allow_html=True)
        st.json(suggestions)

    if merge_clicked:
        merged = merge_duplicates(scored, dup_pairs)
        save_csv(merged, "cleaned_salesforce_data.csv")
        st.success("Saved `cleaned_salesforce_data.csv` to the project root.")
        st.download_button(
            "Download cleaned CSV",
            data=open("cleaned_salesforce_data.csv", "rb"),
            file_name="cleaned_salesforce_data.csv",
        )
else:
    if suggest_clicked:
        st.warning("Run duplicate detection first to calculate context for AI suggestions.")
    if merge_clicked:
        st.warning("Run duplicate detection first to determine which records to merge.")
