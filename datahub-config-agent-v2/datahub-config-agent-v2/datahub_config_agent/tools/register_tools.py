"""Register a saved pipeline config as a Databricks job and optionally run it.

Registration follows the framework's own bronze runner notebook contract:
the job points at the runner notebook with BARE config filenames, which the
notebook resolves against the framework's hardcoded configs directory.

Plain functions, no Streamlit imports, so both the sidebar button and the
chat layer (app.py) can call them. Jobs API calls go through the raw REST
2.1 endpoint via api_client.do to stay independent of SDK version drift.
"""

import re
import time

import yaml

from ..config import settings
from .client import get_client

_JOB_NAME_TEMPLATE = "agent_{pipeline}"

# A chat message counts as a registration request when it mentions
# registering / deploying the pipeline as a job.
_REGISTER_PATTERN = re.compile(
    r"\b(register|registers|registered|registration|deploy)\w*\b",
    re.IGNORECASE,
)

# Explicit opt-out phrases: register the job but do not trigger a run.
_NO_RUN_PATTERN = re.compile(
    r"\b(without run(?:ning)?|don'?t run|do not run|skip the run|"
    r"no run|plan only|job only)\b",
    re.IGNORECASE,
)


def get_job_name(pipeline_name):
    """Job name for a pipeline, matching the existing workspace convention."""
    return _JOB_NAME_TEMPLATE.format(pipeline=pipeline_name)


def extract_pipeline_name(yaml_text):
    """Pull pipeline.name out of a config YAML (no full validation here)."""
    parsed = yaml.safe_load(yaml_text or "")
    name = ((parsed or {}).get("pipeline") or {}).get("name")
    if not name or not re.fullmatch(r"[A-Za-z0-9_]+", str(name)):
        raise ValueError(
            "Cannot determine a valid pipeline name from the YAML."
        )
    return str(name)


def is_registration_request(user_text):
    """True when a chat message asks to register the current pipeline."""
    return bool(user_text and _REGISTER_PATTERN.search(user_text))


def wants_run(user_text):
    """False when the request explicitly says not to trigger a run."""
    return not bool(user_text and _NO_RUN_PATTERN.search(user_text))


def _job_settings(pipeline_name):
    """The full job settings payload (create and update use the same shape)."""
    return {
        "name": get_job_name(pipeline_name),
        "max_concurrent_runs": 1,
        "queue": {"enabled": True},
        "tags": {
            "environment": "dev",
            "pipeline_name": pipeline_name,
            "managed_by": "datahub-config-agent",
        },
        "tasks": [
            {
                "task_key": "execute_pipeline",
                "run_if": "ALL_SUCCESS",
                "notebook_task": {
                    "notebook_path": settings.PIPELINE_RUNNER_NOTEBOOK,
                    "source": "WORKSPACE",
                    "base_parameters": {
                        "environment_config": settings.ENVIRONMENT_CONFIG_FILE,
                        "pipeline_config": f"{pipeline_name}.yaml",
                    },
                },
                "timeout_seconds": 3600,
                "email_notifications": {},
                "disabled": False,
            }
        ],
    }


def _find_job(job_name):
    """Return the existing managed job's id for this name, if any."""
    response = get_client().api_client.do(
        "GET", f"/api/2.1/jobs/list?name={job_name}&limit=25"
    )
    jobs = (response or {}).get("jobs") or []
    for job in jobs:
        if job.get("settings", {}).get("name") == job_name:
            return job["job_id"]
    return None


def _wait_for_run(run_id, timeout_seconds=180):
    """Poll a run until it terminates or the timeout elapses."""
    deadline = time.time() + timeout_seconds
    while time.time() < deadline:
        run = get_client().api_client.do(
            "GET", f"/api/2.1/jobs/runs/get?run_id={run_id}"
        )
        state = (run or {}).get("state") or {}
        life_cycle = state.get("life_cycle_state")
        if life_cycle in ("TERMINATED", "SKIPPED", "INTERNAL_ERROR"):
            return {
                "run_id": run_id,
                "life_cycle_state": life_cycle,
                "result_state": state.get("result_state"),
                "state_message": state.get("state_message") or "",
            }
        time.sleep(10)
    return {
        "run_id": run_id,
        "life_cycle_state": "RUNNING",
        "result_state": None,
        "state_message": (
            "Run still in progress after polling timeout - "
            "check the Jobs UI."
        ),
    }


