# DOME Field Extraction Guide (schema v2.0.0)

One question + extraction guidance per schema leaf field, written against the
**exact field names** in [`dome-schema-v2.0.0.json`](./dome-schema-v2.0.0.json)
(the canonical `BioComputingUP/dome-schema` release — not `dome-registry-v2`'s
own divergent internal field names).

For each field you fill, record **where the value came from**:
- `paper` — found in the main article text.
- `supplementary:<filename>` — found only in a supplementary PDF/doc.
- `external:<url>` — found only via the lightweight external-link check
  (`inspect_external_link.py`), e.g. a linked GitHub repo's README.

Never invent a value. If a field has no clear evidence anywhere, leave it
`null` (or omit it) and note it as missing in the compliance summary —
DOME rewards *documented absence* over guessed presence.

Type conventions used below match the schema: `boolean|null` fields must be
`true`, `false`, or `null` — never a string. `array` fields are always a JSON
array, even for one item. `string` fields should be a concise, factual
sentence or phrase lifted close to the paper's own wording.

---

## D — Data (`data`)

### `data.availability` — [D1] Public availability of the dataset
| Field | Type | Question | Guidance |
|---|---|---|---|
| `isPub` | boolean\|null | Is the dataset (including the exact train/test splits used) publicly available? | Check Data/Code Availability statements, Methods, and Supplementary sections. A dataset that requires contacting the authors is generally NOT public. |
| `licence` | string | Under what licence is the dataset released? | Look for CC-BY, CC0, MIT, custom terms, or "available upon reasonable request" (not a real licence — note this distinction). |
| `enfMeth` | string | What is the URL or mechanism through which the data can actually be accessed? | Prefer a direct repository URL (Zenodo, GitHub, database accession) over a vague statement. |

### `data.provenance` — [D2] Origin and composition of the dataset
| Field | Type | Question | Guidance |
|---|---|---|---|
| `source` | string | What is the source of the training/test data? | Name the specific database(s), cohort, or prior study. Distinguish newly collected data from reused/aggregated data. |
| `numDP` | number\|null | What is the total number of data points (samples) in the dataset? | Extract the exact count. If only per-class counts are given, sum them. |
| `prevUse` | boolean\|null | Has this dataset (or a clear superset/subset of it) been used in prior published work, or is it a recognised community benchmark? | Look for citations to the dataset's origin paper or explicit "benchmark dataset" language. |

### `data.redundancy` — [D3] Redundancy assessment and reduction
| Field | Type | Question | Guidance |
|---|---|---|---|
| `splitMeth` | string | How were the training and test sets constructed to avoid overlap? | e.g. random split, time-based split, cluster-based split, sequence-identity threshold. |
| `isIndep` | boolean\|null | Are the training and test sets guaranteed to be independent (no leakage)? | Look for explicit independence/leakage-prevention statements. |
| `enfMeth` | string | What specific method or threshold was used to enforce independence? | e.g. "CD-HIT clustering at 30% sequence identity", "patient-level split (no patient in both sets)". |
| `distCmp` | string | How does the redundancy/independence approach compare to prior published datasets in this domain? | Look for explicit comparisons to standard practice; leave null if not discussed. |

### `data.splits` — [D4] Data partitioning strategy
| Field | Type | Question | Guidance |
|---|---|---|---|
| `numSplits` | number\|null | How many distinct data splits/folds were used? | e.g. 5 for 5-fold CV, 3 for train/val/test, 1 for a single holdout. |
| `dpPerSplit` | array | How many data points are in each split? | Ordered array matching split index, e.g. `[8000, 1000, 1000]`. |
| `otherSplits` | string | Were any non-standard or additional splits applied (e.g. an external validation cohort)? | Free text; null if none. |
| `splitDist` | string | What distribution strategy was used to create the splits? | e.g. stratified random sampling, time-based split, clustering-based split. |

---

## O — Optimisation (`optimization`)

