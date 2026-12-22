# Workflow entry point: framework → MeSyTo

This repository supports an auditable, reusable comparison of an external
repository or reporting framework with a pinned MeSyTo Metadata Model. Apply the
same workflow in a separate case/run directory for each target.

## Orchestration

Use [Build](.opencode/agent/build.md) as the end-to-end orchestrator. Preserve
the three specialized agents: metadata extraction, ontology mapping, and
SHACL/layout/application integration. Build owns source preparation, inventory
consolidation, provisional classification, artifact discovery, technical
progression, and recovery. Classification is not a fourth agent.

Stages exchange immutable artifacts through the [V1 handoff contract](contracts/workflow-handoff-v1.md)
and [JSON Schema](schemas/workflow-handoff-v1.schema.json). Validate each
envelope and its artifact hashes with `python3 contracts/validate_handoff.py`,
then run the relevant stage-specific checks. Read the [workflow guide](docs/workflow-user-guide.md)
for the short invocation, scope levels, outputs, review points, and recovery.

## Evidence and reproducibility

- Freeze and hash relevant sources and supporting materials before extraction;
  record source versions as stated or `not stated`, access dates, immutable
  snapshots/local copies, and provenance gaps. Pin MeSyTo model and guidance
  inputs separately before mapping.
- Preserve source assertions, scope, constraints, uncertainty, and file
  obligations separately. Use the canonical [metadata-extraction V3 schema](schemas/metadata-extraction-v3.md)
  and relevant format-specific skills. Never infer requirements, allowed values,
  versions, or runtime behavior from examples or static evidence.
- Keep machine classifications and mappings `proposed/unreviewed`. A passing
  technical check is not semantic approval. Require named human semantic review;
  require explicit approval of exact mapping artifacts before downstream
  generation; require final human acceptance for the requested completion scope.
- Record run IDs, repository revision, input/output hashes, prompts/settings,
  runtime/dependency versions, commands, working directories, validation results,
  review identity/decisions, and unavailable details. Preserve prior attempts and
  historical artifacts unchanged.
- Keep frozen evidence and the pinned MeSyTo baseline read-only. Write proposed
  model changes to review artifacts. Application changes require an explicit
  target/write scope and must follow the target application's deterministic
  generation conventions.

## Scope and completion

Build must distinguish a mapping-only benchmark from profile generation and
application integration. Mapping-only completion includes validated mapping
artifacts, semantic review, and final acceptance; it does not trigger SHACL or
application generation. When application integration is requested, completion
also requires generated SHACL, source-derived layout, integrated forms, accessible
application routes, and validated rendered behavior. Do not claim completion
while any deliverable required by the requested scope is missing or unvalidated.

Use the OOXML spreadsheet skill for OOXML workbooks and the MAGE-TAB skill for
IDF/SDRF sources. Build discovers paths, hashes, schemas, runtime prerequisites,
and documented generator/check commands from the workspace; ask the user only
when scope, authority, or a genuine blocker cannot be resolved from available
evidence. Do not start evaluation runs before the requested human review gate.
