---
name: consolidate-metadata-inventory
description: Use when combining completed metadata extraction run paths across sources or schema versions; preserve source field records, provenance, scope, disagreements, linked vocabulary/unit evidence, separate file requirements, and report missing or broken links without classifying fields.
---

# Consolidate metadata inventories

Combine completed extraction runs into a new, auditable inventory. The caller
must provide the input run directory paths and an output directory (or authorize
a new case-specific inventory directory). Treat paths as the complete input
set; do not silently add neighboring runs or follow references to other runs as
new sources unless the caller included them.

## Scope and invariants

- Read each input manifest and inspect its actual table headers before joining.
  Record the declared schema version; if it is absent, record `not stated` and
  separately note any repository-documented adapter/schema interpretation.
- Never rewrite, normalize in place, or delete source-run artifacts. Create a
  new inventory with its own manifest, invocation, validation, and output
  hashes.
- Preserve every primary field-source row and its original values, locator,
  source ID/family/version/hash, scope, source run, original record ID, table,
  and row number. Preserve an exact machine-readable copy of the input row
  (for example JSON in a TSV cell) when schemas differ. Do not merge records
  merely because labels, keys, or meanings look similar; source/run/record
  identity is part of the record.
- Separate source assertions from semantic work grouping. Where explicit source
  lineage establishes a stable field identity across rows, assign/retain that
  identity in a crosswalk and group the evidence for one downstream semantic
  search. Keep every distinct source assertion, context, locator, hash, and
  disagreement as its own record. Never deduplicate assertions, choose a
  preferred source, or infer stable identity from label similarity.
- Detect continuation/addendum runs. Keep carried-forward rows as lineage copies
  or supplement evidence, not as new primary field records when the parent run
  is also an input. Record the parent/copy relation explicitly. Do not discard
  the copied row payload.
- Preserve source requirements and their scope. Split `requirement_kind=data
  file` rows into a separate file-requirements table; never count a file
  obligation as a metadata field. Keep relationships and file/run fields at
  their source-stated scopes.
- Preserve every disagreement row without resolving it. Adapt differing
  disagreement headers to a common wrapper while retaining the complete
  original row. Keep unresolved statements in source tables/notes distinct
  from explicit disagreement records; do not invent agreement or disagreement.
- Join `units.tsv`, `vocabularies.tsv`, `value_terms.tsv`, atomic `constraints.tsv`
  assertions, bundled-vocabulary records, and any vocabulary-to-field link tables using exact source field or
  requirement IDs, scoped by their source run. Map those source IDs to a new
  stable inventory field-record ID and retain both IDs. Do not join by label
  alone. Bundled terms with no field link remain in the bundled inventory and
  are not broken links by design.
- Distinguish missing evidence from broken links. `missing` means the input
  schema/table or source assertion was absent; `broken` means a non-empty source
  key references no unique record in the supplied run set; `ambiguous` means a
  key resolves to multiple records. Record each with the source run, table,
  record ID, key, and reason. A field without a vocabulary or unit declaration
  is not automatically a broken link.
- Do not classify fields, harmonize concepts, infer units, resolve competing
  interpretations, or map to an ontology. Stop after consolidation and
  validation.

## Procedure

1. Read the caller-supplied run paths, manifests, sources, field and requirement
   tables, evidence, disagreements, and any available supplemental tables.
   Inventory each table's header and row count. Verify input paths exist and
   preserve each run's recorded hashes and provenance status as supplied.
2. Identify primary field records and continuation copies. Assign a unique
   inventory field-record ID to each primary source record. Preserve original
   record IDs and create explicit source-ID-to-inventory-ID crosswalks. Do not
   collapse duplicate field labels or records from separate sources.
3. Join each metadata requirement to its source field record using exact IDs
   and source-run context. Keep file requirements in a separate table. Audit
   all joins; never repair a mismatch by matching labels.
4. Collect vocabulary declarations, field-linked terms, packaged terms,
   and units from every supplied run schema. For legacy runs with inline value
   or vocabulary information but no normalized table, preserve the original
   row and record that evidence as embedded/un-normalized; do not manufacture
   a normalized assertion. Join each available evidence row to its field
   record by ID. Preserve vocabulary names, exact term labels/identifiers,
   locators, source hashes, and the distinction between bundled, UI-offered,
   validator-accepted, recommended, and example terms where the source records
   support those relations.
5. Normalize disagreement wrappers while retaining original row payloads and
   source links. Preserve other relevant supplements (for example conditional
   requirements, file-type inventories, granularity, archive coverage, and
   evidence) with their input table names and row provenance.
6. Produce a new inventory. At minimum include a manifest, invocation, primary
   field records, metadata requirements, separate file requirements, source
   records, preserved evidence/supplements, disagreements, vocabulary and unit
   evidence, a field-ID link audit, missing/broken-link report, and validation
   results. Use UTF-8 TSV with stable headers/IDs, strict row widths, and exact
   source cells; include original-row payloads when adapting schemas.
7. Validate primary field counts against the input manifests/tables, confirm
   continuation rows are accounted as copies, check requirement-kind separation,
   verify all ID joins and provenance links, reconcile copied source record
   counts, and report every missing, broken, or ambiguous link. Check that no
   input artifacts were modified and that no classification or mapping output
   was produced. Record commands, hashes, checks, limitations, and counts.

## Minimum report

Report input run paths and schema versions; primary field-record counts by run
and total; continuation-copy counts; metadata requirements and file obligations
separately; vocabulary declarations, linked value terms, packaged terms, and
unit records; disagreement rows; successful, missing, broken, and ambiguous
links; unresolved provenance/schema differences; validation outcome; and the
stop point. Never describe a consolidated field inventory as a classification
or reviewed result.
