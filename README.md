# Public Reproduction Package

## Manuscript

English title (major revision, 2026-07):

`GenAI Disclosure and Short-Term Firm Performance in Buyer–Supplier Dyads: Evidence from Text-Mined MD&A Signals`

Title since the third-round revision (third- and fourth-round manuscripts):

`Generative Artificial Intelligence Disclosure in Supply-Chain Dyads: Evidence from Text-Mined MD&A Signals`

(Original submission title, superseded: "Short-Term Performance Consequences
of Generative AI Adoption: Moderating Effects of R&D Intensity and
Supply-Chain Power Pressure" / 生成式人工智能采用的短期绩效后果：研发强度与供应链权力压力的调节作用.
The retitling reflects the revision's disclosure-based, association-level
framing; exhibit numbering follows the revised manuscript — see
`docs/EXHIBIT_MAP.md`, synchronized 2026-10-19 to the third-round (R3) manuscript, with the two files of
Table 5 re-exported 2026-12-10 from the fourth-round (R4) manuscript: 15 tables + 14 figures.)

## Package Type

This is a manuscript-supporting public package prepared for GitHub.

It is not a full raw-data redistribution archive: the licensed raw-data layer
is excluded, so it is not a one-click raw-to-final rerun package. It does,
however, include the estimation and diagnostic code and the measurement
validation evidence.

What this package does provide:

- frozen manuscript-facing tables exported to CSV
- frozen manuscript-facing figures exported to PNG
- the public GenAI dictionary workbook
- the dictionary attachment files used by the manuscript
- the estimation, panel-construction, and diagnostic scripts behind the
  regression results (`code/analysis/`)
- the Table 3C SOTA-validation evidence package: human-adjudicated gold
  standard, frozen row-level predictions, GPT-5.5 / Claude label archives,
  and a SHA-256 manifest (`data/`)
- documentation on data availability, package status, and output mapping
- a small utility script for extracting frozen tables and figures from the authority `.docx`

What this package does not provide:

- licensed CSMAR or CNRDS raw data
- full MD&A text archives
- firm-level processed workbooks with redistribution risk

Because the licensed inputs are excluded, the included estimation code cannot
be rerun from this repository alone; it documents the exact specifications and
diagnostics, and runs for users who hold their own licensed access after local
path adjustment.

## Repository Layout

- `code/`
  - `extract_docx_exhibits.py`: packaging utility for frozen exhibits
  - `analysis/`: estimation, FY2025 panel-extension, and diagnostic scripts
    (see `code/analysis/README.md`; licensed inputs not included)
  - `05_build_genai_measurement.py`: the measurement build script, as run
  - `09_run_did_and_placebo.py`: the event-study and 500-draw placebo
    permutation script behind Figures 8-9 (Section 4.3), as run
- `data/`
  - Table 3C SOTA-validation evidence: gold-standard workbook, sampling
    frame, frozen predictions, published Table 3C outputs, GPT-5.5 / Claude
    label archives, early pilot-validation evidence, evidence-package
    scripts, and `MANIFEST.sha256`
  - `README_label_archives.md`: series-by-series coverage, verification, and
    known-missing-items documentation
- `data/public/`
  - public, non-licensed supporting files (GenAI dictionary workbook)
- `data/restricted_placeholder/`
  - intentionally empty placeholder for non-public data layers
- `output/tables/`
  - frozen table exports from the authority manuscript
- `output/figures/`
  - frozen figure exports from the authority manuscript
- `paper/attachments/`
  - public manuscript-supporting attachment files
- `docs/`
  - package notes and exhibit map

Added 2026-10-18 (third-round revision):

- `CORRECTION_NOTE.md`: correction of the gold-standard adjudication record,
  including the withdrawn attribution column of the adjudication workbook
- `data/genai_gold_standard_adjudication_workbook_corrected.xlsx`: corrected copy
  of the adjudication workbook (the original is kept unchanged)
- `code/draft_rule_check/`: check scripts and logs for the earlier adjudication
  drafts
- `code/analysis/14_callaway_santanna.py`, `14b_csdid_crosscheck.py`,
  `15_event_study_fy2025_raw_vs_clean.py`, `16_static_did_cohort_post.py`
  (with `j33_common.py`): Callaway–Sant'Anna estimates, fiscal-2025 event study
  on raw and clean texts, and the static DiD with cohort-specific Post
