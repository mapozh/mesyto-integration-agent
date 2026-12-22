# MeSyTo framework integration agent

Reusable, human-reviewed workflow for comparing external repository and
reporting requirements with the MeSyTo Metadata Model (MMM). MeSyTo is intended
to collect and store reusable metadata, then prepare outputs for repository
submissions and regulatory reporting. Each repository/framework belongs in its
own case directory. PRIDE Archive is the first case study.

Start with [AGENTS.md](AGENTS.md) for evidence, reproducibility, and review
rules; use [Build](.opencode/agent/build.md) as the end-to-end orchestrator and
the [workflow guide](docs/workflow-user-guide.md) for invocation, prerequisites,
stage outputs, failure handling, and human review points. The existing three
specialized agents handle extraction, ontology mapping, and SHACL/layout
generation. They exchange immutable artifacts using the
[V1 workflow handoff](contracts/workflow-handoff-v1.md), validated by
`python3 contracts/validate_handoff.py`.

Automated export and submission are future capabilities unless implemented and
verified. Machine-produced classifications and mappings are proposals; semantic
approval and final acceptance are recorded by named human reviewers. The pinned
MeSyTo baseline and frozen source evidence remain read-only; approved derived
artifacts and explicitly authorized target-application integration are handled
in separate run/output scopes.

## Getting started

Prerequisites:

- OpenCode (development version 1.18.32).
- Python 3.
- Access to a configured LLM provider.
- A pinned MeSyTo Metadata Model.
- Relevant metadata specifications.
- MeSyTo generation infrastructure for downstream integration.

Open the repository in OpenCode and select the Build agent.
Follow the invocation template in docs/workflow-user-guide.md.

Run the contract tests:

    python3 -m unittest discover -s contracts -p 'test_*.py'

## Release scope

This repository provides reusable agent definitions, skills,
contracts, schemas, validation utilities, and documentation.

Case-specific implementation scripts belong to the experimental
research records. This release does not provide a one-command
integration CLI.

## Research provenance

This distribution contains selected reusable components of the
refined metadata integration workflow, including working-tree changes not
represented by the historical base commit alone.

Historical experimental configurations and results are
documented separately.

Development base commit: `a959f96c53a6607ecc515ee9cc092894479a48a3`.

Required MeSyTo baseline SHA-256: `2aaad0b960c40c1a7558abb9a0799527e107c129ae8b3f80f3361ec08867a351`.

## Author

Marina Pozhidaeva

## MeSyTo baseline dependency

The MeSyTo Metadata Model is not distributed with this repository.

Obtain ontology/mesyto.ttl from the official MeSyTo v1.1.0
release and place it in the repository root before execution.

Upstream repository:
https://codebase.helmholtz.cloud/department-computational-biology/software/mesyto

Version: v1.1.0

Zenodo: https://doi.org/10.5281/zenodo.21931025

Verify the downloaded file against the SHA-256 checksum
documented above.

## License

The MeSyTo Integration Agent is distributed under the GNU
General Public License, version 3 or any later version
(GPL-3.0-or-later).

External dependencies and upstream MeSyTo resources retain
their respective licenses.
