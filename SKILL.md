---
name: nanopublication-builder
description: Turn a scientific paper's conclusion paragraph into fine-grained, evidence-bound, traceable nanopublications. Splits each conclusion into individually true/false-checkable assertions, binds every assertion to the minimal sufficient verbatim evidence snippet with an exact source location, records full source metadata (paper, authors, year, version, identifiers), runs reproducible quality checks, and exports machine-readable JSON validated by a stdlib script. Use when a task asks to extract, verify, or structure claims from a research paper with evidence that can be traced back to the original text.
---

# Nanopublication Builder

Build nanopublications from a real scientific paper: one verifiable assertion per item,
each bound to the minimal evidence that actually supports it, each traceable back to
its source. Never invent assertions, evidence, numbers, or metadata that are not in
the supplied material.

## When to use

Use this Skill when the case asks you to read a paper (PDF and/or extracted text)
and produce structured, checkable claims — assertion splitting, evidence binding,
source traceability, or machine-readable export. Do not use it to summarise a paper
in free prose, to answer a question without evidence, or to write new scientific
claims of your own.

## Inputs (read the real files — never assume content from labels)

1. Read `/input/case.json` first. It is the authority for `case_id`, the task
   instruction, the input files, and any `output_contract` (field names the
   result must carry). If `output_contract` lists fields, `result.json` MUST
   contain every one of them, with the same names.
2. Read `task.md` in the case directory for the case-specific instruction.
3. Locate the material files named in `case.json` (usually a PDF under
   `/input/` or a path given in the case). Read the actual PDF/text — do not
   assume what it contains from its filename.
4. Extract text with the bundled helper when a PDF is supplied:
   `python3 scripts/extract.py <pdf> --out /app/work/paper.txt`
   (wraps `pdftotext` when present; falls back to reporting that no text layer
   exists — see § Failure modes). Record page breaks as `[p. N]` markers; the
   extractor preserves them.

## Workflow

### Step 1 — Identify the conclusion material and its boundaries (save early)

- Find the conclusion/discussion paragraph(s) the case asks about. Quote the
  target paragraph verbatim into `/app/work/target-paragraph.txt` before doing
  anything else, with its location (`page`, `section`, `paragraph` number).
- Record source metadata immediately in `/app/work/source.json` using only
  information visible in the paper itself (title page, header, DOI line) or in
  `case.json`: `title`, `authors` (list, as printed), `year`, `venue`,
  `doi` / `identifier` if printed, `version` (e.g. `v1`, `published`, or
  `unknown` — never guess), `source_file` (the actual filename), and
  `retrieved_from` if the case states it. Any field not found is `null` with a
  note in `unresolvable`, never invented.
- If the paper has no extractable text layer (scanned PDF), stop splitting and
  record `status: "partial"`, `reason: "no_text_layer"`, and what would be
  needed (OCR — see `resources/evidence-rules.md`). Do not hallucinate text.

### Step 2 — Split into atomic assertions (拆得细)

Apply `resources/split-rules.md`. The rules in short:

- **One assertion = one verifiable proposition.** An assertion must be
  independently true or false. Subject + relation + object, plus any condition
  or scope that changes its truth.
- **Split coordination:** `A and B` → two assertions (one per conjunct), unless
  the conjunction itself is the claim (e.g. a deliberate comparison).
- **Split causation:** `X causes Y` → keep as ONE assertion with relation
  `causes` (do not split into "X happens" + "Y happens" — that loses the causal
  claim), but record the causal link explicitly; if the sentence also states
  the mechanism, that mechanism is a second assertion.
- **Preserve conditions and scope:** `in mice`, `at 25 °C`, `for n=12`,
  `under acidic conditions` stay attached to the assertion they qualify.
  Dropping a qualifier creates a false, over-broad assertion.
- **Never merge** two different subjects, two different relations, or a result
  with its interpretation into one assertion.
- **Numbers, units, directions, and comparators are part of the assertion:**
  `increased by 32%` ≠ `increased`; `higher than control` ≠ `higher`.
