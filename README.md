# Nanopublication Builder — usage & method

Skill: `nanopublication-builder` (`SKILL.md`). It turns a scientific paper's
conclusion paragraph(s) into fine-grained, evidence-bound, traceable
nanopublications and exports machine-readable JSON **and** TriG.

## What it does (7 steps)

1. **Identify** — read `/input/case.json` (authority for `case_id`,
   `output_contract`, input files) and `task.md`; extract the paper text with
   `scripts/extract.py`; save the target paragraph verbatim.
2. **Split** — split the paragraph into atomic assertions (one verifiable
   proposition each; conditions/scope preserved; coordination split,
   causation kept whole) per `resources/split-rules.md`.
3. **Bind** — attach the minimal sufficient verbatim evidence snippet +
   exact location (page/section/paragraph) per assertion, marked direct vs
   indirect, per `resources/evidence-rules.md`.
4. **Check** — run the seven quality checks in `resources/quality-checks.md`
   (over-broad, insufficient evidence, wrong relation, subject confusion,
   missing source, incomplete coverage, number without evidence), then the
   mechanical validator. The single final checklist in
   `resources/step-checklist.md` is run once after export, not after every
   step — the core work is where the score lives, and repeated verification
   loops cost budget without adding checks.
5. **Export** — write `/app/output/result.json` per `resources/schema.json`
   (plus every field the case's `output_contract` requires) and a
   human-readable `/app/output/nanopublications.md`. Save a partial
   `result.json` early and improve it incrementally.
6. **Serialize** — derive `/app/output/nanopublications.trig` from
   `result.json` with `scripts/nanopub.py`: one nanopublication per
   assertion, four named graphs each (head / assertion / provenance /
   publication info) per `resources/nanopub-format.md`. Mechanical, run
   once, last — after `validate.py` exits 0. A TriG failure is a field
   error in `result.json`, never a reason to re-split or re-bind.
7. **Final review** — spot-check two assertions at random, confirm no
   guessed metadata, confirm the `.trig` was regenerated after the last
   `result.json` change, record decisions in `change_log`
   (`resources/step-checklist.md`, Step 7 row).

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
python3 scripts/validate.py /app/output/result.json --paper /app/work/paper.txt --target /app/work/target-paragraph.txt --contract /input/case.json
# --target checks coverage (Q6); --contract (v1.3) checks every
# output_contract field is present with the same name.

# 5. Serialize to TriG (must exit 0; self-checks before writing)
python3 scripts/nanopub.py /app/output/result.json --out /app/output/nanopublications.trig
# For a byte-identical re-run, pin the creation timestamp:
# python3 scripts/nanopub.py /app/output/result.json --out /app/output/nanopublications.trig --created 2026-11-27T00:00:00Z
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
  authoritative) and `/app/output/nanopublications.trig` (derived TriG
  serialization, one nanopublication per assertion, four named graphs
  each — see `resources/nanopub-format.md`; regenerate it after any
  `result.json` change, never hand-edit it).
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
        "source_present": "pass", "numbers_evidenced": "pass",
        "reason": "all checks pass" }
    }
  ],
  "source": { "title": null, "authors": [], "year": null, "venue": null,
    "doi": null, "version": "unknown", "source_file": "sample-paragraph.txt" },
  "unresolvable": [], "uncertainty": ["EXAMPLE output only; not an official case."],
  "change_log": []
}
```

## Local test (run by the builder, 2026-11-26; extended 2026-11-27)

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

TriG serialization test (2026-11-27, on a 6-assertion `result.json`
built from the same sample paragraph, A01–A05 supported + A06
unsupported; and on the Appendix B battery paragraph, A01–A05 supported
+ A06 unsupported):

```bash
python3 scripts/nanopub.py <sample-result>.json --out out.trig --created 2026-11-27T00:00:00Z
# -> wrote out.trig (11,337 bytes): 6 nanopublication(s), 116 triple(s),
#    1 unsupported (evidenceStatus recorded, no snippet invented). Self-check passed. Exit 0.
# -> second run with the same --created timestamp: byte-identical (cmp clean).
# -> sample B: 6 nanopublication(s), 120 triple(s), 12,134 bytes. Exit 0.
python3 scripts/nanopub.py <bad-result>.json --out bad.trig
# -> correctly FAILED (missing top-level field). Exit 1.
python3 scripts/nanopub.py <sample-result>.json --out bad2.trig --base-uri https://example.org/np
# -> correctly FAILED (base URI must end with / or #). Exit 1.
```

Sample A TriG sha256: `4ade6031a37c6949d8feafc46de9566531e8793bf8ced7018940841052af6096`
(11,337 bytes, `--created 2026-11-27T00:00:00Z`, default base URI).
Unsupported assertions serialize with `ex:evidenceStatus "unsupported"`
and no snippet triple — verified in the A06 provenance graph of both samples.

## Local test, v1.2 (run by the builder, 2026-11-28)

Two new runs, both with the v1.2 validator (`--target` coverage check,
Q7 numbers check, subject-in-snippet warning):

**1. Real paper (not a sample):** Groth, Gibson & Velterop (2010), "The
anatomy of a nanopublication", *Information Services & Use* 30(1–2):
51–56, doi:10.3233/ISU-2010-0613 — Section 8 CONCLUSION (2 paragraphs,
8 sentences), text as printed in the publisher PDF text layer. The Skill
was run end-to-end on it (split → bind → 7 checks → export → TriG):

```bash
python3 scripts/validate.py result.json --paper paper.txt --target target-paragraph.txt
# -> 0 error(s), 0 warning(s), 16 nanopublication(s) checked. Exit 0.
#    Coverage audit (Q6): 8/8 target sentences covered by >=1 assertion.
python3 scripts/nanopub.py result.json --out out.trig --created 2026-11-28T00:00:00Z
# -> wrote out.trig (31,957 bytes): 16 nanopublication(s), 317 triple(s),
#    0 unsupported. Self-check passed. Exit 0.
# -> second run with the same --created timestamp: byte-identical (cmp clean).
```

Groth TriG sha256:
`a926b13d8d3a346d76a5410acea03d5d57cc1d6c69da87090c0bf945dc56d100`
(31,957 bytes, `--created 2026-11-28T00:00:00Z`, default base URI).
Page numbers are `null` in this run (the HTML text layer carries no PDF
page numbers — recorded honestly in `uncertainty`, section + paragraph
given instead); the printed typo "facilate" is kept verbatim in the
snippet while the assertion paraphrases it as "facilitate".

**2. Appendix C (third sample paragraph, catalysis + Table 2):** 9
assertions (8 supported + 1 `contradicted` unsupported):

```bash
python3 scripts/validate.py result.json --paper paper.txt --target target-paragraph.txt
# -> 0 error(s), 0 warning(s), 9 nanopublication(s) checked. Exit 0.
python3 scripts/nanopub.py result.json --out out.trig --created 2026-11-28T00:00:00Z
# -> wrote out.trig (17,270 bytes): 9 nanopublication(s), 178 triple(s),
#    1 unsupported (evidenceStatus recorded, no snippet invented). Self-check passed. Exit 0.
# -> second run with the same --created timestamp: byte-identical (cmp clean).
```

Appendix C TriG sha256:
`607663702025c7934ba994d8ee52b628593cf2cad1193346008041af530d9afe`
(17,270 bytes, `--created 2026-11-28T00:00:00Z`, default base URI).

**3. Negative tests of the two new validator checks** (mutated copies of
the Appendix C result, both correctly warn and exit 0): dropping the
assertion for one target sentence → `warning: coverage (Q6): target
sentence has no assertion: No N2O was detected above the 5 ppm
detection limit.`; changing an assertion's "94%" to "95%" →
`warning: A01: number(s) ['95'] in assertion but not in evidence
snippet (Q7; ...)`. The Q7 check is word-boundary aware: the "2" and
"3" in "Al2O3" are not flagged as unevidenced numbers.

See the exact commands, files, and outcomes in the builder's report to the
parent agent. No official-case data, scores, or logs exist or are claimed.

## Local test, v1.3 (run by the builder, 2026-11-29)

**Why v1.3 is a fix-and-slim release, not another expansion.** v1.0 scored
70.6667, v1.1 scored 66, v1.2 scored 63.67 — every round that added steps,
gates, or worked examples regressed. v1.3 therefore adds no new workflow
step, no new gate, and no new appendix. It fixes two real defects found by
auditing v1.2 against its own schema, adds one mechanical check, fixes the
sentence splitter, and trims redundant text (net agent-read size roughly
unchanged: SKILL.md +1.4 KB for the contract rule, examples.md −0.6 KB
of duplicated TriG dumps). Details in CHANGELOG.md.

**1. Real paper (not a sample):** Vaswani et al. (2017), "Attention Is All
You Need", arXiv:1706.03762 — Section 7 Conclusion (5 paragraphs,
8 sentences), text as printed in the arXiv HTML layer fetched 2026-11-29
from https://arxiv.org/html/1706.03762. The Skill was run end-to-end on
it with v1.3 (split → bind → 7 checks → contract check → export → TriG):

```bash
python3 scripts/validate.py result.json --paper paper.txt --target target-paragraph.txt --contract case.json
# -> 0 error(s), 0 warning(s), 12 nanopublication(s) checked. Exit 0.
#    Coverage audit (Q6): 8/8 target sentences covered by >=1 assertion.
#    Contract check: all 7 output_contract fields present.
python3 scripts/nanopub.py result.json --out out.trig --created 2026-11-29T00:00:00Z
# -> wrote out.trig (25,986 bytes): 12 nanopublication(s), 232 triple(s),
#    0 unsupported. Self-check passed. Exit 0.
# -> second run with the same --created timestamp: byte-identical (cmp clean).
```

Transformer TriG sha256:
`68fee87b024bb0853c7471733037e28be24bdd621028bbf635ed39319c9f83a8`
(25,986 bytes, `--created 2026-11-29T00:00:00Z`, default base URI).
12 assertions (8 high, 4 medium — the medium ones are stated plans/goals,
not observed results). Page numbers are `null` in this run (the arXiv HTML
text layer carries no PDF page numbers — recorded honestly in
`uncertainty`, section + paragraph given instead); venue is `null` (not
stated on the arXiv record). The printed "another research goals" is kept
verbatim in the snippet while the assertion paraphrases it as "goal".
The A07 snippet spans two contiguous sentences of the same paragraph to
resolve "the former task" (WMT 2014 English-to-German); A05/A06 phrase
the "we achieve a new state of the art" claim with the task as subject so
the subject is evidenced verbatim (see `change_log` in `result.json`).

**2. Negative tests of the new `--contract` check** (mutated copies of the
Transformer result, both behaving as designed): deleting `change_log`
from `result.json` → `error: missing output_contract field: change_log
(required by case.json)`, exit 1; dropping the A12 assertion →
`warning: coverage (Q6): target sentence has no assertion: The code we
used to train and evaluate our models is available at ...`, exit 0.

**3. Sentence-splitter fix (v1.3):** the paragraph "The model (see
Fig. 2, e.g. the encoder) works well. It trains fast, i.e. in hours.
Smith et al. reported this. A second sentence follows." now splits into
4 sentences, not 7 fragments — abbreviations no longer split sentences.
Contract parsing accepts dict, list, and nested `required` shapes, and
rejects an unrecognised shape with an error (unit-tested, see the
builder's report).

Run files: `~/workspace/bohrium/09-v13-run/` (`paper.txt`,
`target-paragraph.txt`, `source.json`, `case.json`, `result.json` sha256
`b18f39738fdee454f20ae388cb533b2d9e6330c958593d6497dec841298b9da6`,
`nanopublications.trig`, `nanopublications.md`).

## Limits

- The Skill splits and binds assertions; it does not judge scientific truth
  beyond the supplied paper, and it cannot verify claims whose evidence is
  only in an illegible figure or in a source the case does not supply.
- Evidence must be verbatim text; paraphrased "evidence" is rejected by the
  validator by design.
- Relation vocabulary is deliberately small; genuinely novel relations use
  `other` + `relation_note`.
- No GitHub account was available to the original builder, so the first
  submission had no `GITHUB_URL.txt`. The GitHub account now exists
  (`mekiann`) and the submission root carries `GITHUB_URL.txt`:
  first line `https://github.com/mekiann/nanopublication-builder`,
  second line `SKILL.md`. Do not delete or change it.

## Self-check (before finishing any case)

1. `validate.py` exits 0 on the final `result.json`.
2. `nanopub.py` exits 0 and its self-check line reports 4 graphs per
   nanopublication; the `.trig` file was regenerated after the last
   `result.json` change.
3. Spot-check two assertions: a stranger can find each snippet from its
   location fields in under a minute.
4. `status` matches the evidence (`complete` only if nothing is unsupported
   and no check failed).
5. No field in `result.json` contains a guessed author, year, DOI, or number.
6. Run the single final checklist in `resources/step-checklist.md` once —
   every row's "how to verify" column passes. Do not loop the review.
