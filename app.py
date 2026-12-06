import html
import streamlit as st
from deeplens.pipeline import build_graph, PASS_SCORE, MAX_DRAFTS

st.set_page_config(
    page_title="DeepLens — AI Research Studio",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------- Custom Styling ----------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    /* Hide sidebar and default header chrome */
    [data-testid="stSidebar"], [data-testid="collapsedControl"] {
        display: none !important;
    }
    #MainMenu, footer, header[data-testid="stHeader"] {
        visibility: hidden;
    }

    /* App canvas */
    .stApp {
        background: radial-gradient(circle at 50% 0%, #131c31 0%, #090d16 55%, #060910 100%);
        color: #f1f5f9;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    .block-container {
        max-width: 940px;
        padding-top: 2.5rem;
        padding-bottom: 4rem;
    }

    /* Hero section */
    .hero-wrap {
        text-align: center;
        margin-bottom: 2rem;
    }
    .hero-pill {
        display: inline-block;
        padding: 0.3rem 0.85rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #38bdf8;
        background: rgba(56, 189, 248, 0.1);
        border: 1px solid rgba(56, 189, 248, 0.25);
        margin-bottom: 0.9rem;
    }
    .hero-title {
        font-size: 2.75rem;
        font-weight: 700;
        letter-spacing: -0.03em;
        margin: 0;
        background: linear-gradient(135deg, #ffffff 25%, #94a3b8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .hero-sub {
        color: #94a3b8;
        font-size: 1.05rem;
        margin-top: 0.5rem;
    }

    /* Search input & button */
    div[data-testid="stForm"] {
        background: rgba(15, 23, 42, 0.75);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 16px;
        padding: 1rem 1.1rem;
        box-shadow: 0 20px 45px rgba(0, 0, 0, 0.35);
        backdrop-filter: blur(12px);
    }
    div[data-testid="stTextInput"] input {
        background-color: #090d16 !important;
        border: 1px solid rgba(148, 163, 184, 0.2) !important;
        border-radius: 10px !important;
        color: #f8fafc !important;
        padding: 0.75rem 1rem !important;
        font-size: 1rem !important;
    }
    div[data-testid="stTextInput"] input:focus {
        border-color: #38bdf8 !important;
        box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.2) !important;
    }
    div[data-testid="stFormSubmitButton"] button {
        width: 100%;
        height: 46px;
        border-radius: 10px;
        border: none;
        font-weight: 600;
        font-size: 0.95rem;
        color: #060910;
        background: linear-gradient(135deg, #38bdf8 0%, #818cf8 100%);
        transition: transform 0.15s ease, opacity 0.15s ease;
    }
    div[data-testid="stFormSubmitButton"] button:hover {
        opacity: 0.92;
        transform: translateY(-1px);
    }

    /* 4-Stage Pipeline Tracker */
    .stage-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 0.75rem;
        margin: 1.5rem 0 1.75rem 0;
    }
    @media (max-width: 720px) {
        .stage-grid { grid-template-columns: repeat(2, 1fr); }
    }
    .stage-card {
        background: rgba(15, 23, 42, 0.65);
        border: 1px solid rgba(148, 163, 184, 0.14);
        border-radius: 12px;
        padding: 0.85rem 1rem;
        transition: all 0.25s ease;
    }
    .stage-card.active {
        border-color: #38bdf8;
        background: rgba(56, 189, 248, 0.08);
        box-shadow: 0 0 20px rgba(56, 189, 248, 0.12);
    }
    .stage-card.done {
        border-color: rgba(74, 222, 128, 0.35);
        background: rgba(74, 222, 128, 0.05);
    }
    .stage-num {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        color: #64748b;
        text-transform: uppercase;
    }
    .stage-card.active .stage-num { color: #38bdf8; }
    .stage-card.done .stage-num { color: #4ade80; }
    .stage-name {
        font-weight: 600;
        font-size: 0.95rem;
        color: #e2e8f0;
        margin-top: 0.2rem;
    }
    .stage-detail {
        font-size: 0.8rem;
        color: #94a3b8;
        margin-top: 0.25rem;
    }

    /* Report Container */
    .report-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.75rem;
        padding: 1rem 1.25rem;
        background: rgba(15, 23, 42, 0.85);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-bottom: none;
        border-radius: 14px 14px 0 0;
    }
    .score-pill {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.82rem;
        font-weight: 500;
        padding: 0.3rem 0.75rem;
        border-radius: 999px;
        background: rgba(74, 222, 128, 0.12);
        color: #4ade80;
        border: 1px solid rgba(74, 222, 128, 0.3);
    }
    .report-body {
        background: rgba(15, 23, 42, 0.6);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 0 0 14px 14px;
        padding: 2rem 2.25rem;
        line-height: 1.75;
        color: #e2e8f0;
    }
    .report-body h1, .report-body h2, .report-body h3 {
        color: #ffffff;
        margin-top: 1.5rem;
    }
    .report-body a {
        color: #38bdf8;
        text-decoration: none;
    }
    .report-body a:hover {
        text-decoration: underline;
    }

    /* Tabs */
    button[data-baseweb="tab"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 600 !important;
        color: #94a3b8 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #38bdf8 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Header ----------
st.markdown(
    """
    <div class="hero-wrap">
        <div class="hero-pill">Autonomous Multi-Step Research</div>
        <h1 class="hero-title">DeepLens</h1>
        <p class="hero-sub">Live web search, deep source extraction, synthesis, and critic verification.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------- Search Form ----------
with st.form("research_form", clear_on_submit=False):
    col_input, col_btn = st.columns([4.2, 1.2], vertical_alignment="bottom")
    with col_input:
        topic = st.text_input(
            "Research Topic",
            placeholder="Ask a complex question or enter a topic to investigate...",
            label_visibility="collapsed",
        )
    with col_btn:
        submitted = st.form_submit_button("Research")

# ---------- Stage Tracker Helper ----------
STAGES = [
    ("search", "01 · Search", "Web Search"),
    ("reader", "02 · Extract", "Source Reader"),
    ("writer", "03 · Synthesize", "Report Writer"),
    ("critic", "04 · Verify", "Critic Audit"),
]


def render_stages(placeholder, statuses: dict, details: dict):
    cards_html = ['<div class="stage-grid">']
    for key, num, title in STAGES:
        state_cls = statuses.get(key, "")
        detail_txt = html.escape(details.get(key, "Waiting..."))
        cards_html.append(
            f'<div class="stage-card {state_cls}">'
            f'<div class="stage-num">{num}</div>'
            f'<div class="stage-name">{title}</div>'
            f'<div class="stage-detail">{detail_txt}</div>'
            f"</div>"
        )
    cards_html.append("</div>")
    placeholder.markdown("".join(cards_html), unsafe_allow_html=True)


# ---------- Pipeline Execution ----------
stage_placeholder = st.empty()

if submitted and topic.strip():
    clean_topic = topic.strip()
    statuses = {"search": "active"}
    details = {
        "search": "Querying recent sources...",
        "reader": "Queued",
        "writer": "Queued",
        "critic": "Queued",
    }
    render_stages(stage_placeholder, statuses, details)

    app = build_graph()
    state = {"topic": clean_topic, "revisions": 0}

    try:
        for update in app.stream(state, stream_mode="updates"):
            for node_name, changes in update.items():
                state.update(changes)

                if node_name == "search":
                    statuses["search"] = "done"
                    details["search"] = "Sources gathered"
                    statuses["reader"] = "active"
                    details["reader"] = "Scraping top URL..."

                elif node_name == "reader":
                    statuses["reader"] = "done"
                    details["reader"] = "Content extracted"
                    statuses["writer"] = "active"
                    details["writer"] = f"Drafting v{state.get('revisions', 0) + 1}..."

                elif node_name == "writer":
                    statuses["writer"] = "done"
                    details["writer"] = f"Draft #{changes['revisions']} ready"
                    statuses["critic"] = "active"
                    details["critic"] = "Scoring report..."

                elif node_name == "critic":
                    score = changes["score"]
                    if score < PASS_SCORE and state["revisions"] < MAX_DRAFTS:
                        statuses["critic"] = ""
                        details["critic"] = f"Scored {score}/10 — revising"
                        statuses["writer"] = "active"
                        details["writer"] = f"Revising Draft #{state['revisions'] + 1}..."
                    else:
                        statuses["critic"] = "done"
                        details["critic"] = f"Passed ({score}/10)"

                render_stages(stage_placeholder, statuses, details)

        st.session_state["last_state"] = state
        st.session_state["last_statuses"] = statuses
        st.session_state["last_details"] = details

    except Exception as e:
        st.error(f"Pipeline error: {e}")

elif "last_state" in st.session_state:
    render_stages(
        stage_placeholder,
        st.session_state["last_statuses"],
        st.session_state["last_details"],
    )

# ---------- Render Results ----------
if "last_state" in st.session_state:
    res = st.session_state["last_state"]

    tab_report, tab_critic, tab_sources = st.tabs(
        ["📄 Research Report", "🎯 Critic Audit", "🔍 Raw Sources"]
    )

    with tab_report:
        st.markdown(
            f"""
            <div class="report-header">
                <span style="font-weight:600; color:#f8fafc;">{html.escape(res['topic'])}</span>
                <span class="score-pill">Quality Score: {res.get('score', '-')}/10 · Drafts: {res.get('revisions', 1)}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        # Render report inside styled container
        st.markdown(
            f'<div class="report-body">\n\n{res["report"]}\n\n</div>',
            unsafe_allow_html=True,
        )
        st.write("")
        st.download_button(
            label="⬇ Download Markdown Report",
            data=res["report"],
            file_name=f"{res['topic'][:40].strip().replace(' ', '_').lower()}.md",
            mime="text/markdown",
        )

    with tab_critic:
        st.markdown("#### Reviewer Evaluation")
        st.code(res.get("feedback", "No critic feedback recorded."), language="markdown")

    with tab_sources:
        st.markdown("#### Scraped Primary Source")
        st.text_area(
            "Scraped Content",
            value=res.get("scraped_content", ""),
            height=220,
            label_visibility="collapsed",
        )
        st.markdown("#### Tavily Search Snippets")
        st.text_area(
            "Search Snippets",
            value=res.get("search_results", ""),
            height=260,
            label_visibility="collapsed",
        )