- Assign each assertion a stable id `A01, A02, …` in order of appearance, and
  record `source_sentence` (the verbatim sentence it came from) and
  `relation` from the controlled vocabulary in `resources/relations.yaml`.
  If no relation in the vocabulary fits, use `other` and write the exact
  relation phrase in `relation_note` — never force a wrong relation type.

### Step 3 — Bind minimal evidence (对得上)

Apply `resources/evidence-rules.md`. For every assertion:

- Copy the **minimal sufficient verbatim snippet** from the paper that supports
  it — the shortest contiguous (or explicitly joined) text that a reader needs
  to check the assertion, and nothing more. Quote exactly; do not paraphrase
  inside the snippet. Maximum recommended length: 400 characters; longer
  snippets must be justified in `evidence_note`.
- Record the exact location: `page`, and `section` + `paragraph` (or `figure` /
  `table` + `caption` reference when the evidence is in a figure/table).
- Classify the support: `direct` (the snippet states the assertion, or states
  numbers from which it follows by arithmetic only) vs `indirect` (the snippet
  supports it only together with another stated premise — then list that
  premise in `evidence_note` and mark `confidence` lower).
- **If no snippet in the paper supports the assertion, do not invent one.**
  Mark the assertion `unsupported`, keep it in the output with
  `evidence: null`, and list it under `unresolvable` with the reason
  (`no_supporting_snippet`, `evidence_in_figure_only`, `contradicted`, …).
- Evidence that lives in a figure/table: quote the caption + the cell/axis
  values as printed, give the figure/table number, and set
  `evidence_type: "figure"` / `"table"`. Never describe a figure from memory.
- The evidence snippet MUST be a substring of the extracted paper text
  (checked mechanically by `scripts/validate.py`). A snippet that fails this
  check is a fabrication signal — fix it or mark the assertion unsupported.

### Step 4 — Quality checks (run the checklist, then the validator)

Apply every check in `resources/quality-checks.md` to each assertion and
record the outcome per assertion (`checks: {over_broad, evidence_sufficient,
relation_correct, subject_correct, source_present}` — each `pass` / `fail`
with a one-line `reason`). The five named failure modes:

1. **Over-broad assertion** — a qualifier present in the source sentence was
   dropped, or two distinct claims were merged.
2. **Insufficient evidence** — snippet is shorter than the claim, is a
   paraphrase rather than a quote, or supports only part of the assertion.
3. **Wrong relation type** — the chosen relation does not match the verb /
   comparison in the source (e.g. `causes` used for a mere correlation).
4. **Subject confusion** — the subject of the assertion is a different entity
   from the subject of the evidence (e.g. method vs. result, subgroup vs.
   whole sample).
5. **Missing source** — any of paper/authors/year/identifier/location missing
   or unverifiable.

Then run the mechanical validator (it never passes a bad export silently):

```bash
python3 scripts/validate.py /app/output/result.json --paper /app/work/paper.txt
```

Fix every `error`; explain every `warning` in `uncertainty`. Re-run until
the validator exits 0. The validator checks: JSON parses; schema fields and
types; every `relation` is in the controlled vocabulary; ids are unique;
every `evidence_snippet` is a verbatim substring of the paper text (when a
paper text file is supplied); no assertion text equals a whole paragraph
(over-broad guard); no duplicate assertions (normalised-text dedup, see
`resources/quality-checks.md`); source metadata completeness.

### Step 5 — Export result.json (读得懂 / 追得回)

