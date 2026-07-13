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

## Installation

This repository is both a standalone [Claude Agent Skill](https://www.anthropic.com/) (`SKILL.md` + `scripts/` + `references/`) and a self-hosted [Claude Code plugin marketplace](https://docs.claude.com/en/docs/claude-code/plugins) (`.claude-plugin/`) — pick whichever installation path fits.

### Option A — Plugin marketplace (recommended, works for anyone)

Inside a Claude Code session:

```
/plugin marketplace add gavinf97/dome-agent-skill
/plugin install dome-agent-skill@dome-marketplace
```

This is the shareable path — anyone can run these two commands to discover and install the skill; no manual file placement needed.

### Option B — Manual local install (this machine only)

```bash
# Personal (available in every project):
git clone https://github.com/gavinf97/dome-agent-skill.git ~/.claude/skills/dome-agent-skill

# Or project-scoped (available only inside one project):
git clone https://github.com/gavinf97/dome-agent-skill.git <your-project>/.claude/skills/dome-agent-skill
```

A skill placed directly in `~/.claude/skills/` or `<project>/.claude/skills/` is discoverable only by the local user who put it there — it is **not** visible to anyone else, even if this repo is public. Use Option A to actually share it.

### Either way

Install the helper scripts' Python dependencies (Python 3.10+):

```bash
pip install -r scripts/requirements.txt
```

No Docker, no other services to run — see [CONTRIBUTING.md](./CONTRIBUTING.md#why-no-docker) for why.

### Configuration

| Variable | Required | Purpose |
|---|---|---|
| `GITHUB_TOKEN` | No | Raises the GitHub API rate limit used by `scripts/inspect_external_link.py` (step 6, the lightweight external-link check). Works unauthenticated too, just at a lower rate limit. |
| `DOME_REGISTRY_TOKEN` | Only for the final submit step | Your JWT from the DOME Registry's ORCID login, used by `scripts/submit_registry.py` to POST the reviewed entry. Log in once at [registry.dome-ml.org](https://registry.dome-ml.org), retrieve the token, then `export DOME_REGISTRY_TOKEN="<your JWT>"`. Not needed for anything before the human-review/submit step, and never needed at all if you only want the generated JSON + report. |

---

## Usage

Once installed, just ask Claude Code naturally in a session — no special syntax needed, the skill triggers on intent:

> "Assess this paper for DOME compliance: https://doi.org/10.1038/s41592-021-01205-4"

> "Generate a DOME registry entry for this preprint, here's the code repo too: \<arXiv/bioRxiv URL\> and \<GitHub URL\>"

Claude will then work through the pipeline described in [SKILL.md](./SKILL.md):
resolve bibliographic metadata → fetch full text & supplementary files →
extract text → fill the 21 DOME fields (tagging each field's source) →
lightweight external check for anything still missing → a notes summary of
gaps and improvement suggestions → **pause for your review** → and, only on
your explicit go-ahead, submit to the DOME Registry.

Every step before submission runs with no side effects beyond writing files
to a local working directory; nothing is sent to the registry without an
explicit confirmation from you.

### Running the helper scripts standalone

Each script in `scripts/` is also a normal CLI tool, useful for testing or
for using a step outside of Claude Code:

```bash
python scripts/resolve_publication.py "10.1038/s41592-021-01205-4"
python scripts/fetch_fulltext.py --outdir ./workdir --pmcid PMC8009369 --doi 10.1038/s41592-021-01205-4
python scripts/extract_pdf_text.py ./workdir/some_supplementary.pdf
python scripts/inspect_external_link.py "https://github.com/some-org/some-repo"
python scripts/suggest_osai_components.py "model weights not publicly available" --top 3
python scripts/submit_registry.py entry.json --dry-run   # always preview before a real submission
```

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
├── .claude-plugin/       # Plugin manifest + self-hosted marketplace (see Installation)
│   ├── plugin.json
│   └── marketplace.json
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

See [Usage](#usage) above for the pipeline walkthrough, or [SKILL.md](./SKILL.md) for the full phase-by-phase instructions Claude follows.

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
