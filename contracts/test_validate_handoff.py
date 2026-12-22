import contextlib
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from validate_handoff import (
    ARTIFACT_OPTIONAL,
    ARTIFACT_REQUIRED,
    HandoffError,
    TOP_OPTIONAL,
    TOP_REQUIRED,
    main,
    validate_handoff,
)


class WorkflowHandoffValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.run_root = Path(self.temp.name)
        self.report = self.run_root / "reports" / "validation.md"
        self.report.parent.mkdir()
        self.report.write_text("validation passed\n", encoding="utf-8")
        digest = hashlib.sha256(self.report.read_bytes()).hexdigest()
        self.artifact = {
            "artifact_id": "validation-report",
            "role": "validation report",
            "path": "reports/validation.md",
            "sha256": digest,
            "media_type": "text/markdown",
        }

    def tearDown(self):
        self.temp.cleanup()

    def handoff(self, **overrides):
        payload = {
            "schema_version": "1.0.0",
            "workflow_id": "workflow-example",
            "run_id": "run-example",
            "completion_scope": "mapping_only",
            "stage_id": "classification-attempt-1",
            "stage": "classification",
            "attempt": 1,
            "created_utc": "2026-12-12T12:00:00Z",
            "status": "ready",
            "inputs": [],
            "outputs": [self.artifact.copy()],
            "validation": {
                "status": "pass",
                "validator": "example validator",
                "report_artifact_id": "validation-report",
                "summary": "all checks passed",
            },
            "technical_progression": {"eligible": True, "basis": "all prerequisites validated"},
            "review": {
                "semantic_status": "pending",
                "final_acceptance_status": "pending",
                "decision_artifact_ids": [],
            },
            "next_stage": "mapping",
            "blockers": [],
        }
        payload.update(overrides)
        return payload

    def test_valid_provisional_classification_can_progress_to_mapping(self):
        validate_handoff(self.handoff(), self.run_root)

    def test_documented_cli_accepts_a_valid_handoff(self):
        handoff_path = self.run_root / "handoff.json"
        handoff_path.write_text(json.dumps(self.handoff()), encoding="utf-8")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exit_code = main(["--run-root", str(self.run_root), str(handoff_path)])
        self.assertEqual(exit_code, 0)
        self.assertIn("VALID:", output.getvalue())

    def test_mapping_handoff_stops_for_semantic_review(self):
        payload = self.handoff(
            stage="mapping",
            stage_id="mapping-attempt-1",
            status="review_required",
            technical_progression={"eligible": False, "basis": "mapping proposal awaits human review"},
            next_stage="human_review",
        )
        validate_handoff(payload, self.run_root)

    def test_rejects_artifact_hash_mismatch(self):
        payload = self.handoff()
        payload["outputs"][0]["sha256"] = "0" * 64
        with self.assertRaisesRegex(HandoffError, "sha256 mismatch"):
            validate_handoff(payload, self.run_root)

    def test_rejects_parent_path_traversal(self):
        payload = self.handoff()
        payload["outputs"][0]["path"] = "../outside.md"
        with self.assertRaisesRegex(HandoffError, "run-root-relative"):
            validate_handoff(payload, self.run_root)

    def test_generation_requires_linked_human_semantic_approval(self):
        payload = self.handoff(
            completion_scope="profile_generation",
            stage="generation",
            stage_id="generation-attempt-1",
        )
        with self.assertRaisesRegex(HandoffError, "requires linked human semantic approval"):
            validate_handoff(payload, self.run_root)

    def test_mapping_only_scope_cannot_enter_generation(self):
        payload = self.handoff(
            stage="generation",
            stage_id="generation-attempt-1",
            review={
                "semantic_status": "approved",
                "final_acceptance_status": "pending",
                "decision_artifact_ids": ["validation-report"],
            },
        )
        with self.assertRaisesRegex(HandoffError, "mapping_only scope cannot enter generation"):
            validate_handoff(payload, self.run_root)

    def test_mapping_can_report_a_genuine_technical_blocker(self):
        payload = self.handoff(
            stage="mapping",
            stage_id="mapping-attempt-1",
            status="blocked",
            validation={
                "status": "not_run",
                "validator": "not run",
                "report_artifact_id": "validation-report",
                "summary": "required ontology pin is missing",
            },
            technical_progression={"eligible": False, "basis": "required ontology pin is missing"},
            next_stage=None,
            blockers=[{
                "id": "missing-model-pin",
                "description": "no frozen ontology was supplied",
                "required_action": "provide a pinned ontology and hash",
            }],
        )
        validate_handoff(payload, self.run_root)

    def test_approval_requires_decision_artifact(self):
        payload = self.handoff()
        payload["review"]["semantic_status"] = "approved"
        with self.assertRaisesRegex(HandoffError, "requires a linked human decision artifact"):
            validate_handoff(payload, self.run_root)

    def test_completed_application_scope_requires_all_deliverables(self):
        payload = self.handoff(
            completion_scope="application_integration",
            stage="final_acceptance",
            stage_id="final-acceptance-attempt-1",
            status="completed",
            technical_progression={"eligible": False, "basis": "workflow scope completed"},
            review={
                "semantic_status": "approved",
                "final_acceptance_status": "accepted",
                "decision_artifact_ids": ["semantic-review", "final-acceptance"],
            },
            next_stage=None,
        )
        roles = [
            "semantic_review_record", "final_acceptance_record", "mapping_package",
            "generated_shacl", "source_derived_layout", "integrated_forms",
            "accessible_application_routes", "rendered_behavior_validation",
            "technical_validation_report", "mapping_validation_report",
        ]
        payload["inputs"] = [
            {
                **self.artifact.copy(),
                "artifact_id": "semantic-review" if role == "semantic_review_record" else (
                    "final-acceptance" if role == "final_acceptance_record" else f"required-{role}"
                ),
                "role": role,
            }
            for role in roles
        ]
        payload["outputs"] = []
        payload["validation"]["report_artifact_id"] = "required-mapping_validation_report"
        validate_handoff(payload, self.run_root)

        payload["inputs"] = [item for item in payload["inputs"] if item["role"] != "integrated_forms"]
        payload["review"]["decision_artifact_ids"] = ["semantic-review", "final-acceptance"]
        with self.assertRaisesRegex(HandoffError, "missing deliverable roles: integrated_forms"):
            validate_handoff(payload, self.run_root)

    def test_schema_top_level_required_keys_match_validator(self):
        schema_path = Path(__file__).parents[1] / "schemas" / "workflow-handoff-v1.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        self.assertEqual(set(schema["required"]), TOP_REQUIRED)
        self.assertEqual(set(schema["properties"]), TOP_REQUIRED | TOP_OPTIONAL)
        self.assertEqual(set(schema["properties"]["completion_scope"]["enum"]), {
            "mapping_only", "profile_generation", "application_integration"
        })
        self.assertEqual(set(schema["$defs"]["artifact"]["required"]), ARTIFACT_REQUIRED)
        self.assertEqual(set(schema["$defs"]["artifact"]["properties"]), ARTIFACT_REQUIRED | ARTIFACT_OPTIONAL)
        self.assertEqual(set(schema["$defs"]["stage"]["enum"]), {
            "source_preparation", "extraction", "consolidation", "classification",
            "mapping", "human_review", "generation", "technical_validation",
            "final_acceptance",
        })


if __name__ == "__main__":
    unittest.main()
