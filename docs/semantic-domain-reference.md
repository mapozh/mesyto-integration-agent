# MeSyTo semantic-domain reference — benchmark candidate

**Purpose:** orient ontology review using only the reconstructed MMM's general semantic structure and the MeSyTo publication's model-design discussion. This is not a field classification, mapping, or profile decision.

## Pinned sources

1. Reconstructed MMM input: `../inputs/mesyto.geo.benchmark.ttl`, SHA-256 `46760baa9fc0adc890d80cdc52009af54f4897029e7f096167ef1e892f779684` (3,386 RDF triples). External semantic references and non-GEO vocabulary associations present in that graph are retained; they have not been dereferenced.
2. MeSyTo publication copy: *From Lab Notes to Linked Data: MeSyTo for Ontology-Driven Metadata in Toxicological Omics*, local PDF SHA-256 `213338ece1651cbacad5c607d49f036717867727fca24215c3bb382d2b0591f6`. The inspected PDF does not state a publisher version; its PDF creation timestamp is not treated as a publication version. Locators used here: §3.1, p. 11; Figure 3 (A–B), p. 12; the general SHACL/SKOS description in §3.2, p. 11.

The publication's reported model counts describe its own version and are not counts for this reconstructed input.

## Model-level semantics

The publication describes the MMM as an OWL/RDF semantic model: classes organize metadata domains, and data properties express metadata concepts within that structure (§3.1, p. 11; Figure 3, p. 12). The model is not an instance-data repository. Validation and user-facing forms are downstream layers rather than replacements for the shared semantic model.

The paper presents three broad areas: toxicological-experiment descriptors, omics-technology descriptors, and data-analysis descriptors. It describes SHACL as the validation layer and SKOS as the representation for reusable controlled vocabularies (§3.2, pp. 11–14). A property definition, a vocabulary association, and a validation rule therefore answer different questions and should not be treated as interchangeable evidence.

## Current MMM hierarchy

The following class labels and hierarchy are present in the reconstructed MMM. IRIs use the base `https://w3id.org/mesyto/ontology#`.

| Class IRI local name | MMM label | Structural role |
|---|---|---|
| `TERM` | Toxicology Experiment Reporting Module | Top-level toxicological-experiment domain; has nine direct thematic subclasses. |
| `DARM` | Data Analysis Reporting Module (DARM) | Top-level data-analysis domain; has six direct thematic subclasses. |
| `RNA-seq` | RNA Seq and Targeted RNA-Seq Data | Omics-technology domain; has seven direct thematic subclasses. |
| `Proteomics` | Mass Spectrometry Proteomics | Omics-technology domain; has six direct thematic subclasses. |
| `Metabolomics` | Mass Spectrometry Metabolomics | Omics-technology domain; has seven direct thematic subclasses. |

The labels and class relations above come from `rdfs:label` and `rdfs:subClassOf` in the reconstructed input. At the top level, properties are generally organized on thematic classes rather than declared directly on these module classes.

## RNA-sequencing domain

The `RNA-seq` class has the following direct subclasses in the reconstructed MMM:

| Class IRI local name | MMM label, when present |
|---|---|
| `rnaseq.experimentalDesign` | Transcriptomics Experimental Design |
| `rnaseq.technology` | Technology |
| `rnaseq.protocols` | RNA-seq Protocols |
| `rnaseq.sampleAttributes` | No `rdfs:label` present |
| `rnaseq.dataNormalisation` | Data Normalisation |
| `rnaseq.postNormalisationDataFiltering` | Post-Normalisation Data Filtering |
| `rnaseq.rawDataAnalysis` | Analysis of Raw Data |

`RNAProcessing` is a child of `rnaseq.experimentalDesign`. These are structural groupings, not a classification of GEO workbook fields. Consult the class and property IRIs, hierarchy, domain, range, definitions, and external references in the pinned RDF graph when assessing a specific concept.

## Evidence boundaries

- Use publication §3.1 and Figure 3 for the high-level model design and module organization; use §3.2 for the separation between semantic model, validation, vocabularies, and form presentation.
- Use the reconstructed MMM itself for exact class/property definitions and RDF relationships.
- Do not infer a source-field mapping, requiredness, allowed values, or profile annotation from this summary. Those require the frozen source evidence and the exact ontology statements.
- This reference intentionally contains no source-to-property crosswalk or repository-specific annotation values.
