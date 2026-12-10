"""Render the chat log: user bubbles right, agent cards left."""

import html

import streamlit as st


def render_conversation(conversation):
    for message in conversation:
        if message["role"] == "user":
            safe = html.escape(message["content"]).replace("\n", "<br>")
            st.markdown(
                f'<div class="dh-user-row"><div class="dh-user-bubble">{safe}</div></div>',
                unsafe_allow_html=True,
            )
            continue

        with st.chat_message(message["role"]):
            if message.get("kind") == "error":
                st.error(message["content"])
            elif message.get("kind") == "register":
                st.markdown(message["content"])
                result = message.get("result") or {}
                links = []
                if result.get("job_url"):
                    links.append(f"[Open job]({result['job_url']})")
                if result.get("run_url"):
                    links.append(f"[Open run]({result['run_url']})")
                if links:
                    st.markdown(" | ".join(links))
                st.markdown(
                    '<span class="dh-badge">\u2699\ufe0f Registered as a '
                    "Databricks job</span>",
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(message["summary"])
                if message.get("diff"):
                    st.code(message["diff"], language="diff")
                st.markdown(
                    '<span class="dh-badge">\u2705 '
                    + html.escape(message["validated"])
                    + "</span>",
                    unsafe_allow_html=True,
                )
