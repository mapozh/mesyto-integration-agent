---
name: inspect-mage-tab
description: Use when source material uses MAGE-TAB, an Investigation Design Format (IDF), or a Sample and Data Relationship Format (SDRF), including documented extensions or dynamic fields.
---

# Inspect MAGE-TAB, IDF, and SDRF

Use this skill when MAGE-TAB, IDF, or SDRF files, templates, documentation, or
implementations are in the supplied scope. It is format-oriented and
repository-independent; it does not assert requirements for any repository.

## Establish source and profile context

1. Freeze and hash each supplied specification, template, example, validator,
   and implementation resource independently. Record version as stated (or
   `not stated`), access date, snapshot/local copy, and the requested profile or
   workflow. Do not infer a format version from a consuming tool.
2. Inventory relevant files, worksheets/tables/sections, schema declarations,
   profile guidance, validators, and import/export paths before declaring
   coverage. Separate normative specification, profile-specific guidance,
   examples, and implementation behavior.
3. Verify runtime tools and dependencies before use. Record unavailable parsers
   or validators and continue with source-grounded static inspection only when
   valid; do not install dependencies without authorization.

## Inspect structures and relationships

- For IDF, inspect the exact row/column and term source context for investigation,
  study, assay, protocol, publication, contact, design, and factor information
  that is actually present in scope.
- For SDRF, preserve column headers and row/cell locators, including
  `characteristics[...]`, `factor value[...]`, `parameter value[...]`, `comment`
  columns, file/run identifiers, and sample-to-assay/file relationships where
  present. Keep the value referent, record key, source granularity, and table
  repetition distinct.
- Read the associated documentation and implementation for explicitly
  documented extensible/dynamic metadata structures, characteristic/value
  columns, and format-specific constraints. Record the precise source statement
  and supported scope. Do not infer an unlimited field set, invent dynamic field
  names, or treat a format feature as a repository requirement without evidence.
- Where labels or columns are declared through a term-source block, preserve
  source name, accession/identifier, and exact field/value role separately.
  Distinguish vocabulary-level association from term-level correspondence.
- Record conditionality, cardinality, datatype, constraints, and normative force
  only as stated. Keep examples and defaults separate from allowed or mandatory
  values.

## Output and handoff

Write source-backed observations to the canonical V3 extraction artifacts and
link evidence IDs to coverage rows. Keep independent documents and assertions
separate even when they share a stable field identity. If the identity is
established by explicit lineage, group it for downstream semantic work without
discarding source records or disagreements. Report unchecked or ambiguous format
areas and stop at extraction; do not classify or map ontology properties.