Write `/app/output/result.json` following `resources/schema.json` exactly.
Top-level shape (plus every field the case's `output_contract` requires):

```json
{
  "case_id": "<from /input/case.json>",
  "status": "complete | partial | unjudgeable",
  "nanopublications": [ { "id": "A01", "assertion": "…", "subject": "…",
    "relation": "increases", "object": "…", "conditions": ["in mice"],
    "source_sentence": "…", "evidence": { "snippet": "…", "page": 3,
    "section": "Results", "paragraph": 2, "evidence_type": "text",
    "support": "direct" }, "confidence": "high",
    "checks": { "over_broad": "pass", "evidence_sufficient": "pass",
    "relation_correct": "pass", "subject_correct": "pass",
    "source_present": "pass" } } ],
  "source": { "title": "…", "authors": ["…"], "year": 2024,
    "venue": null, "doi": null, "version": "unknown",
    "source_file": "paper.pdf" },
  "unresolvable": [ { "item": "A04", "reason": "no_supporting_snippet",
    "detail": "…" } ],
  "uncertainty": ["…"],
  "change_log": [ { "step": "…", "note": "…" } ]
}
```

- `status: "complete"` only when every assertion has direct or indirect
  evidence and all checks pass. Otherwise `"partial"` (some assertions
  unsupported or checks failed) or `"unjudgeable"` (no usable source text).
- `confidence` per assertion: `high` (direct verbatim evidence, all checks
  pass), `medium` (indirect evidence or one warning), `low` (unsupported or a
  check failed). Never `high` for an unsupported assertion.
- Save a partial `result.json` early (after Step 2) and overwrite it as work
  improves — never leave `/app/output/` empty if the run is interrupted.
- Keep a human-readable copy alongside it: `/app/output/nanopublications.md`
  (one section per assertion: assertion, evidence, location, source chain).
  The JSON is authoritative; the Markdown is for reviewers.

## Failure modes — what to do instead of guessing

| Situation | Action |
|---|---|
| PDF has no text layer (scanned) | `status: "partial"`, reason `no_text_layer`; list what OCR would be needed; do not invent text. |
| Source paper unreachable / file missing | `status: "unjudgeable"`, record the missing path in `unresolvable`; produce no assertions. |
| Evidence only in a figure/table | Quote caption + printed values, `evidence_type` figure/table, `confidence` at most `medium`. |
| Assertion has no supporting snippet | Keep assertion, `evidence: null`, `confidence: "low"`, reason in `unresolvable`. |
| Two sources conflict | Keep both assertions, note the conflict in `uncertainty`, do not silently pick one. |
| Metadata (author/year/version) not in the paper | `null` + note; never infer from memory or the filename. |
| Validator reports a non-verbatim snippet | Re-copy the snippet from the extracted text, or mark unsupported. |

## Determinism and budgets

- Splitting and binding rules are deterministic given the same paragraph; the
  same input must produce the same ids in the same order. Re-running the
  validator on the same file always gives the same result.
- Work inside the platform budget (64 model requests, 900 s, 16 384 tokens per
  response). Process the target paragraph(s) first; only widen to the full
  paper if an assertion needs context. Save partial output before any
  long step.

## Resources in this Skill

- `resources/schema.json` — the exact JSON schema for `result.json`.
- `resources/relations.yaml` — controlled relation vocabulary + mapping rules.
- `resources/split-rules.md` — assertion-splitting rules with worked cases.
- `resources/evidence-rules.md` — minimal-evidence and location rules.
- `resources/quality-checks.md` — the five failure modes with reproducible
  decision criteria, plus dedup/merge rules.
- `resources/examples.md` — 20 labelled EXAMPLE assertions (from the Skill's
  own sample paragraph, not from any official case).
- `scripts/extract.py` — PDF → text extractor (pdftotext if present, else
  honest failure). Python 3 stdlib only.
- `scripts/validate.py` — schema + verbatim-evidence + dedup validator.
  Python 3 stdlib only; exit 0 = pass.

## Environment and fallbacks

Verified on this build machine: Node v24.22.1, Python 3.12.3,
`pdftotext`/`pdfinfo` 24.02.0 (poppler), LibreOffice 24.2.7.2. NOT present:
LaTeX (`pdflatex`/`xelatex`), pandoc, tesseract, ghostscript, Python PDF
libraries (PyPDF2/pdfplumber/fitz), `pdf-parse` for Node. The Skill needs
only Python 3 stdlib + optionally `pdftotext`; everything else degrades
gracefully (see Failure modes). Platform-declared resources referenced by
name where relevant: `pdf-text-tool` (pdftotext), `ocr-tool` (absent here —
scanned PDFs are reported, not processed), `scientific-python` (stdlib only,
no extra packages required), `official-deepseek-harness` (the runner).
No network access and no API keys are required at runtime.
