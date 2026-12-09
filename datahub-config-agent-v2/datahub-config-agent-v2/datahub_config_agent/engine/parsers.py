"""Pure text helpers: extract and compare YAML between revisions."""

import difflib
import re


def extract_yaml(text):
    """Pull the YAML body out of a fenced or raw model response."""
    fence = re.search(r"```(?:yaml)?\s*(.*?)```", text, re.DOTALL)
    return fence.group(1).strip() if fence else text.strip()


def extract_summary(answer, fallback):
    """The model's short change description: text outside code fences."""
    without_fences = re.sub(r"```.*?```", "", answer, flags=re.DOTALL)
    summary = " ".join(without_fences.split())
    return summary if summary else fallback


def compute_diff(old_yaml, new_yaml):
    """Compact line diff between revisions."""
    diff = difflib.unified_diff(
        old_yaml.splitlines(),
        new_yaml.splitlines(),
        fromfile="previous",
        tofile="updated",
        lineterm="",
        n=1,
    )
    text = "\n".join(diff)
    return text if text.strip() else "No textual changes."
