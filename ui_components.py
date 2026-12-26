"""Shared visual elements for the Streamlit workspace."""
from html import escape
from pathlib import Path

import streamlit as st

STYLESHEET = Path(__file__).with_name("static") / "workspace.css"

NAV_LABELS = {
    "Incident Analytics": "Incident Analytics",
    "AI Knowledge Assistant": "Knowledge Assistant",
    "Incident Investigator": "Incident Investigator",
    "Knowledge Base Explorer": "Knowledge Base",
    "Dependency Explorer": "Dependency Explorer",
    "Settings / Connection Status": "Connections",
}


def mount_styles():
    st.html(STYLESHEET)


def sidebar_brand():
    st.sidebar.html(
        '<div class="iq-brand"><span class="iq-mark" aria-hidden="true"><i></i><i></i><i></i></span>'
        '<div><span class="iq-brand-name">IncidentIQ</span><span class="iq-version">2.0</span>'
        '<div class="iq-brand-caption">SRE WORKSPACE</div></div></div>'
    )


def page_heading(title, description):
    st.title(title, anchor=False)
    st.caption(description)


def dashboard_heading():
    with st.container(key="iq-dashboard-heading"):
        st.html('<span class="iq-eyebrow">INCIDENT ANALYTICS</span>')
        st.title("Incident overview", anchor=False)
        st.caption("Track incident volume, severity, and recovery across your services.")
        st.html('<div class="iq-hero-art" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>')


def source_excerpt(card):
    st.caption(f'{card["kind"]} · {card["title"]}')
    st.code(card["source"], language=None, wrap_lines=True)
    st.html(f'<div class="iq-source-excerpt">{escape(card["text"])}</div>')


def empty_state(title, detail):
    st.html(f'<div class="iq-empty"><strong>{escape(title)}</strong><p>{escape(detail)}</p></div>')
