#!/usr/bin/env python3
"""Validate a V1 workflow handoff and hashes of its run-root artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any


STAGES = {
    "source_preparation",
    "extraction",
    "consolidation",
    "classification",
    "mapping",
    "human_review",
    "generation",
    "technical_validation",
    "final_acceptance",
}
TOP_REQUIRED = {
    "schema_version", "workflow_id", "run_id", "completion_scope", "stage_id", "stage",
    "attempt", "created_utc", "status", "inputs", "outputs",
    "validation", "technical_progression", "review", "next_stage",
    "blockers",
}
TOP_OPTIONAL = {"supersedes_stage_id", "notes"}
ARTIFACT_REQUIRED = {"artifact_id", "role", "path", "sha256", "media_type"}
ARTIFACT_OPTIONAL = {"schema_version", "record_count", "source_artifact_ids"}
COMPLETION_SCOPES = {"mapping_only", "profile_generation", "application_integration"}
REQUIRED_COMPLETION_ROLES = {
    "mapping_only": {
        "mapping_package", "semantic_review_record", "mapping_validation_report",
        "final_acceptance_record",
    },
    "profile_generation": {
        "mapping_package", "semantic_review_record", "generated_shacl",
        "source_derived_layout", "technical_validation_report", "final_acceptance_record",
    },
    "application_integration": {
        "mapping_package", "semantic_review_record", "generated_shacl",
        "source_derived_layout", "integrated_forms", "accessible_application_routes",
        "rendered_behavior_validation", "technical_validation_report",
        "final_acceptance_record",
    },
}
DOWNSTREAM_ROLES = {
    "generated_shacl", "source_derived_layout", "integrated_forms",
    "accessible_application_routes", "rendered_behavior_validation",
    "technical_validation_report",
}
APPLICATION_ROLES = {
    "integrated_forms", "accessible_application_routes", "rendered_behavior_validation",
}


class HandoffError(ValueError):
    """A handoff does not satisfy its schema or cross-artifact contract."""


def _object(value: Any, label: str, required: set[str], optional: set[str] = set()) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise HandoffError(f"{label} must be an object")
    missing = required - value.keys()
    unknown = value.keys() - required - optional
    if missing:
        raise HandoffError(f"{label} missing required keys: {', '.join(sorted(missing))}")
    if unknown:
        raise HandoffError(f"{label} has unknown keys: {', '.join(sorted(unknown))}")
    return value


def _nonempty(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise HandoffError(f"{label} must be a non-empty string")
    return value


def _validate_artifact(artifact: Any, label: str, run_root: Path) -> tuple[str, Path]:
    item = _object(artifact, label, ARTIFACT_REQUIRED, ARTIFACT_OPTIONAL)
    artifact_id = _nonempty(item["artifact_id"], f"{label}.artifact_id")
    _nonempty(item["role"], f"{label}.role")
    _nonempty(item["media_type"], f"{label}.media_type")
    path_text = _nonempty(item["path"], f"{label}.path")
    if "\\" in path_text:
        raise HandoffError(f"{label}.path must use forward slashes")
    relative = PurePosixPath(path_text)
    if relative.is_absolute() or ".." in relative.parts or "." in relative.parts or relative.as_posix() != path_text:
        raise HandoffError(f"{label}.path must be a normalized run-root-relative path")
    digest = item["sha256"]
    if not isinstance(digest, str) or re.fullmatch(r"[0-9a-fA-F]{64}", digest) is None:
        raise HandoffError(f"{label}.sha256 must be 64 hexadecimal characters")
    if "record_count" in item and (type(item["record_count"]) is not int or item["record_count"] < 0):
        raise HandoffError(f"{label}.record_count must be a non-negative integer")
    source_ids = item.get("source_artifact_ids", [])
    if not isinstance(source_ids, list) or any(not isinstance(value, str) for value in source_ids):
        raise HandoffError(f"{label}.source_artifact_ids must be an array of artifact ID strings")
    if len(source_ids) != len(set(source_ids)):
        raise HandoffError(f"{label}.source_artifact_ids must contain unique artifact IDs")
    for source_id in source_ids:
        _nonempty(source_id, f"{label}.source_artifact_ids[]")

    resolved_root = run_root.resolve(strict=True)
    resolved_path = (resolved_root / Path(*relative.parts)).resolve(strict=True)
    try:
        resolved_path.relative_to(resolved_root)
    except ValueError:
        raise HandoffError(f"{label}.path resolves outside the run root")
    if not resolved_path.is_file():
        raise HandoffError(f"{label}.path is not a regular file")
    hasher = hashlib.sha256()
    with resolved_path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(chunk)
    actual = hasher.hexdigest()
    if actual.lower() != digest.lower():
        raise HandoffError(f"{label}.sha256 mismatch: expected {digest}, observed {actual}")
    return artifact_id, resolved_path


def validate_handoff(payload: Any, run_root: Path) -> None:
    handoff = _object(payload, "handoff", TOP_REQUIRED, TOP_OPTIONAL)
    if handoff["schema_version"] != "1.0.0":
        raise HandoffError("schema_version must be 1.0.0")
    for key in ("workflow_id", "run_id", "stage_id"):
        _nonempty(handoff[key], key)
    completion_scope = handoff["completion_scope"]
    if not isinstance(completion_scope, str) or completion_scope not in COMPLETION_SCOPES:
        raise HandoffError(f"unsupported completion_scope: {completion_scope!r}")
    stage = handoff["stage"]
    if not isinstance(stage, str) or stage not in STAGES:
        raise HandoffError(f"unsupported stage: {stage!r}")
    if type(handoff["attempt"]) is not int or handoff["attempt"] < 1:
        raise HandoffError("attempt must be an integer >= 1")
    timestamp = _nonempty(handoff["created_utc"], "created_utc")
    try:
        parsed_timestamp = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except ValueError as exc:
        raise HandoffError("created_utc must be an ISO-8601 date-time") from exc
    if parsed_timestamp.tzinfo is None or parsed_timestamp.utcoffset() != timezone.utc.utcoffset(parsed_timestamp):
        raise HandoffError("created_utc must include a UTC timezone")

    status = handoff["status"]
    if not isinstance(status, str) or status not in {"ready", "incomplete", "blocked", "failed", "review_required", "completed"}:
        raise HandoffError(f"unsupported status: {status!r}")

    artifacts: dict[str, Path] = {}
    source_links: list[tuple[str, str]] = []
    for group in ("inputs", "outputs"):
        values = handoff[group]
        if not isinstance(values, list):
            raise HandoffError(f"{group} must be an array")
        for index, artifact in enumerate(values):
            artifact_id, artifact_path = _validate_artifact(artifact, f"{group}[{index}]", run_root)
            if artifact_id in artifacts:
                raise HandoffError(f"duplicate artifact_id: {artifact_id}")
            artifacts[artifact_id] = artifact_path
            for source_id in artifact.get("source_artifact_ids", []):
                source_links.append((artifact_id, source_id))
    for artifact_id, source_id in source_links:
        if source_id not in artifacts:
            raise HandoffError(f"artifact {artifact_id} references unknown source artifact {source_id}")

    validation = _object(
        handoff["validation"], "validation",
        {"status", "validator", "report_artifact_id", "summary"},
    )
    if not isinstance(validation["status"], str) or validation["status"] not in {"pass", "partial", "fail", "not_run"}:
        raise HandoffError("validation.status has an unsupported value")
    _nonempty(validation["validator"], "validation.validator")
    _nonempty(validation["summary"], "validation.summary")
    report_id = validation["report_artifact_id"]
    if report_id is not None and (not isinstance(report_id, str) or report_id not in artifacts):
        raise HandoffError("validation.report_artifact_id does not identify a declared artifact")

    progression = _object(
        handoff["technical_progression"], "technical_progression", {"eligible", "basis"}
    )
    if type(progression["eligible"]) is not bool:
        raise HandoffError("technical_progression.eligible must be boolean")
    _nonempty(progression["basis"], "technical_progression.basis")

    review = _object(
        handoff["review"], "review",
        {"semantic_status", "final_acceptance_status", "decision_artifact_ids"},
    )
    if not isinstance(review["semantic_status"], str) or review["semantic_status"] not in {"not_required", "pending", "approved", "rejected", "deferred"}:
        raise HandoffError("review.semantic_status has an unsupported value")
    if not isinstance(review["final_acceptance_status"], str) or review["final_acceptance_status"] not in {"not_required", "pending", "accepted", "rejected", "deferred"}:
        raise HandoffError("review.final_acceptance_status has an unsupported value")
    decision_ids = review["decision_artifact_ids"]
    if not isinstance(decision_ids, list) or any(not isinstance(item, str) for item in decision_ids):
        raise HandoffError("review.decision_artifact_ids must be an array of artifact ID strings")
    if len(decision_ids) != len(set(decision_ids)):
        raise HandoffError("review.decision_artifact_ids must be an array of unique artifact IDs")
    if any(decision_id not in artifacts for decision_id in decision_ids):
        raise HandoffError("each review decision artifact ID must identify a declared artifact")
    if review["semantic_status"] == "approved" and not decision_ids:
        raise HandoffError("semantic approval requires a linked human decision artifact")
    if review["final_acceptance_status"] == "accepted" and not decision_ids:
        raise HandoffError("final acceptance requires a linked human decision artifact")

    next_stage = handoff["next_stage"]
    if next_stage is not None and (not isinstance(next_stage, str) or next_stage not in STAGES):
        raise HandoffError(f"unsupported next_stage: {next_stage!r}")
    blockers = handoff["blockers"]
    if not isinstance(blockers, list):
        raise HandoffError("blockers must be an array")
    blocker_ids: set[str] = set()
    for index, blocker in enumerate(blockers):
        item = _object(blocker, f"blockers[{index}]", {"id", "description", "required_action"})
        blocker_id = _nonempty(item["id"], f"blockers[{index}].id")
        _nonempty(item["description"], f"blockers[{index}].description")
        _nonempty(item["required_action"], f"blockers[{index}].required_action")
        if blocker_id in blocker_ids:
            raise HandoffError(f"duplicate blocker id: {blocker_id}")
        blocker_ids.add(blocker_id)

    if "supersedes_stage_id" in handoff and handoff["supersedes_stage_id"] is not None:
        _nonempty(handoff["supersedes_stage_id"], "supersedes_stage_id")
    if "notes" in handoff and not isinstance(handoff["notes"], str):
        raise HandoffError("notes must be a string")

    if status == "ready" and (validation["status"] != "pass" or not progression["eligible"]):
        raise HandoffError("status=ready requires passing validation and technical progression eligibility")
    if validation["status"] in {"fail", "not_run"} and progression["eligible"]:
        raise HandoffError("failed or unrun validation cannot authorize technical progression")
    if status == "blocked" and not blockers:
        raise HandoffError("status=blocked requires at least one blocker")
    if status == "review_required" and not (
        review["semantic_status"] == "pending" or review["final_acceptance_status"] == "pending"
    ):
        raise HandoffError("status=review_required requires a pending human review")
    if status == "review_required" and progression["eligible"]:
        raise HandoffError("human review boundary cannot authorize technical progression")
    if stage == "mapping" and status not in {"blocked", "failed", "incomplete"} and (
        status != "review_required" or review["semantic_status"] != "pending" or next_stage != "human_review"
    ):
        raise HandoffError("mapping handoff must pause at pending human_review")
    if stage == "generation" and status not in {"blocked", "failed", "incomplete"} and review["semantic_status"] != "approved":
        raise HandoffError("generation requires linked human semantic approval")
    if completion_scope == "mapping_only" and stage == "generation" and status not in {"blocked", "failed", "incomplete"}:
        raise HandoffError("mapping_only scope cannot enter generation")
    if stage == "final_acceptance" and review["final_acceptance_status"] == "not_required":
        raise HandoffError("final_acceptance stage cannot mark final acceptance not_required")
    if review["final_acceptance_status"] == "accepted" and (stage != "final_acceptance" or status != "completed"):
        raise HandoffError("accepted final review requires a completed final_acceptance stage")
    if status == "completed":
        if stage != "final_acceptance" or review["final_acceptance_status"] != "accepted":
            raise HandoffError("completed handoff requires accepted final_acceptance")
        roles = {item["role"] for group in ("inputs", "outputs") for item in handoff[group]}
        missing_roles = REQUIRED_COMPLETION_ROLES[completion_scope] - roles
        if missing_roles:
            raise HandoffError(
                f"completed {completion_scope} scope missing deliverable roles: "
                + ", ".join(sorted(missing_roles))
            )
        if completion_scope == "mapping_only" and roles & DOWNSTREAM_ROLES:
            raise HandoffError("mapping_only completion cannot include downstream generation or application deliverables")
        if completion_scope == "profile_generation" and roles & APPLICATION_ROLES:
            raise HandoffError("profile_generation completion cannot include application-integration deliverables")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-root", required=True, type=Path, help="run directory that bounds artifact paths")
    parser.add_argument("handoff", type=Path, help="path to handoff.json")
    args = parser.parse_args(argv)
    try:
        with args.handoff.open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
        validate_handoff(payload, args.run_root)
    except (OSError, json.JSONDecodeError, HandoffError) as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 1
    print(f"VALID: {args.handoff}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
