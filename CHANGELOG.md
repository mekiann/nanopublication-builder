# CHANGELOG — nanopublication-builder

## v1.2 — 2026-11-28 (current)

Built on v1.0 (the 70.67-point version), keeping the good parts of v1.1
(TriG serialization, second worked example) and removing the part most
likely to have cost points. See "Why v1.2 is based on v1.0" below.

### What changed
- **Core first, TriG last and mechanical (workflow).** Steps 1–5 (identify,
  split, bind, check, export) are now explicitly the scored core; Step 6
  (TriG) runs once, after `validate.py` exits 0, as a single mechanical
  command. A TriG failure is a field error in `result.json`, never a reason
  to re-split assertions or re-bind evidence.
- **Single final checklist instead of a gate after every step
  (`resources/step-checklist.md`).** The per-step table is kept as a
  reference, but it is run once after Step 5 (and once more after Step 6),
  not after every step — the repeated verification loops cost budget
  (64 requests / 900 s) without adding checks.
- **New check Q6 — coverage (`resources/quality-checks.md`, Step 2).**
  Every sentence of the target paragraph must be the `source_sentence` of
  at least one assertion, or be noted as non-assertoric in `change_log`.
  `scripts/validate.py --target /app/work/target-paragraph.txt` lists
  uncovered sentences mechanically (warning-level; verified to fire on a
  mutated copy).
- **New check Q7 — numbers evidenced (`resources/quality-checks.md`,
  `resources/evidence-rules.md` E9, `scripts/validate.py`).** Every number
  in an assertion must appear in its evidence snippet, or be derived from
  it by arithmetic only with an `evidence_note`. The check is
  word-boundary aware (the "2"/"3" in "Al2O3" are not flagged). Recorded
  per assertion in `checks.numbers_evidenced` (now a required checks
  field, alongside the original five; `resources/schema.json` updated).
- **New rule S11 — comparisons (`resources/split-rules.md`).** A
  comparison ("X higher than Y") is one `differs_from` assertion plus the
  two underlying value assertions only when both values are stated; a
  comparison derived by arithmetic is `indirect`, confidence at most
  `medium`.
- **New worked example, Appendix C (`resources/examples.md`).** Third
  sample paragraph (catalysis + Table 2): 9 assertions covering table
  evidence (E6), an arithmetic comparison (S11), a causal chain with its
  method split off (S3/S7), and a `contradicted` unsupported case. All
  validated (0 errors, 0 warnings) and serialized (9 nanopublications,
  178 triples, 17,270 bytes, sha256
  `607663702025c7934ba994d8ee52b628593cf2cad1193346008041af530d9afe`).
  The Q7 check caught two draft snippets that had dropped the "350 °C"
  qualifier during construction — they were extended, not explained away.
- **Real-paper end-to-end run (README.md).** Groth, Gibson & Velterop
  (2010), "The anatomy of a nanopublication", *Information Services &
  Use* 30(1–2): 51–56, doi:10.3233/ISU-2010-0613, Section 8 CONCLUSION
  (8 sentences) → 16 assertions, validate 0 errors / 0 warnings,
  coverage 8/8, TriG 16 nanopublications / 317 triples / 31,957 bytes,
  sha256 `a926b13d8d3a346d76a5410acea03d5d57cc1d6c69da87090c0bf945dc56d100`,
  byte-identical on re-run with a pinned timestamp.
- **Fixes:** `resources/nanopub-format.md` title said "three graphs" for a
  four-graph (head + assertion / provenance / publication info) model;
  SKILL.md "five failure modes" → seven; README self-check updated to the
  single checklist.

### Why v1.2 is based on v1.0
- v1.0 scored **70.6667** (attempt 113688, with GitHub link). v1.1 scored
  **66** (attempt 113963) — a 4.67-point regression.
- The v1.0 → v1.1 diff changes **nothing** in the core rules: split-rules,
  evidence-rules, quality-checks, relations, schema, extract.py and
  validate.py are byte-identical between the two versions. v1.1 only
  *added*: Step 6 TriG serialization (`scripts/nanopub.py`,
  `resources/nanopub-format.md`), a checklist gate at the end of *every*
  step (`resources/step-checklist.md`), Step 7 final review, and Appendix B.
- So no single rule can be blamed. The most plausible cause is **added
  workload inside the fixed execution budget (64 model requests, 900 s)**:
  two extra steps plus a verification gate after every step, plus a second
  worked example to read, leave less time and attention for Steps 2–4 —
  the split/bind work that carries the 40-point "actual effect"
  dimension — and a TriG fix loop can send the agent back through Steps
  5–6. Evaluation variance across the 3 cases × 3 repetitions is the
  second candidate (the same Skill can score differently run to run), and
  the other two 00:45 improvements regressed the same day (10: 67 → 66,
  04: 66 → 61.67), which fits a "more steps, less core focus" pattern
  better than a single broken rule.
- v1.2 therefore keeps the genuinely new capability (TriG — it serves the
  "readable / traceable" questions and the innovation dimension) but makes
  it cheap and strictly post-core, removes the per-step gate, and spends
  the freed budget on the core: coverage (completeness) and numbers
  (correctness) checks that directly target the 40-point dimension.

## v1.1 — 2026-11-27 (scored 66, attempt 113963 — regressed vs v1.0)
- Added Step 6 TriG serialization: `scripts/nanopub.py` (result.json →
  TriG, four graphs per nanopublication, deterministic URIs, self-check)
  + `resources/nanopub-format.md`.
- Added Step 7 final review + `resources/step-checklist.md` (per-step
  self-check table, run at the end of every step).
- Added Appendix B to `resources/examples.md` (second worked example,
  battery paragraph, 6 assertions).
- README updated to 7 steps; fixed the stale "no GitHub account" note
  (`GITHUB_URL.txt` present since the GitHub resubmission).
- Validation at build time: trace valid=true (123/123 events); dry-run
  passed (bundle sha256 `0b0f004b…`, 1,071,357 bytes).

## v1.0 — 2026-11-26 (scored 70.6667, attempt 113688, with GitHub link)
- Initial Skill: 5-step workflow (identify → split → bind → check →
  export), `resources/` (split-rules, evidence-rules, quality-checks,
  relations.yaml, schema.json, examples.md with 20 labelled assertions),
  `scripts/` (extract.py, validate.py). No TriG serialization, no
  step-checklist, no CHANGELOG.
- GitHub resubmission (same Skill + `GITHUB_URL.txt`) scored 70.6667,
  the best score for this challenge so far. Leader at the time: 83.0.
