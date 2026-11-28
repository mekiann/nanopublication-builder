# Quality checks (reproducible decision criteria)

Run all seven checks on EVERY assertion. Record `pass` / `fail` + a
one-line `reason` in the assertion's `checks` object. A check fails on the
evidence below — not on a feeling. Q1–Q5 and Q7 are per-assertion and
live in `checks` (`over_broad`, `evidence_sufficient`, `relation_correct`,
`subject_correct`, `source_present`, `numbers_evidenced`); Q6 is per-run
and is recorded in `change_log` (see below).

## Q1 — Over-broad assertion
FAIL if any of these holds:
- a qualifier present in the source sentence (organism, dose, temperature,
  subgroup, time window, "in this study") is missing from the assertion;
- two propositions from rule S1 are merged into one assertion;
- the assertion text is the whole source paragraph (or >90% of its words).
PASS otherwise. Fix: re-split (split-rules S2/S4) and re-bind evidence.

## Q2 — Insufficient evidence
FAIL if any of these holds:
- `evidence` is null while `confidence` is not `low`;
- the snippet is a paraphrase (validator: not a substring of the paper text);
- the snippet supports only part of the assertion (e.g. the direction but
  not the number, the subject but not the comparison);
- the snippet is longer than 400 characters with no justification in
  `evidence_note`.
PASS otherwise. Fix: shorten/extend the snippet, or mark unsupported (E7).

## Q3 — Wrong relation type
FAIL if any of these holds:
- the relation is `causes` but the source only reports co-occurrence or
  correlation (no intervention / mechanism stated);
- the relation is `increases`/`decreases` but the source gives no direction;
- the relation contradicts the source verb (e.g. source "inhibited",
  relation `promotes`);
- relation is `other` with no `relation_note`.
PASS otherwise. Fix: pick the weaker correct term (relations.yaml) and note it.

## Q4 — Subject confusion
FAIL if any of these holds:
- the assertion's subject is a different entity from the evidence's subject
  (method vs result; subgroup vs whole sample; one material vs another);
- a pronoun in the source was resolved to the wrong entity (re-check the
  two preceding sentences);
- the subject is a paper/study but the relation describes a physical effect,
  or vice versa.
PASS otherwise. Fix: correct the subject, or mark `unresolved_subject`.

## Q5 — Missing source
FAIL if any of these holds:
- `source.title`, `source.authors`, `source.year`, or `source.source_file`
  is missing/empty;
- `source.version` is missing (use the literal string `"unknown"` instead
  of leaving it blank — that counts as present-with-unknown);
- any assertion's evidence location (`page`/`section`/`paragraph` or
  `figure_or_table`) is missing.
PASS otherwise. Fix: re-read the title page / case file; if truly absent,
record `null` + an `unresolvable` entry — that is honest, not a fail, for
title/authors/year, but the evidence location must always be present.

## Q6 — Incomplete coverage (per run, not per assertion)
FAIL if any of these holds:
- a sentence of the target paragraph is not the `source_sentence` of any
  assertion and is not noted as non-assertoric in `change_log`;
- an assertion's `source_sentence` is not a sentence of the target
  paragraph (wrong paragraph was split).
PASS otherwise. Fix: re-read the uncovered sentence and split it, or
record in `change_log` why it carries no assertion (pure transition,
section pointer, restatement of a heading). Mechanical help:
`scripts/validate.py ... --target /app/work/target-paragraph.txt` warns
on every uncovered sentence. Record the audit in `change_log`, e.g.
`{"step": "Step 2 coverage audit", "note": "8/8 target sentences covered
by >=1 assertion; 0 non-assertoric"}`.

## Q7 — Number without evidence (`checks.numbers_evidenced`)
FAIL if any of these holds:
- a number, percentage, or unit-bearing value in the assertion does not
  appear in its evidence snippet;
- the assertion rounds, converts, or re-units a number from the snippet
  (split-rules S5 forbids this — copy numbers exactly as printed).
PASS if every number in the assertion appears in the snippet, or follows
from the snippet by arithmetic only (evidence-rules E4) with the
derivation named in `evidence_note`. Fix: extend the snippet to include
the number, or correct the assertion to the printed value. Mechanical
help: `scripts/validate.py` warns on numbers missing from the snippet
(arithmetic-derived numbers are warned too — clear them with an
`evidence_note`, do not silence them by editing the assertion).

## Dedup / merge rule (applied before export)
Normalise assertion text (lowercase, collapse whitespace, strip trailing
punctuation). Exact normalised duplicates: keep the first, drop the rest,
note the merge in `change_log`. Near-duplicates differing by a qualifier or
a number are NOT duplicates — keep both.

## Self-check the agent must run before finishing
1. `python3 scripts/validate.py /app/output/result.json --paper /app/work/paper.txt --target /app/work/target-paragraph.txt --contract /input/case.json`
   exits 0 with no unexplained warnings (coverage Q6 and numbers Q7
   warnings included) and no missing `output_contract` field (v1.3:
   a missing contract field is an error — add the field verbatim, or
   `null` + an `unresolvable` note if its value cannot be determined,
   never omit it; see SKILL.md Step 5, contract-merge rule).
2. Every assertion can be checked by a stranger in under a minute from its
   location fields alone (spot-check two at random).
3. No assertion text equals a whole paragraph (Q1 guard — the validator
   checks this mechanically).
4. `status` matches the evidence: `complete` only if no assertion is
   unsupported and no check failed.
5. `change_log` records the Step 2 coverage audit (Q6: sentences covered /
   total) and every merge/fix/decision.
