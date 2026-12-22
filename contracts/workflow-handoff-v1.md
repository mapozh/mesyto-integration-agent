# Workflow handoff contract V1

**Canonical machine schema:** [`schemas/workflow-handoff-v1.schema.json`](../schemas/workflow-handoff-v1.schema.json)

**Validator:** [`validate_handoff.py`](validate_handoff.py) (Python standard
library only)

Every stage handoff is an immutable `handoff.json` at
`<run-root>/stages/<stage>/<attempt>/handoff.json`. Paths in artifact records
are relative to `<run-root>`. Each input/output names a stable `artifact_id`,
its role, media type, and verified SHA-256. A new attempt writes new files and
links to the superseded `stage_id`; do not overwrite a prior handoff or output.

Every handoff declares `completion_scope`: `mapping_only`,
`profile_generation`, or `application_integration`. The final completed handoff
must include the standard artifact roles defined below. All listed artifacts are
referenced from its verified inputs or outputs.

## Stage and authority semantics

`stage` is one of `source_preparation`, `extraction`, `consolidation`,
`classification`, `mapping`, `human_review`, `generation`,
`technical_validation`, or `final_acceptance`.

- `validation` records technical contract results (`pass`, `partial`, `fail`,
  `not_run`) and the report artifact.
- `technical_progression.eligible` records whether the next technical action is
  allowed by validated inputs and the authorized scope. It is not semantic
  approval.
- `review.semantic_status` and `review.final_acceptance_status` independently
  record human decision state. A decision marked approved/accepted must link a
  review artifact in `decision_artifact_ids`; the linked record must state the
  named reviewer, UTC decision date, decision, rationale, evidence IDs, and exact
  reviewed artifact hashes.
- `status: review_required` pauses for human review; it is not a technical
  failure. `blocked` is reserved for a missing prerequisite, unavailable
  authority, invalid input, or genuine scope blocker. Routine stage coordination
  is not a blocker.
- `next_stage` identifies the next stage or is `null` at completion. `blockers`
  states the specific issue and required action. `supersedes_stage_id` preserves
  the attempt lineage.

The mapping stage may consume validated provisional classifications and emit
unreviewed proposals. Its handoff must stop at `human_review`. The generation
stage requires a human-approved semantic review linked in its input artifacts.
Final acceptance is a separate human decision after technical and rendered
interface checks. No machine handoff can grant approval.

## Scope-dependent completion roles

The final `status: completed` handoff must be at `final_acceptance`, contain an
accepted human final decision, and include every artifact role for its scope:

- `mapping_only`: `mapping_package`, `semantic_review_record`,
  `mapping_validation_report`, `final_acceptance_record`.
- `profile_generation`: all mapping-only prerequisites plus `generated_shacl`,
  `source_derived_layout`, and `technical_validation_report`.
- `application_integration`: mapping package and human reviews plus
  `generated_shacl`, `source_derived_layout`, `integrated_forms`,
  `accessible_application_routes`, `rendered_behavior_validation`, and
  `technical_validation_report`.

The application-integration artifacts must identify the target repository and
branch and link exact generated paths/hashes. `accessible_application_routes`
records route registration and reachability in the supported runtime;
`rendered_behavior_validation` records the rendered forms and behavior checks.
`mapping_package` is an index/manifest of the complete validated mapping and
evidence outputs; generated-output roles may likewise be manifests when a stage
produces multiple files. `integrated_forms` must identify integrated target files
and hashes. Build verifies each referenced target output and applies the
scope-specific checks before allowing the final handoff.

## Validate and discover

From the repository root:

```sh
python3 contracts/validate_handoff.py --run-root <run-root> \
  <run-root>/stages/<stage>/<attempt>/handoff.json
```

The validator checks envelope keys/types/enums, stage gate invariants, artifact
ID links, safe run-root-relative paths, file existence, and every declared input
and output SHA-256. It does not interpret scientific semantics or prove the
authenticity of a reviewer. Build must also validate the stage-specific data
contract (for example exact TSV headers, row joins, source locators, source and
ontology pins, and separate file obligations), and inspect the linked human
decision record before treating a decision as approved.

Build discovers handoffs only within the current run root, matching workflow ID,
run ID, stage, and attempt. Multiple competing valid attempts without an explicit
supersession link are ambiguous and block that transition. Do not select a
historical case artifact because its filename or contents look similar.