- `output/logs/`: the logs of these scripts
- `third_coder/`: blind third-coder re-adjudication — deposited protocol,
  codebook, scripts and selection manifest; `release/` (keys, seeds, selection
  rules, labels, the returned sheets and run records, `HASHES.md`); the wrapper
  and second script with their logs (`scripts/`, `logs/`); and
  `DEPARTURE_RECORD.md`, the complete record of departures from the protocol

Added 2026-12-09 (fourth-round revision):

- `third_coder/scripts/S2_comprehensive_sensitivity.py` and
  `third_coder/logs/S2_comprehensive_sensitivity.log`: post-hoc comprehensive
  sensitivity analysis done at a reviewer's request, as run (see
  `third_coder/DEPARTURE_RECORD.md`, entry (f))
- `third_coder/outputs/`: its outputs — `S2_metrics_long.csv` (all metrics, in
  long format), `T2_changes.csv` (the 41 passages with an unresolved label or a
  dissent, and the label each takes in every scenario) and `Table5_R4.csv` (the
  dictionary metrics in the lower part of Table 5 of the fourth-round
  manuscript, with its four post-hoc columns)
- `output/tables/table_05_gold_standard_validation.csv` and
  `output/tables/table_05b_gold_standard_unresolved_bounds.csv`: re-exported
  on 2026-12-10 from the fourth-round manuscript, whose Table 5 has two more
  rows in its upper part and four more columns in its lower part
  (`table_05b`, which now has two header rows); the cells of the other
  manuscript tables did not change in the fourth round, so their frozen files
  are unchanged

How to read `third_coder/outputs/S2_metrics_long.csv`:

- Rows and columns: the first line is a comment; each later row is one
  combination of `scenario`, `scheme`, `population` and `method`, with `n`,
  `covered` (passages on which the method gives a label), `TP`, `FP`, `TN`,
  `FN`, precision and recall with Wilson 95% bounds (`_lo`, `_hi`), and F1
  with percentile bootstrap bounds (`F1_boot_lo`, `F1_boot_hi`;
  `F1_nan_draws` counts the draws in which F1 is undefined).
- Scenarios differ only in the labels of the 41 passages with an unresolved
  label or a dissent; the other 559 passages keep their final labels.
  - `T0_primary`: the primary basis; the seven unresolved passages are left
    out.
  - `T1_U0`, `T1_U1`, `T1_lean`: the conditional analysis; the 477 concordant
    labels are held fixed and the seven unresolved passages are set to 0, to
    1 and to the third coder's lean.
  - `T1_flip_lean(J23)`: the protocol's flip variant (protocol Section 7.4),
    as in the third round (column `gold_flip_lean` of
    `third_coder/release/labels/final_labels.csv`): as `T1_lean`, with the
    third coder's opposite binary label on the four calibration passages that
    have one; it is not a column of Table 5 or Table L12.
  - `T2_most_favorable_end`, `T2_least_favorable_end`: the comprehensive
    analysis (post hoc), most and least favorable bounds; each of the 41
    passages takes the binary value most or least favorable to the method in
    that row, so the labels differ from method to method.
  - `T2a_lean_binary`: the comprehensive analysis with the third coder's
    binary dissents; as `T1_lean`, with the third coder's binary label on the
    7 concordant passages where it is opposite to the concordant label.
  - `T2b_lean_binary_U`: as `T2a_lean_binary`, with in addition the leans of
    the 27 unclear labels.
- Schemes: `G` is Panel A of Table 6 and of Table L12 (strict-consensus labels
  of substantive adoption or of generic or background mention count as
  GenAI-related); `S` is Panel B (substantive adoption only). The scheme
  changes the predictions of `StrictLLM` and `Hybrid` only.
- Populations: `a_all600` is the full benchmark, abstentions counted as
  non-detections (n = 593 under `T0_primary`, 600 otherwise); `c_strict` is
  the 271 passages covered by strict consensus ("Covered" in Table 6). The
  other two, `b_hit300` and `d_nonhit300` (dictionary-matched and non-matched
  passages), enter none of Tables 5, 6 and L12.
- Methods: `Dictionary` = dictionary rules; `StrictLLM` = GPT-5.5/Claude
  strict consensus; `FinBERT` = FinBERT fine-tuned on strict consensus;
  `Hybrid` = hybrid consensus with dictionary fallback.
