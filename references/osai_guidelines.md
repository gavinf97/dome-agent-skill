# OSAI Ecosystem — reference for compliance-improvement suggestions

Used in pipeline step 7 (notes & compliance summary) to ground suggestions
for how a paper could improve its DOME reporting, by pointing to concrete,
relevant tools/registries/standards from the Open & Sustainable AI (OSAI)
ecosystem rather than generic advice.

## Sources

- **OSAI guiding principles**: [osai.dome-ml.org/guidelines](https://osai.dome-ml.org/guidelines)
  (a JS-rendered page — fetch it live, or read the underlying paper below,
  when you need the exact recommendation text; do not invent R-code
  definitions from memory).
- **OSAI paper**: Attafi et al., *"Open and Sustainable AI: challenges,
  opportunities and the road ahead in the life sciences"*,
  [arXiv:2505.16619](https://arxiv.org/abs/2505.16619). Introduces the OSAI
  recommendations and maps them to 300+ ecosystem components.
- **OSAI ecosystem components list**: `suggest_osai_components.py` fetches
  [`BioComputingUP/OSAI_ecosystem/data/ecosystem_components_list.yml`](https://github.com/BioComputingUP/OSAI_ecosystem/blob/main/data/ecosystem_components_list.yml)
  live. Each entry has: `id`, `name`, `type` (Registry, AI/ML Library,
  Benchmarking, Code sharing, Reproducibility tool, Training, etc.),
  `description`, `url`, `access-model`, `domain`, `osai-recommendation`
  (one or more of `R1`–`R6`), `osai-explanation`.

## How to use this in the compliance summary

1. For each DOME field left empty/unclear (a "gap"), write a short plain-text
   description of the gap (e.g. `"model weights or executable not publicly
   available"`, `"no dataset licence stated"`).
2. Pass these gap descriptions to `suggest_osai_components.py`, e.g.:
   ```bash
   python scripts/suggest_osai_components.py \
     "model weights not publicly available" \
     "no data availability statement" \
     --top 3
   ```
3. For each returned component, cite its `name`, `url`, `type`, and
   `osai_recommendation` code(s) in the suggestion — e.g. "Consider
   depositing the trained model on {name} ({url}), which aligns with OSAI
   {osai_recommendation}."
4. Keep suggestions specific to what the *paper* is missing, not a generic
   checklist — a paper with excellent data availability but no model
   availability should get model-hosting suggestions, not data-repository
   suggestions.
5. If you need the exact wording of an R-code (e.g. what "R3" actually
   recommends) to explain the mapping properly, fetch
   `osai.dome-ml.org/guidelines` or the arXiv paper at generation time —
   don't guess at R-code definitions.

## Note on scope

This step is about *improving the paper's own DOME reporting*, consistent
with DOME's purpose (assessing what a publication discloses). It is
deliberately the last part of the notes summary, clearly separated from the
DOME entry JSON itself — OSAI component suggestions are never written into
the submitted registry entry.
