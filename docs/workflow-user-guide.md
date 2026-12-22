# End-to-end workflow guide

This guide describes a reusable process for comparing any repository or
reporting framework with a pinned MeSyTo Metadata Model. Build is the workflow
orchestrator; three specialized agents own extraction, ontology mapping, and
SHACL/layout generation. All stage exchanges use the V1 handoff contract. This
guide describes a manually orchestrated, agent-assisted workflow; it does not
claim that a one-command extraction or mapping CLI exists.

## Invocation template

The user supplies the target, intended scope, coverage, and any write authority
that cannot be inferred. Build discovers technical details from the workspace;
do not make routine paths, hashes, tools, versions, schemas, or commands a user
prerequisite.

```text
Compare <target repository/framework> with the pinned MeSyTo Metadata Model.
Completion scope: <mapping_only | profile_generation | application_integration>.
Coverage: <requested sources/routes/fields, or all relevant requirements>.
Write authority: <new run artifacts only | explicit target repository/path scope>.
Use Build to discover and verify inputs, schemas, intermediate manifests,
runtime prerequisites, and documented generator/check commands. Preserve frozen
evidence and the MeSyTo baseline. Stop for named human semantic review,
necessary approval, final acceptance, or a genuine blocker.
```

## Preconditions and stage outputs

1. **Preflight and source preparation.** Build discovers and verifies documents, supporting
   guidance, templates, schemas, validators, code/resources, and runtime
   prerequisites relevant to the requested scope. Record source URLs, UTC access
   dates, stated versions, immutable snapshots/frozen copies, and verified hashes.
   Record MeSyTo source/revision/hash separately. Record the selected route and
   workflow before assessing completeness. Report unresolved context and source
   gaps; do not call the inventory complete while relevant sources remain
   unchecked. Discover generator commands, schemas, and intermediate manifests
   from repository documentation/configuration; ask the user only for scope,
   authority, or a genuine blocker.
2. **Extraction.** The Metadata Extraction Agent emits V3 field/requirement,
   evidence, coverage, identifier, unit, vocabulary, value-term, disagreement,
   and applicable atomic constraint artifacts. Use the OOXML skill for workbook
   sources and the MAGE-TAB skill for IDF/SDRF sources. Preserve independent
   source assertions, scope, source force, and exact locators.
3. **Consolidation.** Build uses the consolidation skill on exactly the supplied
   runs. Explicit stable field identity may group evidence for later semantic
   search, but does not collapse assertion rows, disagreements, source provenance,
   or file obligations.
4. **Classification.** Build emits provisional semantic domains under
   `contracts/semantic-classification.md` and the established classification
   adapter. Keep scientific, administrative, format/schema, relationship, and
   unresolved concepts distinct where evidence supports those categories.
   Classification is not ontology mapping and does not require an additional
   agent.
5. **Ontology mapping.** The Mapping Agent receives validated inventory and
   classification handoffs, the exact frozen ontology, and annotation guidance.
   It searches relevant modules and descriptions, proposes reuse/addition/no
   match/unresolved outcomes, and emits mapping/evidence/uncertainty artifacts.
   Machine output remains proposed and unreviewed.
6. **Human semantic review and approval.** A named reviewer inspects the exact
   source/model evidence, mappings, uncertainties, positive and negative examples,
   and any proposed model extensions. Record identity, UTC date, decision,
   rationale, evidence IDs, and reviewed artifact hashes. Build never supplies
   semantic approval.
7. **Layout and SHACL generation.** For profile generation or application
   integration, after explicit approval of the exact inputs,
   the SHACL Generation Agent uses the target application's existing deterministic
   pipeline. Layout is a separate artifact based on source UI structure, order,
   relationships, and repeatability; mapping reporting context does not determine
   visual navigation. Existing generation-script adaptation is allowed only
   within the invocation's explicit target path/branch authorization. Skip this
   stage for a mapping-only benchmark.
8. **Technical validation and final acceptance.** Validate RDF/SHACL structure,
   architectural placement, naming and hierarchy, source traceability, constraint
   behavior, deterministic regeneration, layout order/relationships, registered
   profile regressions, and the rendered interface. A passing validator is not
   human acceptance. A named human reviews rendered behavior, usability findings,
   exceptions, and evidence and records final acceptance or rejection. For
   application integration, the required outputs are generated SHACL,
   source-derived layout, integrated forms, accessible application routes, and
   validated rendered behavior; completion requires evidence for all five.

## Scope-dependent completion

- **Mapping-only benchmark:** validated mapping artifacts, named human semantic
  review, and final human acceptance. It does not require or imply SHACL, layout,
  forms, or application route generation.
- **Profile generation:** approved mapping inputs, generated SHACL,
  source-derived layout, technical validation, and final acceptance. Integrated
  forms/routes are outside scope unless requested.
- **Application integration:** approved mapping inputs plus generated SHACL,
  source-derived layout, integrated forms, accessible application routes, and
  validated rendered behavior. Do not report completion if any deliverable or
  its validation is missing.

Each stage writes immutable artifacts and
`stages/<stage>/<attempt>/handoff.json`. Validate the envelope and artifact hashes
from the repository root:

```sh
python3 contracts/validate_handoff.py --run-root <run-root> \
  <run-root>/stages/<stage>/<attempt>/handoff.json
```

Then run the stage-specific checks named by that stage contract. The generic
validator cannot establish source completeness, semantic equivalence, valid
review authority, or rendered-form usability.

## Run record and recovery

Keep the run manifest, invocation, frozen input hashes, model/runtime/tool and
dependency versions, exact commands and working directories, configuration
(redacting secrets), stage handoffs, validation reports, and output hashes under
the run root. Record unavailable details explicitly. Do not silently substitute
a current website for a frozen source, rewrite historical artifacts, or treat a
prior experimental answer as an expected result.

When a stage fails, preserve its attempt and diagnostics. Correct issues that are
within the authorized scope, create a new attempt, link the superseded stage ID,
revalidate outputs, and continue automatically when the next technical contract
passes. Pause only for human decisions or a genuine blocker such as a missing
required source, invalid pin, unavailable runtime prerequisite, ambiguous
handoff, or change outside authorized paths. Report what is blocked, why, and the
exact action needed to resume.

## Human review boundaries

- Classification and mapping proposals are unreviewed until an identified human
  records decisions; structural validation does not change this status.
- Semantic mapping review and explicit approval are required before downstream
  generation. Approval must apply to the exact artifact hashes supplied to the
  generator.
- Final acceptance follows technical validation and rendered-interface review.
- Human decisions are never inferred from silence, a prior run, a passing test,
  agent output, or workflow progression eligibility.
