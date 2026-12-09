"""DataHub Config Agent - thin Streamlit entry point.

All logic lives in the datahub_config_agent package:
  config/  - settings, paths, cached asset loaders
  engine/  - chat engine (LLM + validator self-correction loop)
  tools/   - plain functions (client, validation, save)
  ui/      - theme, chat rendering, sidebar fragment
"""

import streamlit as st

from datahub_config_agent.config import settings
from datahub_config_agent.config.assets import (
    load_environment_config,
    load_system_prompt,
)
from datahub_config_agent.engine.chat_engine import process_request
from datahub_config_agent.tools.register_tools import (
    handle_registration_request,
)
from datahub_config_agent.ui.chat_view import render_conversation
from datahub_config_agent.ui.sidebar import config_panel
from datahub_config_agent.ui.theme import inject_css

st.set_page_config(
    page_title="DataHub Config Agent",
    page_icon="\u2699\ufe0f",
    layout="wide",
)
inject_css()

st.title("\u2699\ufe0f DataHub Config Agent")
st.caption(
    "Chat with the agent: describe an ingestion pipeline, then keep asking "
    "for changes in plain English. Every revision is validated against "
    f"config_validator, and saved to `{settings.CONFIG_TARGET_DIR}`."
)

if "conversation" not in st.session_state:
    st.session_state.conversation = []  # rendered chat log
if "model_history" not in st.session_state:
    st.session_state.model_history = []  # history sent to the model
if "current_yaml" not in st.session_state:
    st.session_state.current_yaml = None
if "revision" not in st.session_state:
    st.session_state.revision = 0

render_conversation(st.session_state.conversation)

user_text = st.chat_input(
    "Describe an ingestion pipeline, or ask for a change to the current one..."
)
if user_text:
    # Registration requests are handled deterministically (no LLM):
    # they create/update the job and trigger a run themselves.
    register_turn = handle_registration_request(
        user_text, st.session_state.current_yaml
    )
    if register_turn is not None:
        st.session_state.conversation.append(
            {"role": "user", "content": user_text}
        )
        st.session_state.conversation.append(register_turn)
        st.rerun()

    with st.spinner(f"Generating and validating (model: {settings.MODEL_NAME})..."):
        result = process_request(
            user_text=user_text,
            current_yaml=st.session_state.current_yaml,
            model_history=st.session_state.model_history,
            system_prompt=load_system_prompt(),
            environment_config=load_environment_config(),
            revision=st.session_state.revision,
        )
    st.session_state.conversation.append({"role": "user", "content": user_text})
    st.session_state.conversation.append(result["turn"])
    st.session_state.model_history = result["model_history"]
    if result["success"]:
        st.session_state.current_yaml = result["current_yaml"]
        st.session_state.revision = result["revision"]
    st.rerun()

with st.sidebar:
    config_panel()

st.markdown(
    '<div class="dh-note"><strong>How it works</strong>: describe the pipeline '
    "\u2192 the agent generates YAML \u2192 the framework's own "
    "<code>config_validator</code> checks every revision (with self-correction "
    "retries) \u2192 iterate by chatting \u2192 on save it lands in the "
    "configured target folder (<code>CONFIG_TARGET_DIR</code>).</div>",
    unsafe_allow_html=True,
)