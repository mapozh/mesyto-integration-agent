# Semantic-classification handoff contract

**Status:** reusable structural contract, derived from the established V1.0.0 classification checkpoint and table header. This contract defines the table/checkpoint adapter; it contains no case-specific expected classification answers.

## Stage boundary

The classifier consumes a validated consolidated V3 inventory and emits provisional domain classifications. It does not choose ontology properties, create annotations, or resolve source disagreements. Keep file requirements in the separate `file_requirements.tsv`. Every generated classification remains `proposed/unreviewed` until human review.

## `classifications.tsv`

The established V1 table header is retained exactly:

```text
classification_id	inventory_field_id	source_run	source_field_record_id	source_requirement_id	source_id	source_family	source_locator	source_evidence_quote	source_label	source_scope	source_granularity	proposed_domain	target_granularity	rationale	domain_definition_source	domain_definition_locator	classification_status	review_status
```

Use one row per primary metadata-field record. Preserve the inventory and source record IDs, evidence, locator, scope, and granularity from the consolidated input. Source hashes are inherited from and verified through the referenced inventory/checkpoint and run manifest because this established table has no row-level hash column. `proposed_domain` is the proposed semantic-domain category; its definition and category scheme version belong in the domain reference. `target_granularity` is a classification aid, not an ontology target. `domain_definition_source` and `domain_definition_locator` identify the category definition. Keep the category vocabulary open and versioned; leave insufficiently supported records unresolved.

Keep file obligations and input lineage in their own established tables:

```text
file_requirements.tsv: file_requirement_id	source_run	source_requirement_id	source_id	source_family	source_locator	source_evidence_quote	source_label	source_scope	requirement_status	conditions	source_url	accessed_utc	version_or_snapshot	source_row_payload
input_accounting.tsv: accounting_id	input_table	input_row_id	source_run	source_id	source_locator	disposition	output_record_id	accounting_status
uncertainties.tsv: uncertainty_id	inventory_field_id	issue	readings	evidence	impact	reviewer_question	resolution_status
```

For each primary metadata-field row, one input-accounting row joins `input_row_id` to `inventory_field_id` and `output_record_id` to `classification_id`; retain matching source run, source ID, and locator. File requirements remain separate and are never assigned a classifier row or ontology-property target.

## Ontology Mapping Agent adapter

The existing Ontology Mapping Agent's V1 output consumes `classification_id`, `inventory_field_id`, source identity/evidence fields, `prior_classification`, and `proposed_classification`. Copy `classification_id` and `inventory_field_id` exactly. Populate the mapping row's `proposed_classification` from `classifications.tsv.proposed_domain`; use `not specified` for `prior_classification` unless the current invocation supplies one. Preserve `target_granularity`, source granularity, scope, evidence, and file requirements in the mapping handoff; do not convert them into a target-property decision.

`classifications.tsv` is the classifier input to mapping. The Mapping Agent's own `classification_review.tsv` is a separate mapping-stage output and must not overwrite or replace the classifier table.

## `classification_checkpoint.json`

The checkpoint uses the established V1.0.0 key structure. Its required shape is:

```json
{
  "checkpoint_schema_version": "1.0.0",
  "checkpoint_id": "<new stable identifier>",
  "run_id": "<new run identifier>",
  "stage": "semantic_classification",
  "status": "<status>",
  "classification_checkpoint_status": "<status>",
  "input_inventory": {
    "path": "<path>",
    "checkpoint_path": "<path>",
    "checkpoint_sha256": "<sha256>",
    "inventory_status": "<status>"
  },
  "domain_reference": {
    "path": "<path>",
    "version": "<scheme version>",
    "sha256": "<sha256>",
    "definitions": ["<stable definition identifier>"]
  },
  "validation_report": {"path": "<path>", "sha256": "<sha256>", "status": "<status>"},
  "outputs": {
    "classifications.tsv": {"path": "<path>", "sha256": "<sha256>"},
    "file_requirements.tsv": {"path": "<path>", "sha256": "<sha256>"},
    "input_accounting.tsv": {"path": "<path>", "sha256": "<sha256>"},
    "uncertainties.tsv": {"path": "<path>", "sha256": "<sha256>"},
    "missing-inputs.md": {"path": "<path>", "sha256": "<sha256>"},
    "invocation.md": {"path": "<path>", "sha256": "<sha256>"},
    "validation.md": {"path": "<path>", "sha256": "<sha256>"},
    "manifest.md": {"path": "<path>", "sha256": "<sha256>"}
  },
  "counts": {
    "primary_fields": 0,
    "classification_status": {"<status token>": 0},
    "file_requirements": 0,
    "field_lineage_records_accounted_for": 0,
    "requirement_lineage_records_accounted_for": 0,
    "input_link_defects": {"missing": 0, "broken": 0, "ambiguous": 0},
    "unresolved_classifications": 0,
    "supporting_inventory_link_audit_rows": 0,
    "supporting_inventory_supplement_rows": 0
  },
  "unresolved_items": [
    {"inventory_field_id": "<inventory identifier>", "uncertainty_id": "<uncertainty identifier>", "status": "<status>"}
  ],
  "human_review": {"status": "pending", "reviewer": null, "decision_date": null},
  "review_status": "proposed/unreviewed",
  "next_stage": "ontology_mapping",
  "mapping_status": "not_started",
  "handoff_status": "<status>",
  "approval": false
}
```

The placeholder values are schema examples, not run data. Only the artifacts
declared by this contract are required for the classification handoff. The
generic envelope/hash validator is `contracts/validate_handoff.py`; it does not
replace the stage-specific checks below. No independent executable
classification-row validator is currently part of this contract. Classification
remains Build-owned and provisional.

## Compatibility validation

Before a mapping handoff, validate all three exact TSV headers and row widths,
unique classification and inventory-field IDs, complete source/evidence
references, separate file-requirements and input-accounting artifacts, matching
checkpoint/file hashes, and the generic V1 workflow handoff. Require
`approval=false` and `review_status=proposed/unreviewed` for machine-produced
classifications. A structurally valid provisional classification permits the
mapper to search and propose; it does not approve any semantic mapping. The
Mapping Agent invocation must point to this checkpoint, the same consolidated
inventory and file-requirements table, the pinned ontology, and the approved
annotation-guideline candidate. Human semantic review and approval of the
resulting mapping inputs are required before SHACL/layout generation.
