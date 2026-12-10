"""The chat engine: one turn of generate-or-revise with self-correction.

Streamlit-free by design: takes plain state, returns a plain result dict,
so it is unit-testable and could later be lifted into a backend service.
"""

from databricks.sdk.service.serving import ChatMessage, ChatMessageRole

from ..config import settings
from ..tools.validate_tools import validate_pipeline_config
from .model_client import query_model
from .parsers import compute_diff, extract_summary, extract_yaml


def build_messages(system_prompt, model_history):
    """Assemble the chat history for the model."""
    messages = [ChatMessage(role=ChatMessageRole.SYSTEM, content=system_prompt)]
    for entry in model_history:
        role = (
            ChatMessageRole.USER if entry["role"] == "user"
            else ChatMessageRole.ASSISTANT
        )
        messages.append(ChatMessage(role=role, content=entry["content"]))
    return messages


def process_request(
    user_text,
    current_yaml,
    model_history,
    system_prompt,
    environment_config,
    revision,
):
    """Handle one chat turn: generate or revise the YAML, self-correcting
    against the framework validator up to MAX_ATTEMPTS times.

    Returns a result dict:
      success        bool
      turn           the assistant entry to append to the conversation
      current_yaml   updated config on success, else the unchanged input
      model_history  updated history (unchanged on failure)
      revision       updated revision number
    """
    if current_yaml:
        user_content = (
            "Here is the current pipeline YAML:\n```yaml\n"
            + current_yaml
            + "\n```\n\nChange request: "
            + user_text
            + "\n\nApply the requested change and return the complete "
            "updated YAML document."
        )
    else:
        user_content = user_text

    messages = build_messages(system_prompt, model_history)
    feedback, last_yaml = None, None

    for attempt in range(1, settings.MAX_ATTEMPTS + 1):
        if feedback is None:
            content = user_content
        else:
            content = (
                user_content
                + "\n\nThe previous YAML failed the framework validator:\n"
                "```yaml\n" + last_yaml + "\n```\nValidator error:\n" + feedback
                + "\n\nReturn the corrected, complete YAML document only."
            )

        messages.append(ChatMessage(role=ChatMessageRole.USER, content=content))
        answer = query_model(messages)
        messages.append(
            ChatMessage(role=ChatMessageRole.ASSISTANT, content=answer)
        )

        candidate = extract_yaml(answer)
        try:
            validate_pipeline_config(candidate, environment_config)

            new_history = model_history + [
                {"role": "user", "content": content},
                {"role": "assistant", "content": answer},
            ]

            if current_yaml is None:
                summary = extract_summary(
                    answer, "Initial pipeline configuration generated."
                )
                diff = None
            else:
                summary = extract_summary(answer, "Configuration updated.")
                diff = compute_diff(current_yaml, candidate)

            suffix = "" if attempt == 1 else f" after {attempt} attempts"
            return {
                "success": True,
                "turn": {
                    "role": "assistant",
                    "kind": "success",
                    "summary": summary,
                    "diff": diff,
                    "yaml": candidate,
                    "version": revision + 1,
                    "validated": "Validated against config_validator"
                    + suffix
                    + ".",
                },
                "current_yaml": candidate,
                "model_history": new_history,
                "revision": revision + 1,
            }
        except Exception as e:
            feedback = str(e)
            last_yaml = candidate

    return {
        "success": False,
        "turn": {
            "role": "assistant",
            "kind": "error",
            "content": (
                "\u274c Could not produce valid YAML after "
                + str(settings.MAX_ATTEMPTS)
                + " attempts. Last validator error:\n\n`"
                + feedback
                + "`\n\nThe last valid YAML is still available in the sidebar - "
                "rephrase the change request and try again."
            ),
        },
        "current_yaml": current_yaml,
        "model_history": model_history,
        "revision": revision,
    }
