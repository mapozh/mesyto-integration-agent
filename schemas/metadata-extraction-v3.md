# Metadata-extraction schema V3

This is the canonical schema for new metadata-extraction runs. It is shared by
the reusable agent at `.opencode/agent/metadata-extraction.md` and the run
requirements in `AGENTS.md`. `AGENTS.md` provides the exact `requirements.tsv`
header; this document defines the supporting normalized tables and interpretation
rules. New run manifests must record `schema_version: V3`.

## V3 extraction rules

- Copy source descriptions verbatim, with source version and exact field/page
  locator. Join visual line wraps only when necessary to store one TSV cell; do
  not correct source spelling. An absent description is an empty cell with
  `description_status=absent from inspected material` and a documented search
  scope. An unreadable/unverified description is also empty, with the reason.
- Use the literal `not specified` for every source-silent attribute, including
  units, allowed-value status, vocabulary name/identifier/version, field
  identifier, and examples. Do not treat a blank as unspecified except for the
  description rule above.
- Distinguish a field key/header/property/member identifier from identifiers of
  values allowed in the field. A CV accession or ontology IRI identifying a
  *value* belongs in `value_terms.tsv`; it must never be copied into the field
  identifier slot. Vocabulary identity is separately recorded in
  `vocabularies.tsv`. Do not mint or resolve identifiers that the source does
  not state.
- Distinguish source-stated allowed values from recommended values, examples,
  format examples, UI defaults and implementation observations. Phrases such as
  “such as” and “e.g.” are not evidence of an exhaustive allowed-value set.
  Preserve the source's normative force and locator for each atomic value.
- Preserve source-defined constraint behavior and force. Do not normalize a
  recommendation, prohibition, requirement, optionality, or implementation
  observation into a generic restriction. When constraints are present, record
  one assertion per row in the supplemental `constraints.tsv` table, preserving
  its verbatim text, scope, conditions, enforcement context, evidence, and
  interpretation status. The primary `constraints` field remains a concise
  source-grounded summary and must link to the atomic evidence rows.
- Record source-stated units only. Do not infer units from a field label, sample
  value, scientific convention, or implementation. Record `not specified` when
  the inspected source is silent.
- Keep `requirements.tsv` one-record-per-requirement and retain its required
  `source_family` and `requirement_kind` distinction. Supplemental tables must
  join to it with `requirement_id`; use a separate record per source for
  source-specific field assertions.
- Keep four different notions separate: `value_describes` states the semantic
  referent of a field value; `record_key` states how the row/record carrying the
  value is identified; `source_granularity` states the level of the requirement;
  and `tabular_repetition` states how values/rows repeat in the source format.
  `granularity_evidence_reference` points to the exact supporting row in
  `evidence.tsv`; it is not itself a granularity interpretation.
- For archive-wide extraction, create `coverage.tsv` before finalizing field
  records. Inventory all relevant screens, routes/workflows, resources,
  validators, and import/export paths. Include relevant components and
  unresolved/unchecked candidates, with evidence for relevance and inspection
  status. Reconcile every saved requirement/field to coverage rows and every
  checked component to its discovered field/evidence IDs. List unchecked or
  partially checked areas in `validation.md`; do not claim archive-wide coverage
  while relevant components remain unchecked.
- Keep terms discovered in bundled vocabulary files/resources in
  `bundled_vocabulary_terms.tsv`, separate from `value_terms.tsv`. Bundle
  presence alone does not establish that a term is accepted by a field validator
  or normative source. Add an accepted-value row only when independent evidence
  explicitly supports acceptance, and cite that acceptance evidence separately.
  If the archive inventory finds no bundled vocabulary resource, retain a
  header-only `bundled_vocabulary_terms.tsv` and cite the inventory result in
  coverage/validation rather than inventing terms.

## Required V3 table headers

All files are UTF-8 TSV with a single header row, stable unique IDs, and exact
column counts. In the following header strings, the visible `\t` sequence means
one literal tab separator in the generated TSV. Use these exact headers:

