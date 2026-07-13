# DOME Agent Skill

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](./LICENSE.md)

A [Claude Agent Skill](https://www.anthropic.com/) that automates DOME-standard compliance assessment for supervised machine learning papers in biology, and prepares the result for submission to the [DOME Registry](https://registry.dome-ml.org).

---

## What it does

Given a **paper URL or DOI** (and optionally a code repository or other relevant links), the skill:

1. Retrieves the full text of the paper, plus any supplementary material that is parsable and reasonably sized — supplementary PDFs and documents are read; large or non-parsable files such as `.csv`, `.xlsx`, zipped datasets, or other raw data files are deliberately **not** fetched, as they are typically too large to be useful for this assessment.
2. Assesses the paper against the **DOME standard** — Data, Optimisation, Model, Evaluation — as defined by the versioned schema in [dome-schema](https://github.com/BioComputingUP/dome-schema).
3. Generates a structured report and a DOME Registry-conformant JSON entry.
4. Submits the entry to the DOME Registry via its API: `https://registry.dome-ml.org/api/`.

---

## Status

The skill (`SKILL.md` and its supporting `scripts/`/`references/`) is implemented and its helper scripts are tested against live APIs. It has not yet been used end-to-end to submit a real entry to the DOME Registry — the registry submission step in particular depends on the production API's write endpoints, which appear to be mid-migration (see the note at the top of `scripts/submit_registry.py`).

---

## Repository Structure

```
dome-agent-skill/
├── LICENSE.md            # CC BY 4.0
├── README.md
├── CONTRIBUTING.md       # How to contribute
├── CODE_OF_CONDUCT.md    # Community code of conduct
├── CITATION.cff          # Citation metadata
├── .gitignore
├── SKILL.md              # The skill itself — an 8-phase pipeline, see below
├── scripts/              # Deterministic helper scripts (API calls, PDF extraction, submission)
│   ├── requirements.txt
│   ├── resolve_publication.py
│   ├── fetch_fulltext.py
│   ├── extract_pdf_text.py
│   ├── inspect_external_link.py
│   ├── suggest_osai_components.py
│   └── submit_registry.py
└── references/           # Schema copies + per-field extraction guidance Claude reads while working
    ├── dome-schema-v2.0.0.json
    ├── dome-schema-v1.0.0.json
    ├── entry_example.json
    ├── entry_template.json
    ├── field_extraction_guide.md
    └── osai_guidelines.md
```

### How the pipeline works

Given a paper URL/DOI, the skill: (1) resolves ground-truth bibliographic metadata via CrossRef/Zenodo/arXiv/bioRxiv/medRxiv/Europe PMC, (2) fetches the full text and parsable supplementary files (Europe PMC's REST API, or a direct PDF for arXiv/bioRxiv/medRxiv preprints), (3) extracts text from any PDFs, (4) has Claude itself fill the 21 DOME fields against `references/field_extraction_guide.md`, tagging every field's source, (5) does a lightweight, non-exhaustive external check (GitHub metadata + README only, no cloning) for anything still missing, (6) writes a notes summary of what's missing and how the paper could improve its DOME reporting — grounded in the [OSAI ecosystem](https://github.com/BioComputingUP/OSAI_ecosystem) — and (7) after explicit human review, optionally submits the entry to the DOME Registry API.

---

## Related Resources

- **DOME schema** — [BioComputingUP/dome-schema](https://github.com/BioComputingUP/dome-schema): the versioned schema this skill assesses papers against and generates entries for.
- **DOME Registry** — [BioComputingUP/dome-registry](https://github.com/BioComputingUP/dome-registry) and [registry.dome-ml.org](https://registry.dome-ml.org): the public registry this skill submits completed entries to via its API (`https://registry.dome-ml.org/api/`).
- **DOME Registry V2** — [gavinf97/dome-registry-v2](https://github.com/gavinf97/dome-registry-v2): a full-stack reimplementation of the registry application.
- **DOME Recommendations** — Walsh I, et al. (2021). *DOME: recommendations for supervised machine learning validation in biology.* Nature Methods, 18, 1122–1127. [https://doi.org/10.1038/s41592-021-01205-4](https://doi.org/10.1038/s41592-021-01205-4)

---

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](./CONTRIBUTING.md) for how to report issues or propose changes.

## Code of Conduct

This project follows a [Code of Conduct](./CODE_OF_CONDUCT.md). By participating, you are expected to uphold it.

## Citation

If you use this skill, please cite it — see [CITATION.cff](./CITATION.cff).

## License

This repository and its contents are licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](./LICENSE.md).

## Contact

For questions, feedback, or general enquiries, please contact [contact@dome-ml.org](mailto:contact@dome-ml.org) or [open an issue](https://github.com/gavinf97/dome-agent-skill/issues).
