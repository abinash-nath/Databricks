"""The Live config preview panel, isolated as a fragment so edits and
saves rerun only this panel without disturbing the chat view."""

import streamlit as st

from ..config import settings
from ..config.assets import load_environment_config
from ..tools.register_tools import (
    extract_pipeline_name,
    register_pipeline,
)
from ..tools.save_tools import write_config
from ..tools.validate_tools import validate_pipeline_config


@st.fragment
def config_panel():
    st.header("Live config preview")

    if st.session_state.current_yaml:
        yaml_text = st.text_area(
            "YAML editor",
            value=st.session_state.current_yaml,
            height=430,
            key=f"yaml_editor_{st.session_state.revision}",
            label_visibility="collapsed",
        )

        if yaml_text.strip() == st.session_state.current_yaml.strip():
            st.markdown(
                '<span class="dh-badge">\u2705 In sync with the latest revision</span>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<span class="dh-warn">\u270f Unsaved edits \u2014 Save config '
                "validates before writing</span>",
                unsafe_allow_html=True,
            )

        if st.button("Save config", type="primary", use_container_width=True):
            try:
                environment_config = load_environment_config()
                edited_config = validate_pipeline_config(
                    yaml_text, environment_config
                )
                target_path = write_config(
                    yaml_text,
                    settings.CONFIG_TARGET_DIR,
                    edited_config["pipeline"]["name"],
                )
                st.session_state.current_yaml = yaml_text
                st.success(f"Saved to {target_path}")
            except Exception as e:
                st.error(f"Not saved. Validation failed: {e}")

        if st.button("Register & run pipeline", use_container_width=True):
            if yaml_text.strip() != st.session_state.current_yaml.strip():
                st.warning(
                    "Save your edits first - registration uses the saved "
                    "file."
                )
            else:
                try:
                    pipeline_name = extract_pipeline_name(yaml_text)
                    with st.spinner(
                        f"Registering {pipeline_name} "
                        "(waiting for the run to finish)..."
                    ):
                        result = register_pipeline(pipeline_name)
                    st.success(
                        f"Job {result['action'].lower()}: "
                        f"{result['job_name']} (id {result['job_id']})"
                    )
                    state = result.get("run_state") or {}
                    outcome = (
                        state.get("result_state")
                        or state.get("life_cycle_state")
                    )
                    links = [f"[Open job]({result['job_url']})"]
                    if result.get("run_url"):
                        links.append(f"[Open run]({result['run_url']})")
                    st.markdown(
                        " | ".join(links)
                        + f" - run outcome: **{outcome}**"
                    )
                except Exception as e:
                    st.error(f"Registration failed: {e}")

        st.caption(f"Saves to `{settings.CONFIG_TARGET_DIR}`")
    else:
        st.info("Describe a pipeline in the chat to get started.")
