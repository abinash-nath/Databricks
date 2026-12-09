"""The visual design system, injected once as a single CSS block."""

import streamlit as st

PAGE_CSS = """
<style>
/* ===== Theme: light neutral canvas, white surfaces, indigo accent ===== */
.stApp { background-color: #f8fafc; }
[data-testid="stHeader"] { background: transparent; }

.block-container {
    max-width: 920px;
    padding-top: 2.2rem;
    padding-bottom: 7.5rem;
}

/* Sidebar: Live config preview */
section[data-testid="stSidebar"] {
    background-color: #ffffff;
    border-right: 1px solid #e2e8f0;
}
section[data-testid="stSidebar"] .block-container { padding-top: 1.8rem; }

/* Sidebar live preview: scrollable YAML code container */
section[data-testid="stSidebar"] [data-testid="stCodeBlock"] {
    max-height: 460px;
    overflow: auto;
    scroll-behavior: smooth;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
}
section[data-testid="stSidebar"] [data-testid="stCodeBlock"] pre {
    padding: 0.9rem 1.05rem !important;
    font-size: 0.8rem;
    line-height: 1.6;
    margin-bottom: 0;
}
/* Sidebar manual editor matches code typography */
section[data-testid="stSidebar"] [data-testid="stTextArea"] textarea {
    font-family: "Source Code Pro", "Menlo", "Monaco", "Consolas", monospace;
    font-size: 0.8rem;
    line-height: 1.6;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 0.9rem 1.05rem;
    background: #ffffff;
}
section[data-testid="stSidebar"] [data-testid="stTextArea"] textarea:focus {
    border-color: #2563eb;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.15);
}

/* Chat message cards */
[data-testid="stChatMessage"] {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 1rem 1.15rem;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    margin-bottom: 0.9rem;
}
/* User message row: flex right alignment, rendered without st.chat_message */
.dh-user-row {
    display: flex;
    justify-content: flex-end;
    margin: 0.35rem 0 0.55rem;
}

/* User bubble: restrained primary accent */
.dh-user-bubble {
    background-color: #2563eb;
    color: #ffffff;
    padding: 10px 16px;
    border-radius: 16px 4px 16px 16px;
    margin-left: auto;
    margin-right: 4px;
    max-width: 78%;
    width: fit-content;
    font-size: 0.95rem;
    box-shadow: 0 1px 3px rgba(37, 99, 235, 0.25);
    line-height: 1.45;
    word-break: break-word;
}

/* Validation badge */
.dh-badge {
    display: inline-block;
    padding: 3px 12px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 600;
    background-color: rgba(16, 185, 129, 0.10);
    border: 1px solid rgba(16, 185, 129, 0.35);
    color: #047857;
}
/* Unsaved-edits indicator on agent turns */
.dh-warn {
    display: inline-block;
    padding: 3px 12px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 600;
    background-color: rgba(245, 158, 11, 0.10);
    border: 1px solid rgba(245, 158, 11, 0.4);
    color: #b45309;
}

/* Code / diff blocks */
[data-testid="stCodeBlock"] {
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    overflow: hidden;
}
[data-testid="stCodeBlock"] pre {
    padding: 0.9rem 1.05rem !important;
    font-size: 0.84rem;
    line-height: 1.6;
}

/* YAML revision expanders as cards */
[data-testid="stExpander"] {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    overflow: hidden;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}
[data-testid="stExpander"]:hover {
    border-color: #cbd5e1;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.07);
}
[data-testid="stExpander"] summary {
    padding: 0.65rem 1rem;
    font-weight: 600;
    font-size: 0.9rem;
    color: #334155;
}
[data-testid="stExpander"] summary:hover { background: #f8fafc; }

/* Chat composer */
[data-testid="stChatInput"] [data-testid="stChatInputTextArea"] {
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    background: #ffffff;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.05);
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}
[data-testid="stChatInput"] [data-testid="stChatInputTextArea"]:focus-within {
    border-color: #2563eb;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.15);
}
[data-testid="stChatInput"] textarea { border: none !important; }

/* Primary buttons match the accent */
div.stButton > button[kind="primary"] {
    background-color: #2563eb;
    border: 1px solid #2563eb;
    border-radius: 10px;
    color: #ffffff;
}
div.stButton > button[kind="primary"]:hover {
    background-color: #1d4ed8;
    border-color: #1d4ed8;
    color: #ffffff;
}

/* Footnote card */
.dh-note {
    margin-top: 1.25rem;
    padding: 0.75rem 1rem;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    font-size: 0.82rem;
    color: #64748b;
    line-height: 1.55;
}
.dh-note code {
    background: #f1f5f9;
    padding: 1px 5px;
    border-radius: 5px;
    font-size: 0.78rem;
}
</style>
"""


def inject_css():
    st.markdown(PAGE_CSS, unsafe_allow_html=True)