def register_pipeline(pipeline_name, run_now=True, wait=True):
    """Create or update the ingestion job for a pipeline.

    The pipeline's config file must already be saved in
    CONFIG_TARGET_DIR - the runner notebook resolves bare filenames
    against the framework configs directory, so an unsaved file would
    produce a job that fails at parameter validation.

    Returns a plain dict:
      pipeline_name, job_name, action (CREATED|UPDATED), job_id,
      job_url, and (when run_now) run_id, run_url, run_state.
    """
    client = get_client()

    config_path = (
        f"{settings.CONFIG_TARGET_DIR.rstrip('/')}/{pipeline_name}.yaml"
    )
    try:
        status = client.workspace.get_status(config_path)
    except Exception as exc:  # path unreadable or missing
        raise FileNotFoundError(
            f"Cannot read {config_path}: {exc}. Save the config first."
        ) from exc
    if status is None or status.object_type is None:
        raise FileNotFoundError(
            f"{pipeline_name}.yaml is not saved in "
            f"{settings.CONFIG_TARGET_DIR}. Save the config before "
            "registering."
        )

    payload = _job_settings(pipeline_name)
    existing_id = _find_job(payload["name"])

    if existing_id is None:
        created = client.api_client.do(
            "POST", "/api/2.1/jobs/create", body=payload
        )
        job_id = created["job_id"]
        action = "CREATED"
    else:
        job_id = existing_id
        client.api_client.do(
            "POST",
            "/api/2.1/jobs/reset",
            body={"job_id": job_id, "new_settings": payload},
        )
        action = "UPDATED"

    host = client.config.host.rstrip("/")
    result = {
        "pipeline_name": pipeline_name,
        "job_name": payload["name"],
        "action": action,
        "job_id": job_id,
        "job_url": f"{host}#job/{job_id}",
    }

    if run_now:
        run = client.api_client.do(
            "POST", "/api/2.1/jobs/run-now", body={"job_id": job_id}
        )
        run_id = run["run_id"]
        result["run_id"] = run_id
        result["run_url"] = f"{host}#job/{job_id}/run/{run_id}"
        result["run_state"] = (
            _wait_for_run(run_id) if wait
            else {"run_id": run_id, "life_cycle_state": "RUNNING"}
        )

    return result


def handle_registration_request(user_text, current_yaml):
    """Execute a chat registration request deterministically (no LLM).

    Returns an assistant turn dict for the conversation, or None when
    the message is not a registration request.
    """
    if not is_registration_request(user_text):
        return None

    if not current_yaml:
        return {
            "role": "assistant",
            "kind": "error",
            "content": (
                "\u274c Nothing to register yet - describe a pipeline first, "
                "then ask me to register it."
            ),
        }

    try:
        pipeline_name = extract_pipeline_name(current_yaml)
        result = register_pipeline(
            pipeline_name, run_now=wants_run(user_text)
        )
    except Exception as exc:
        return {
            "role": "assistant",
            "kind": "error",
            "content": f"\u274c Registration failed: {exc}",
        }

    lines = [
        f"Job **{result['job_name']}** {result['action'].lower()} "
        f"(id `{result['job_id']}`)."
    ]
    if result.get("run_id"):
        state = result.get("run_state") or {}
        outcome = state.get("result_state") or state.get("life_cycle_state")
        lines.append(
            f"Run `{result['run_id']}` finished with outcome **{outcome}**."
        )
        if state.get("state_message"):
            lines.append(f"_{state['state_message']}_")
    else:
        lines.append("No run triggered (registration only).")

    return {
        "role": "assistant",
        "kind": "register",
        "pipeline_name": pipeline_name,
        "result": result,
        "content": "\n\n".join(lines),
    }
