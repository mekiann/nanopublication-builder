# Nanopublication Builder — usage & method

Skill: `nanopublication-builder` (`SKILL.md`). It turns a scientific paper's
conclusion paragraph(s) into fine-grained, evidence-bound, traceable
nanopublications and exports machine-readable JSON.

## What it does (5 steps)

1. **Identify** — read `/input/case.json` (authority for `case_id`,
   `output_contract`, input files) and `task.md`; extract the paper text with
   `scripts/extract.py`; save the target paragraph verbatim.
2. **Split** — split the paragraph into atomic assertions (one verifiable
   proposition each; conditions/scope preserved; coordination split,
   causation kept whole) per `resources/split-rules.md`.
3. **Bind** — attach the minimal sufficient verbatim evidence snippet +
   exact location (page/section/paragraph) per assertion, marked direct vs
   indirect, per `resources/evidence-rules.md`.
4. **Check** — run the five quality checks in `resources/quality-checks.md`
   (over-broad, insufficient evidence, wrong relation, subject confusion,
   missing source), then the mechanical validator.
5. **Export** — write `/app/output/result.json` per `resources/schema.json`
   (plus every field the case's `output_contract` requires) and a
   human-readable `/app/output/nanopublications.md`. Save a partial
   `result.json` early and improve it incrementally.

## Running it on a case (exact steps)

```bash
# 0. Work directories (platform contract)
mkdir -p /app/work /app/output

# 1. Read the case — never assume content from filenames
cat /input/case.json          # case_id, inputs, output_contract
cat task.md                   # case-specific instruction (path in case.json)

# 2. Extract the paper text (PDF -> text with [p. N] page markers)
python3 scripts/extract.py <paper.pdf> --out /app/work/paper.txt
# exit 2 with "no_text_layer" means a scanned PDF: follow SKILL.md
# failure modes (status partial, no invented text).

# 3. Do Steps 1-4 of SKILL.md (split, bind, check) and write the export.
#    Save a partial /app/output/result.json after splitting, then refine.

# 4. Validate (must exit 0 before finishing)
python3 scripts/validate.py /app/output/result.json --paper /app/work/paper.txt
```

Paths inside the Skill are relative to the Skill directory; at runtime the
Skill is installed under `/skills/weekly-skill`, so invoke scripts as e.g.
`python3 /skills/weekly-skill/scripts/validate.py …` if the working
directory differs.

## Inputs / outputs

- **Input:** `/input/case.json` + the material files it names (usually a PDF);
  `task.md`. Read the actual files.
- **Output:** `/app/output/result.json` — fields: `case_id`, `status`
  (`complete` | `partial` | `unjudgeable`), `nanopublications[]` (each:
  `id`, `assertion`, `subject`, `relation`, `object`, `conditions`,
  `source_sentence`, `evidence` {`snippet`, `page`, `section`, `paragraph`,
  `evidence_type`, `support`}, `confidence`, `checks`),
  `source` {`title`, `authors`, `year`, `venue`, `doi`, `version`,
  `source_file`}, `unresolvable[]`, `uncertainty[]`, `change_log[]` — plus
  every field the case's `output_contract` requires, with the same names.
  Also `/app/output/nanopublications.md` (human-readable mirror; JSON is
  authoritative).
- **Statuses:** `complete` only when every assertion has evidence and all
  checks pass; `partial` when some assertion is unsupported or a check
  failed; `unjudgeable` when no usable source text exists.

## Dependencies & fallbacks (verified on the build VM)

| Capability | Build VM | Fallback |
|---|---|---|
| Python 3 stdlib | 3.12.3 ✓ | required; both scripts use stdlib only |
| `pdftotext` (pdf-text-tool) | 24.02.0 ✓ | if absent, `extract.py` exits 2 honestly; agent works from any `.txt` the case supplies |
| OCR (ocr-tool) | absent (no tesseract) | scanned PDFs → `status: partial`, reason `no_text_layer`; no text invented |
| LaTeX / pandoc / ghostscript | absent | not needed; outputs are JSON + Markdown |
| Node | 24.22.1 ✓ | not needed by this Skill |
| Network / API keys | none needed | the Skill never calls the network |

The evaluation image is pinned and may differ; the Skill degrades
gracefully (see SKILL.md failure modes) and always says what it could not do.

## Minimal call example

Input (the Skill author's own sample paragraph — EXAMPLE, not an official
case; full text in `resources/examples.md`):
"At 25 °C, catalyst C increased the yield of product P by 32% compared
with the control group, and reduced the reaction time from 6 h to 2 h. …"

Call: split per `resources/split-rules.md`, bind per
`resources/evidence-rules.md`, validate with
`python3 scripts/validate.py /app/output/result.json --paper /app/work/paper.txt`.

EXAMPLE output (first nanopublication only; full set in `resources/examples.md`):

```json
{
  "case_id": "EXAMPLE-sample-paragraph",
  "status": "complete",
  "nanopublications": [
    {
      "id": "A01",
      "assertion": "At 25 °C, catalyst C increased the yield of product P by 32% compared with the control group.",
      "subject": "catalyst C",
      "relation": "increases",
      "object": "yield of product P by 32% compared with the control group",
      "conditions": ["at 25 °C"],
      "source_sentence": "At 25 °C, catalyst C increased the yield of product P by 32% compared with the control group, and reduced the reaction time from 6 h to 2 h.",
      "evidence": {
        "snippet": "catalyst C increased the yield of product P by 32% compared with the control group",
        "page": 1, "section": "Sample", "paragraph": 1,
        "evidence_type": "text", "support": "direct"
      },
      "confidence": "high",
      "checks": { "over_broad": "pass", "evidence_sufficient": "pass",
        "relation_correct": "pass", "subject_correct": "pass",
        "source_present": "pass" }
    }
  ],
  "source": { "title": null, "authors": [], "year": null, "venue": null,
    "doi": null, "version": "unknown", "source_file": "sample-paragraph.txt" },
  "unresolvable": [], "uncertainty": ["EXAMPLE output only; not an official case."],
  "change_log": []
}
```

## Local test (run by the builder, 2026-11-26)

Sample input (own writing, clearly labelled): the sample paragraph in
`resources/examples.md`, saved as a plain-text paper file, plus a
hand-built `result.json` with 8 assertions (A01–A08, including one
unsupported assertion A08-form, to exercise the unsupported path).
Commands run:

```bash
python3 scripts/extract.py <sample>.txt --out /tmp/paper.txt   # copied text
python3 scripts/validate.py <sample-result>.json --paper /tmp/paper.txt
# -> 0 error(s), 0 warning(s), 8 nanopublication(s) checked. Exit 0.
python3 scripts/validate.py <bad-result>.json --paper /tmp/paper.txt
# -> correctly FAILED (non-verbatim snippet + duplicate assertion detected).
```

See the exact commands, files, and outcomes in the builder's report to the
parent agent. No official-case data, scores, or logs exist or are claimed.

## Limits

- The Skill splits and binds assertions; it does not judge scientific truth
  beyond the supplied paper, and it cannot verify claims whose evidence is
  only in an illegible figure or in a source the case does not supply.
- Evidence must be verbatim text; paraphrased "evidence" is rejected by the
  validator by design.
- Relation vocabulary is deliberately small; genuinely novel relations use
  `other` + `relation_note`.
- No GitHub account was available to the builder: the 5-point GitHub bonus
  is skipped and no `GITHUB_URL.txt` is included.

## Self-check (before finishing any case)

1. `validate.py` exits 0 on the final `result.json`.
2. Spot-check two assertions: a stranger can find each snippet from its
   location fields in under a minute.
3. `status` matches the evidence (`complete` only if nothing is unsupported
   and no check failed).
4. No field in `result.json` contains a guessed author, year, DOI, or number.