- Tables: the lower part of Table 5 is scheme `G`, `a_all600`, `Dictionary`,
  in the column order `T0_primary`, `T1_U0`, `T1_U1`, `T1_lean`,
  `T2_most_favorable_end`, `T2_least_favorable_end`, `T2a_lean_binary`,
  `T2b_lean_binary_U`. Table 6 is `T0_primary`; the recall bounds in its note
  are `T2_least_favorable_end` and `T2_most_favorable_end`, and its recalls
  under common labels are `T2b_lean_binary_U` (`a_all600`). Table L12 of the
  response to reviewers (fourth round) is `a_all600` in the column order of
  Table 5, with one column for `T1_U1` and `T1_lean`.
- `T1_U1` and `T1_lean` give the same labels (the third coder leans to
  GenAI-related on each of the seven unresolved passages): counts, point
  values and Wilson bounds are equal, but the F1 bootstrap bounds differ
  slightly in most cells (for example scheme `G`, `a_all600`, `Dictionary`: [0.784, 0.853]
  and [0.781, 0.853]), because one random sequence runs through all cells
  (script lines 299 and 307-316).
- `Dictionary` and `FinBERT` do not depend on the scheme: counts, point values
  and Wilson bounds are equal under `G` and `S`, and the F1 bootstrap bounds
  differ slightly in most cells for the same reason (for example `T0_primary`, `a_all600`,
  `Dictionary`: `G` [0.794, 0.864], `S` [0.793, 0.863]). Tables 5 and 6 use
  the `G` rows. The script comment at line 377 ("scheme-independent for
  Dictionary") and line 29 of the log ("Dictionary metrics identical across
  schemes S/G: True") hold for counts, point values and Wilson bounds only:
  the comparison at script lines 390-391 leaves out the bootstrap columns.
- `Table5_R4.csv` is not written by the script: it holds the scheme `G`,
  `a_all600`, `Dictionary` rows of `S2_metrics_long.csv`, rounded to three
  decimals, that is, the lower part of Table 5.
- Not released: `S2_table5_dictionary.csv`, which script lines 377-387 write
  from the scheme `S` rows, so that its F1 intervals differ from Table 5; and
  `S2_report.md`, named in line 10 of the script (the scenarios are defined
  above).
- Paths: script lines 17 and 19 are absolute paths on the machine on which
  the script was run. Its inputs are in this repository:
  `data/Table_3C_validation_predictions.csv`; in `third_coder/release/`,
  `labels/final_labels.csv`, the four `labels/stage2_*.csv` files,
  `keys/key_calibration.csv`, `keys/key_e1.csv`, `seeds/seed_analysis.txt`
  and `selection/selection_register.csv`; and, for its reproduction checks,
  `third_coder/logs/J23_q7_primary.log` and the files
  `q7_new_gold_lean.log`, `q7_new_gold_U0.log`, `q7_new_gold_U1.log` and
  `q7_new_gold_flip_lean.log` in
  `third_coder/release/runs/run3_corrected_sheet/`.
- To rerun: place the inputs in the folders named in the script. Git stores
  the prediction file with LF line endings, whereas the hash on line 20 is
  that of the same file with CRLF, so convert it first. The reproduction
  check compares the path printed by line 123 with the one in the released
  logs, so keep the original path in that line. With these changes and new
  paths on lines 17 and 19, the script reproduces the released log and both
  CSV files exactly, apart from line endings.
- The wording of the script, the log and the first line of
  `S2_metrics_long.csv` and `T2_changes.csv` is as at run time; the status of
  the analysis is the one stated in `third_coder/DEPARTURE_RECORD.md`, entry
  (f).

Note (2026-07-15): file names inside `data/` were repaired in this working
tree — the initial upload had names and contents shuffled across files. See
`CHANGES_PROPOSED.md` for the complete old-to-new mapping and
`data/README_label_archives.md` for how each file's identity was verified.

## Quick Start

1. Read `DATA_AVAILABILITY.md`.
2. Read `REPRO_STATUS.md`.
3. Use `docs/EXHIBIT_MAP.md` to connect manuscript exhibits to exported files.
4. If you already have the authority manuscript `.docx`, you may re-extract frozen exhibits with:

```powershell
python code/extract_docx_exhibits.py --docx "PATH_TO_MANUSCRIPT.docx"
```

Note: the exhibit list in `code/extract_docx_exhibits.py` is that of the
2026-07 revision (14 table objects). The third- and fourth-round manuscripts
contain 17 table objects (Tables 5 and 9 each comprise two), so the script
stops with an error on them. The frozen tables of those rounds were exported
by the same cell rule and are listed in `docs/EXHIBIT_MAP.md`.

## Interpretation Rule

The files in `output/` are frozen exports from the authority manuscript.

They are provided to support review, verification, and package transparency.

They should not be described as rerun-generated outputs from redistributed raw data.