```text
requirements.tsv: id\tsource_family\trequirement_kind\tscope\tlabel\tdefinition\trequiredness\tconditions\tvalue_rules\tevidence_quote\tsource_url\taccessed_utc\tversion_or_snapshot\tlocator\tinterpretation_status\tfield_identifier\tfield_identifier_kind\tsource_stated_units\tunit_status\tallowed_values_status\tvocabulary_names\tvocabulary_identifiers\texample_values\texample_status\trecord_key\trecord_key_kind\trecord_key_evidence_reference\tvalue_describes\tsource_granularity\ttabular_repetition\tgranularity_status\tgranularity_evidence_reference
field_identifiers.tsv: id\trequirement_id\tsource_id\tidentifier\tidentifier_kind\tevidence_quote\tsource_url\taccessed_utc\tversion_or_snapshot\tlocator\tsource_hash
units.tsv: id\trequirement_id\tsource_id\tunit_name\tunit_identifier\tunit_identifier_kind\tunit_status\tevidence_quote\tsource_url\taccessed_utc\tversion_or_snapshot\tlocator\tsource_hash
vocabularies.tsv: id\trequirement_id\tsource_id\tvocabulary_name\tvocabulary_identifier\tvocabulary_identifier_kind\tvocabulary_version\tvalue_role\tevidence_quote\tsource_url\taccessed_utc\tversion_or_snapshot\tlocator\tsource_hash
value_terms.tsv: id\trequirement_id\tsource_id\tvalue_role\tvalue_label\tvalue_identifier\tvalue_identifier_kind\tvocabulary_id\tvocabulary_name\tvocabulary_identifier\tvocabulary_version\tevidence_quote\tsource_url\taccessed_utc\tversion_or_snapshot\tlocator\tsource_hash\tinterpretation_status
coverage.tsv: id\tsource_id\tcomponent_kind\tcomponent_identifier\troute_or_workflow\trelevance_status\trelevance_evidence_quote\trelevance_locator\tinspection_status\tinspection_method\tfield_requirement_ids\tevidence_ids\tsource_hash\tnotes
bundled_vocabulary_terms.tsv: id\tsource_id\tvocabulary_name\tvocabulary_identifier\tvocabulary_identifier_kind\tvocabulary_version\tterm_label\tterm_identifier\tterm_identifier_kind\tresource_locator\tevidence_quote\tsource_hash\tinspection_status
constraints.tsv: id\trequirement_id\tsource_id\tconstraint_kind\tconstraint_text\tenforcement_scope\tconditions\tevidence_quote\tsource_url\taccessed_utc\tversion_or_snapshot\tlocator\tsource_hash\tinterpretation_status
evidence.tsv: id\trequirement_id\tfield_group\tsource_id\tsource_family\tsource_version\tevidence_type\tevidence_quote_or_observation\tlocator\tsource_hash
fields.tsv: id\tfield_group\tsource_id\tsource_family\tsource_version\tlocator\tevidence_quote\tlabel\tkey\tfield_identifier\tfield_identifier_kind\tdescription\tdatatype\trequiredness\tconditions\tallowed_values\tallowed_values_status\tconstraints\tcardinality\tdependencies\tapplicability\tsource_stated_units\tunit_status\tvocabulary_names\tvocabulary_identifiers\texample_values\texample_status\trecord_key\trecord_key_kind\trecord_key_evidence_reference\tvalue_describes\tsource_granularity\ttabular_repetition\tgranularity_status\tgranularity_evidence_reference\tdescription_status\tdescription_locator\tdescription_search_scope\tinterpretation_status\treview_status\tsource_hash
```

Existing output tables remain required where relevant: `sources.tsv`,
`evidence.tsv` (with stable evidence IDs and a `requirement_id` join),
`disagreements.tsv`, `missing-inputs.md`, `manifest.md`,
`invocation.md`, and `validation.md`. Case-specific inventories (for example
`supported_file_types.tsv`, `conditions.tsv`, and `granularity.tsv`) may be added;
they do not replace the field/value/unit/vocabulary distinctions above.
For archive-wide scope, `coverage.tsv` and `bundled_vocabulary_terms.tsv` are
required, even when categories are recorded as unchecked or not applicable.

## Field semantics and statuses

- `field_identifier` / `identifier` is source evidence for how the field itself
  is named or identified (for example a column key, XML element, serialized
  property, or Java member). `field_identifier_kind` describes that source form.
  Keep the exact source `label` and `key` separately if the source distinguishes
  them. If no separate identifier is stated, use `not specified`; do not assume a
  display label is an identifier unless the source uses it as one.
- `source_stated_units` is the verbatim unit or `not specified`. `unit_status`
  is one of `stated`, `not specified`, `ambiguous`, or `unverified`; detailed
  labels/accessions/locators go in `units.tsv`. A source may state unitless or
  dimensionless explicitly; record that wording as stated rather than treating
  it as missing.
- `allowed_values_status` must say whether values are explicitly allowed,
  conditionally allowed, recommended, enumerated with unclear force,
  unrestricted/open, not specified, or unverified. Do not collapse
  recommendations into allowed-value restrictions.
- `vocabulary_names` contains only source-named vocabulary names. In
  `vocabulary_identifiers`, record only vocabulary-level accessions/IRIs stated
  by the source. Term accessions belong in `value_terms.tsv`'s
  `value_identifier`, never in the field identifier or vocabulary-identifier
  column. Use `not specified` for absent identifiers and versions.
