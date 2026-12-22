# Provisional semantic-classification contract

## Purpose and responsibility

This contract defines the provisional domain-classification step performed by
Build between inventory consolidation and ontology mapping. It does not add a
fourth agent. Classification organizes semantic search; it does not decide the
ontology target, approve a mapping, or resolve source disagreements. Use
`classification-handoff.md` for the established `classifications.tsv` and
checkpoint adapter. Use the generic workflow envelope in
`schemas/workflow-handoff-v1.schema.json` for stage discovery and validation.

## Repository-independent domain distinctions

Classify a metadata field according to the meaning of its value and its role in
the source context, not its label alone. Use a named, versioned domain reference
supplied by the caller when available. The following distinctions are minimum
interpretive guidance, not a closed ontology or mandatory category vocabulary:

- **Scientific concept:** a value about a study, biological/technical entity,
  experimental design, exposure, assay, measurement, analysis, or result.
- **Administrative/record-management concept:** identifiers, contacts,
  accessions, submission state, ownership, or other operational records.
- **Format/schema concept:** a format version, column/header identifier,
  serialization directive, or term-source registration that structures a data
  representation rather than describing the scientific entity itself.
- **Relationship/structural concept:** a link between entities, records, samples,
  assays, files, runs, or source objects; preserve direction and endpoint scope.
- **Unresolved:** available evidence does not establish a safe domain, competing
  interpretations remain material, or the definition/scope is missing.

Further domain labels are permitted when the supplied reference defines them.
Keep repository/workflow context as an applicability annotation, not a semantic
domain. A word shared by two field labels does not establish equivalent meaning.
Separate scientific concept from administrative or serialization role even when
both are represented in one source document.

## Identity, evidence, and output rules

- Preserve one classification row per primary source-field record and exact source
  IDs, scope, granularity, evidence quote, locator, and source hash lineage.
- When several records share an explicitly established stable field identity,
  organize one semantic-search group for efficiency but retain every source
  assertion, its context, and all disagreements. Do not merge records by label
  similarity or overwrite distinct definitions.
- Classifications are `proposed/unreviewed`. Mark unsupported or disputed
  records unresolved and enter the uncertainty in `uncertainties.tsv`.
- Classification is not a property mapping: never put a target IRI, annotation,
  equivalence claim, or approval in the classification artifact.
- Keep data-file delivery requirements separate from field classifications and
  property-mapping counts. Preserve relationship-, sample-, file/run-, and
  submission-level scopes.
- Use only the domain reference and evidence named in the current run. Do not
  use historical experimental answers as expected outcomes.

## Handoff boundary

Before mapping, validate the exact classification header, row widths, unique
classification and inventory-field IDs, complete source/evidence references,
file-requirement separation, input accounting, checkpoint hashes, and the
Mapping Agent adapter fields in `classification-handoff.md`. A structurally
valid provisional classification is sufficient for technical mapping
progression; human semantic review and approval are required before downstream
generation, not to let the mapper search and propose. No agent classification is
human approval.