### `optimization.algorithm` — [O1] ML algorithm(s) used
| Field | Type | Question | Guidance |
|---|---|---|---|
| `algName` | string | What class(es)/name(s) of ML algorithm are used? | e.g. "Random Forest", "Transformer (BERT-based)", "Gradient boosting (XGBoost)". |
| `isNewAlg` | boolean\|null | Is the algorithm itself a novel contribution, or an application of existing methods? | true only if the paper proposes a genuinely new architecture/algorithm, not just a new application. |
| `unpubRsn` | string | If novel and not yet published elsewhere, what is the stated rationale/context for the new algorithm? | null if `isNewAlg` is false or not applicable. |

### `optimization.features` — [O2] Input features
| Field | Type | Question | Guidance |
|---|---|---|---|
| `numF` | number\|null | How many input features (dimensionality) does the model use? | Do not confuse with number of parameters. |
| `featSel` | boolean\|null | Was any feature selection or dimensionality reduction performed? | e.g. PCA, recursive feature elimination, importance-based selection. |
| `trnOnlySel` | boolean\|null | If feature selection was performed, was it done using ONLY the training set (avoiding leakage into test data)? | Look for "nested cross-validation" or explicit statements that selection preceded any test-set exposure. |

### `optimization.encoding` — [O3] Input data encoding
| Field | Type | Question | Guidance |
|---|---|---|---|
| `encMeth` | string | How was raw input data encoded/represented for the algorithm? | e.g. one-hot encoding, PSSM, learned embeddings, graph adjacency matrix, physicochemical descriptors. |

### `optimization.config` — [O4] Hyperparameter configuration availability
| Field | Type | Question | Guidance |
|---|---|---|---|
| `cfgAvail` | boolean\|null | Is the final hyperparameter configuration reported in the paper (or an accompanying config file)? | A results table with the final hyperparameters counts; "tuned via grid search" without final values does not. |
| `lic` | string | Under what licence is the configuration/associated code released? | null if not reported. |

### `optimization.parameters` — [O5] Model parameter reporting
| Field | Type | Question | Guidance |
|---|---|---|---|
| `numP` | number\|null | How many learnable parameters (weights/biases) does the model have? | e.g. "1.2M parameters". Do not confuse with hyperparameter count. |
| `pSelMeth` | string | How were the model's parameters/architecture selected or tuned? | e.g. grid search, Bayesian optimisation, manual tuning, architecture search. |

### `optimization.fit` — [O6] Overfitting/underfitting assessment
| Field | Type | Question | Guidance |
|---|---|---|---|
| `pGtN` | boolean\|null | Does the number of model parameters (p) substantially exceed the number of training data points (N)? | Common (and expected) for deep learning; note it either way if determinable. |
| `noOverFit` | string | What evidence or argument is given that overfitting was avoided/mitigated? | e.g. held-out validation curves, early stopping, cross-validation stability. |
| `noUnderFit` | string | What evidence or argument is given that underfitting was avoided? | e.g. learning-curve analysis, adequate model capacity discussion. |

### `optimization.regularisation` — [O7] Regularisation techniques
| Field | Type | Question | Guidance |
|---|---|---|---|
| `hasReg` | boolean\|null | Was any regularisation/overfitting-prevention technique applied? | true even for basic techniques like dropout or L2. |
| `regTechs` | array | Which specific techniques were used? | e.g. `["dropout", "L2 weight decay", "early stopping"]`. |

### `optimization.meta` — [O8] Meta-learning / ensemble strategy
| Field | Type | Question | Guidance |
|---|---|---|---|
| `isMeta` | boolean\|null | Was a meta-learning or ensemble approach used? | Look for "ensemble", "stacking", "bagging", "boosting", "voting". |
| `metaMeths` | array | Which ensemble/meta-learning methods were used? | e.g. `["bagging", "stacking"]`. null/empty if `isMeta` is false. |
| `metaIndep` | boolean\|null | Are the component/base models trained independently of one another? | Relevant only if `isMeta` is true. |

---

## M — Model (`model`)