- `value_terms.tsv.value_role` is one of `allowed`, `conditionally allowed`,
  `recommended`, `example`, `format example`, `illustrative example`, or
  `other`. Record one atomic value per row. `value_identifier_kind` distinguishes
  a source accession, URI/IRI, enum/key, literal, or `not specified`. Source
  examples remain example rows even when they resemble controlled terms.
- `example_values` and `example_status` contain examples only. Do not repeat an
  example as an allowed value unless the source separately and explicitly
  establishes that it is allowed.
- `record_key` identifies the row/entity on which a value is recorded, not the
  field key and not the biological/technical referent. `value_describes` states
  what the value describes. `tabular_repetition` describes layout/repetition.
  These columns must not be used interchangeably. `record_key_evidence_reference`
  and `granularity_evidence_reference` point to evidence IDs, not copied
  interpretations; record `not specified` if the source gives no evidence.
- `coverage.tsv` uses `component_kind` values `screen`, `route/workflow`,
  `resource`, `validator`, `import path`, and `export path` (or a more specific
  source-grounded subtype). `relevance_status` is `relevant`, `not relevant`, or
  `unresolved`; `inspection_status` is `checked`, `partial`, `unchecked`, or
  `not applicable`. Record one row per identified component. If an inventory
  category has no observed component, record the category-level inventory check
  and evidence rather than silently omitting that category. Join lists in
  `field_requirement_ids` and `evidence_ids` with semicolons; use `not specified`
  when no fields/evidence are associated.
- `bundled_vocabulary_terms.tsv` has no acceptance-status field by design. Its
  presence means only “found in a bundled resource”; accepted-value semantics
  require a separate `value_terms.tsv` row backed by direct validator or
  normative evidence. A header-only table is valid when a complete resource
  inventory finds no bundled terms.
- `constraints.tsv.constraint_kind` uses source-supported distinctions such as
  `requirement`, `prohibition`, `restriction`, `recommendation`, `optionality`,
  `implementation behavior`, or `unresolved`; retain the source's own wording in
  `constraint_text` and `evidence_quote`. These categories preserve evidence and
  do not authorize translation into runtime validation behavior.
- For an attribute that is source-silent, the V3 field tables use `not specified`
  and cite the field block/search evidence. For an absent description only, use
  the empty description cell and the required description-status/search-scope
  evidence.

## Audit of the two existing PDF runs

The following runs are historical V1 outputs. They remain byte-for-byte
unchanged; their validation records and hashes continue to describe their
original schemas. The V3 contract applies to new runs and any separately
requested rerun, not as a silent rewrite:

  | Historical run | Existing schema | V3 additions needed |
| --- | --- | --- |
| `cases/pride/runs/2026-12-04T184105Z/` (§2.3 Project Metadata) | `requirements.tsv` has 15 columns; `fields.tsv` has 27 columns. | `value_rules` and `allowed_values` mix statuses and evidence; examples are not independently typed; source-stated units/status are absent; field identifiers are duplicated as `key` without identifier kind; vocabulary names and vocabulary IDs/IRIs are not separate; term accessions appear embedded in free text; `value_describes`, record key, and granularity evidence references are absent. |
| `cases/pride/runs/2026-12-05T133954Z/` (§§2.4–2.5) | `requirements.tsv` has 15 columns; `fields.tsv` has 27 columns, with separate `supported_file_types.tsv`, `conditions.tsv`, and `granularity.tsv`. | File formats/examples can be conflated with permitted values; field keys and term identifiers are not separately normalized; units/status are absent; vocabulary names, vocabulary-level IDs/IRIs, term accessions, and versions are not separately represented; `value_describes`, record-key fields, and evidence-ID references for granularity are absent. Existing granularity and COMPLETE/PARTIAL evidence remain useful historical data but are not retroactively converted to V3 references. |

The original descriptions and locators remain the historical source records. Do
not fill their missing V3 columns retroactively from assumptions. A future
rerun must copy the frozen input to a new run, re-extract each statement with
V3 evidence and locators, and compare the old and new records without replacing
the historical files.

## Validation requirements

For every V3 run, verify exact headers and row widths, unique IDs, joins from
supplemental records to requirements, non-empty evidence and precise locators for
each source-stated unit/vocabulary/value/identifier, explicit `not specified`
statuses when absent, and description rules. Verify that value accessions are
not recorded as field identifiers, examples are never counted as allowed values
without independent normative evidence, and the number/order of source headings
and requirements reconciles against the frozen input. Check record keys,
`value_describes`, source granularity, tabular repetition, and granularity
evidence references as separate attributes. For archive-wide extraction, validate
coverage inventory and links, count checked/partial/unchecked/not-applicable
components by required category, and enumerate every unchecked or partially
checked area in the report. Verify bundled vocabulary records are separate and
never implicitly treated as accepted values. Record unresolved interpretations
without silently deciding them.
