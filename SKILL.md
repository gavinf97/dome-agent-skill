---
name: dome-agent-skill
description: >
  Use this skill whenever the user wants to assess a supervised machine
  learning paper against the DOME standard (Data, Optimisation, Model,
  Evaluation), generate a DOME Registry entry, or submit a paper to the DOME
  Registry (registry.dome-ml.org). Trigger on requests like "assess this
  paper for DOME compliance", "generate a DOME entry for this DOI/paper",
  "check this paper against DOME", "fill out the DOME schema for this
  publication", "submit this paper to the DOME registry", or when the user
  provides a paper URL/DOI (optionally with a code repository or other
  links) and asks for a DOME report, DOME score, or DOME JSON. Also trigger
  when the user asks how well a paper reports its data/model/evaluation
  practices, or wants reproducibility/FAIR-style feedback grounded in DOME.
---

# DOME Agent Skill

Assesses a supervised ML paper in biology against the [DOME standard](https://doi.org/10.1038/s41592-021-01205-4)
and produces a [dome-schema](https://github.com/BioComputingUP/dome-schema)-conformant
JSON entry, a transparency-preserving notes summary, and — after human
review — an optional submission to the [DOME Registry](https://registry.dome-ml.org).

The process has eight phases: **Input → Resolve Metadata → Fetch Full Text
→ Extract Text → Fill DOME Fields → External Check → Notes Summary → Human
Review & Submit**. Scripts in `scripts/` do the deterministic API/IO work;
**you** (Claude) do the actual DOME field extraction by reading the
extracted paper text — there is no separate LLM microservice call here,
unlike the `dome-registry-v2` copilot this skill's helper scripts were
partly adapted from.

All scripts read `scripts/requirements.txt`; install once per environment
with `pip install -r scripts/requirements.txt`.

---

## Phase 1 — Input

Ask for (if not already given):
1. A paper **URL or DOI**.
2. Any **code repository or other relevant links** the user knows of (optional
   — you'll also find these in the paper itself during extraction).
3. Which **schema version** to target — default to the latest, `v2.0.0`
   (`references/dome-schema-v2.0.0.json`); offer `v1.0.0` as an alternative
   if the user asks for it (`references/dome-schema-v1.0.0.json`, which uses
   the older free-text field convention — see that file's own field
   descriptions if selected).

If the user has no live URL/DOI (e.g. a preprint not yet posted anywhere),
skip to Phase 2's fallback and ask them to upload the PDF directly.

## Phase 2 — Resolve publication metadata

Run:
```bash
python scripts/resolve_publication.py "<doi-or-url>"
```
This queries CrossRef → Zenodo → arXiv → bioRxiv/medRxiv → Europe PMC (in
that fallback order) and cross-references PMID/PMCID via the NCBI ID
Converter. It prints a JSON object to stdout with `title`, `authors`,
`journal`, `year`, `doi`, `pmid`, `pmcid`, and `source` (which API answered).

Fill the schema's `publication.*` fields **directly from this output** —
this is ground-truth data, not something to re-derive from the PDF. Tag
these fields' source as the API named in `"source"`. If the script errors
(no metadata found anywhere), tell the user and ask them to supply the
missing bibliographic details manually, or proceed with a PDF upload only.

## Phase 3 — Fetch full text + supplementary files

Run:
```bash
python scripts/fetch_fulltext.py --outdir <workdir> --pmcid <pmcid-from-phase-2> --doi <doi>
```
When a PMCID is known, this uses **Europe PMC's own REST API**
(`/fullTextXML` + `/supplementaryFiles`) — confirmed during development to
be far more reliable than the europepmc.org "`?pdf=render`" redirect or
NCBI's raw FTP `oa_package` path, both of which currently 404. For arXiv
DOIs it fetches the PDF directly; for bioRxiv/medRxiv it uses the server's
own `jatsxml` link. Supplementary files are already filtered for you: only
`.pdf`/`.doc`/`.docx`/`.txt` under 20 MB are kept; raw data files (`.csv`,
`.xlsx`, `.zip`, `.fasta`, etc.), images, and oversized files are listed in
`skipped_supplementary` with a reason, not downloaded.

The output tells you what you got: `main_text` (a path) and
`main_text_format` — `"text"` (already plain text, extracted from XML — skip
Phase 4 for this file) or `"pdf"` (needs Phase 4's extraction step).
Supplementary files are always paths to PDFs/docs and always need Phase 4.

**If `needs_manual_upload` is true**, stop and ask the user to upload the
PDF directly (common for very new preprints not yet indexed anywhere). Once
they provide a local file path, treat it as a `"pdf"`-format main text and
continue to Phase 4.

## Phase 4 — Extract text

For any file that isn't already `main_text_format: "text"` (i.e. the main
text when its format is `"pdf"`, plus every kept supplementary file):
```bash
python scripts/extract_pdf_text.py "<path/to/file.pdf>" --out "<path>.txt"
```
Uses PyMuPDF — fast, no OCR/model downloads. If a file has no extractable
text (scanned/image-only PDF), you'll get a stderr warning; note this
limitation in the Phase 7 summary rather than silently skipping the file.

## Phase 5 — Fill the 21 DOME fields

Read `references/field_extraction_guide.md` — it has one question +
extraction guidance per schema leaf field, using the **exact field names**
from `references/dome-schema-v2.0.0.json`. Work through it section by
section (`data.availability`, `data.provenance`, `data.redundancy`,
`data.splits`, `optimization.algorithm`, `optimization.features`,
`optimization.encoding`, `optimization.config`, `optimization.parameters`,
`optimization.fit`, `optimization.regularisation`, `optimization.meta`,
`model.availability`, `model.interpretability`, `model.output`,
`model.duration`, `evaluation.availability`, `evaluation.measure`,
`evaluation.method`, `evaluation.comparison`, `evaluation.confidance`),
reading the extracted main-paper text first, then supplementary text for
anything still missing.

For every field you fill, track its **source**: `paper`,
`supplementary:<filename>`, or (after Phase 6) `external:<url>`. Keep this
provenance map alongside the entry JSON — it drives Phase 7's summary and
is never itself submitted to the registry.

**Never invent a value.** If there's no clear evidence anywhere, leave the
field `null`/omitted. See `references/entry_example.json` for what a fully
completed entry looks like, and `references/entry_template.json` for the
blank shape to start from.

## Phase 6 — External check (lightweight, only for remaining gaps)

Only for fields still empty/unclear after Phase 5, and only if a code
repository or other relevant link exists (user-supplied in Phase 1, or
found in the paper's availability statements):
```bash
python scripts/inspect_external_link.py "<url>"
```
This is deliberately resource-light: for GitHub, one API call for repo
metadata (license, description, topics) plus the README only — **no
cloning, no walking the file tree, no downloading data or release assets**.
For other URLs, a single capped page fetch. Do not use this to browse
around a repository beyond what the script returns.

Any field filled this way must be tagged `external:<url>` in the provenance
map — DOME assesses what the *paper* discloses, not what a linked repo
discloses, so these fields need to stand out clearly from `paper`/
`supplementary` ones in the summary.

## Phase 7 — Notes & compliance summary

Write a companion markdown summary (**not** part of the submitted JSON):

1. **Provenance breakdown** — which fields came from `paper`,
   `supplementary:<file>`, or `external:<url>`. External-sourced fields
   should be called out explicitly as "not disclosed in the paper itself."
2. **Remaining gaps** — fields left `null`, with a one-line reason (not
   found in paper/supplementary/external check).
3. **Improvement suggestions** — for each significant gap, suggest a
   concrete way the *paper* could improve its own DOME reporting. Ground
   this in the OSAI ecosystem: read `references/osai_guidelines.md`, then
   run
   ```bash
   python scripts/suggest_osai_components.py "<gap description>" "<gap description>" --top 3
   ```
   and cite the returned components (name, url, OSAI recommendation code)
   where relevant. Keep suggestions specific to this paper's actual gaps,
   not a generic checklist.

## Phase 8 — Human review, then submit

Present the full entry JSON and the Phase 7 summary to the user. Wait for
explicit confirmation or edits — **never submit without an explicit
go-ahead**.

Once approved:
```bash
python scripts/submit_registry.py entry.json --dry-run
```
first, so the user can see exactly what will be sent. Once they confirm,
drop `--dry-run` (requires `DOME_REGISTRY_TOKEN` set in the environment —
if not set, tell the user to log in at registry.dome-ml.org, retrieve their
JWT, and `export DOME_REGISTRY_TOKEN="..."`). Add `--submit-for-review` if
the user wants it moved straight to moderation review, not left as a draft.

If submission fails, show the user the raw error from the script — the
live registry API may still be migrating (see the note at the top of
`scripts/submit_registry.py`); do not retry blindly or guess at a different
endpoint shape.

---

## Reference Files

Read these when you need them — don't load everything up front.

| File | When to read |
|---|---|
| `references/dome-schema-v2.0.0.json` / `-v1.0.0.json` | To confirm exact field names/types before writing the entry JSON |
| `references/field_extraction_guide.md` | Phase 5 — per-field extraction questions and guidance |
| `references/entry_example.json` | Phase 5 — to see what a fully completed entry looks like |
| `references/entry_template.json` | Phase 5 — blank shape to start filling |
| `references/osai_guidelines.md` | Phase 7 — how to ground improvement suggestions in the OSAI ecosystem |

---

## Anti-Hallucination Rules

- Never invent a publication detail, dataset size, metric value, licence,
  or URL. If it wasn't in the API response, the paper, the supplementary
  files, or the (lightweight) external check, it's `null` — not a guess.
  Never invent OSAI recommendation (R-code) definitions — fetch or read the
  source (`references/osai_guidelines.md`) rather than recalling from
  memory.
- Always keep the source-provenance tag (`paper` / `supplementary:<file>` /
  `external:<url>`) for every filled field — this is not optional metadata,
  it's what makes the entry trustworthy.
- Never submit to the registry without explicit human review and
  confirmation (Phase 8) — always run `--dry-run` first.
- Never download raw data files, clone repositories, or fetch anything
  beyond a single capped page/README during the external check (Phase 6) —
  this skill assesses paper transparency, not repository contents.