### `model.availability` — [M1] Availability of the trained model
| Field | Type | Question | Guidance |
|---|---|---|---|
| `srcAvail` | boolean\|null | Is the model's source code publicly available? | Look for a GitHub/GitLab/Zenodo link with actual code (not just a paper DOI). |
| `exeAvail` | boolean\|null | Is a trained/executable model (weights, web service, container) publicly available? | Distinct from source code — this is about being able to *run* the model without retraining it. |
| `lic` | string | Under what licence is the model/code released? | e.g. MIT, GPL-3.0, Apache-2.0. |

### `model.interpretability` — [M2] Model interpretability
| Field | Type | Question | Guidance |
|---|---|---|---|
| `interpType` | string | Is the model transparent, a black box, or post-hoc explainable? | Deep nets are typically "black box" unless paired with an explicit XAI method. |
| `transpEx` | string | What specific transparency/explanation approach is used? | e.g. feature importance, SHAP, attention-weight visualisation. null if `interpType` is "black box" with no XAI applied. |

### `model.output` — [M3] Model output type
| Field | Type | Question | Guidance |
|---|---|---|---|
| `outType` | string | What is the model's output type and what specifically does it predict? | Be specific: e.g. "binary classification — pathogenic vs benign variant", "regression — binding affinity in kcal/mol". |

### `model.duration` — [M4] Computational cost
| Field | Type | Question | Guidance |
|---|---|---|---|
| `runTime` | string | What training/inference duration and hardware context is reported? | e.g. "12 min on Intel Xeon CPU", "2 h on a single NVIDIA A100 GPU". null if not reported. |

---

## E — Evaluation (`evaluation`)

### `evaluation.availability` — [E1] Availability of evaluation results
| Field | Type | Question | Guidance |
|---|---|---|---|
| `rawAvail` | boolean\|null | Are the raw evaluation outputs (predictions, scores, confusion matrices) or reproduction code publicly available? | Check supplementary files and linked repos. |
| `lic` | string | Under what licence are those results/code released? | null if not reported. |

### `evaluation.measure` — [E2] Performance metrics
| Field | Type | Question | Guidance |
|---|---|---|---|
| `metrics` | array | Which performance metrics are reported? | e.g. `["AUROC", "F1", "MCC"]`. Use the paper's own metric names. |
| `isRep` | boolean\|null | Is the evaluation fully reproducible (all code, data, and instructions available)? | Requires data availability AND code availability AND clear methodology — not just one of these. |

### `evaluation.method` — [E3] Evaluation protocol
| Field | Type | Question | Guidance |
|---|---|---|---|
| `evalMeth` | string | What evaluation protocol was used? | e.g. "5-fold stratified cross-validation", "independent external held-out test set", "leave-one-out". |

### `evaluation.comparison` — [E4] Comparison to baselines
| Field | Type | Question | Guidance |
|---|---|---|---|
| `cmpPub` | boolean\|null | Is the method compared to previously published state-of-the-art methods? | Look for comparison tables or explicit benchmarking claims. |
| `cmpBase` | boolean\|null | Is the method compared to a naive/majority-class or simple baseline? | Distinct from `cmpPub` — this is about a *minimum* sanity-check baseline. |

### `evaluation.confidance` — [E5] Statistical confidence
| Field | Type | Question | Guidance |
|---|---|---|---|
| `hasCI` | boolean\|null | Are confidence intervals or uncertainty estimates reported for the metrics? | Look for ± values, error bars, bootstrap CIs. |
| `isStatSig` | boolean\|null | Was statistical significance testing performed and reported? | Look for p-values, t-tests, Wilcoxon signed-rank tests, or explicit significance claims. |

---

## Publication metadata (`publication`)

These fields should already be filled programmatically by `resolve_publication.py`
(step 2 of the pipeline) from a ground-truth API — do not re-derive them from
the PDF text unless the API lookup failed for a specific field. `title`,
`authors`, `journal`, `year`, `doi`, `pmid`, `pmcid`. An additional `tags`
array (3–7 domain/approach keywords, e.g. `["protein structure", "deep
learning", "benchmark"]`) may be added by reading the paper.
