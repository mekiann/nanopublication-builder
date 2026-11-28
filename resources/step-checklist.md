# Final checklist — run ONCE, not after every step （单次终检）

Run this checklist **once** after Step 5 (export), and once more after
Step 6 (TriG). Do NOT run it after every step: the core work (Steps 1–5)
is where the score lives, and re-verifying after each step costs budget
without adding checks — a step's own output is verified when the next
step consumes it, and the validator catches mechanical errors at Step 5.

Work through the table top to bottom. A row fails → fix the named step,
then re-run this checklist once. Two consecutive failed runs on the same
row means the step's input is the problem: re-read `case.json` / `task.md`
and the paper text instead of patching the output.

| Step | Must have produced (where) | How to verify (one pass) | On failure → fix |
|---|---|---|---|
| 1. Identify | `/app/work/target-paragraph.txt` (verbatim paragraph + location); `/app/work/source.json` (metadata from the paper only) | Re-open the paper at the recorded page/section: the quoted paragraph is character-identical; every metadata field is either visible in the paper/`case.json` or `null` with an `unresolvable` note. | Wrong paragraph → re-read `case.json`/`task.md` and re-quote; do NOT start splitting. Missing metadata → record `null`, never guess. |
| 2. Split | Partial `/app/output/result.json` with all assertions (ids A01… in order), `source_sentence` per assertion | Every assertion passes split-rules S1 (one proposition, TRUE/FALSE/UNKNOWN test) and S4 (all qualifiers kept); no assertion is a whole paragraph (validator Q1 guard); **coverage (Q6): every sentence of the target paragraph is a `source_sentence` of ≥1 assertion, or is noted as non-assertoric in `change_log`** — run `python3 scripts/validate.py /app/output/result.json --paper /app/work/paper.txt --target /app/work/target-paragraph.txt` and clear its coverage warnings. | Over-broad or merged assertion → re-split per S2/S4 and re-save; uncovered sentence → split it or record why it carries no assertion. Keep the old partial file until the new one validates. |
| 3. Bind evidence | `evidence` filled per assertion (`snippet`, `page`, `section`, `paragraph`, `support`) | Each snippet is a verbatim substring of `/app/work/paper.txt` (validator checks this mechanically); location fields let a stranger find the snippet in under a minute; `direct` vs `indirect` classified per evidence-rules E4; **every number in an assertion appears in its snippet, or is arithmetic-derived with an `evidence_note` (Q7)** — the validator warns on missing numbers. | Snippet not verbatim → re-copy from the extracted text. No supporting snippet → mark `unsupported`, `evidence: null`, `confidence: low`, entry in `unresolvable` (E7); never write a snippet from memory. |
| 4. Quality checks | `checks` per assertion (pass/fail + reason); failures listed in `uncertainty` | All seven checks in `resources/quality-checks.md` (Q1–Q7) applied to EVERY assertion; any `fail` has a one-line reason and a fix or an honest `partial` status. | A check fails → fix the assertion/evidence/relation (see Q1–Q7 "Fix" lines) and re-run this step; do not mark it `pass` to move on. |
| 5. Export JSON | `/app/output/result.json` (+ `/app/output/nanopublications.md` mirror) | `python3 scripts/validate.py /app/output/result.json --paper /app/work/paper.txt --target /app/work/target-paragraph.txt --contract /input/case.json` exits 0; `status` matches the evidence (`complete` only if nothing is unsupported and no check failed); every `output_contract` field is present with the same name (v1.3 — the validator errors on a missing one). | Validator error → fix the named assertion/field and re-run until exit 0. Validator warning → explain it in `uncertainty` or fix it; never ship with an unexplained warning. Missing contract field → add it verbatim (`null` + `unresolvable` note if unknowable), never rename a schema field. |
| 6. Serialize TriG | `/app/output/nanopublications.trig` | `python3 scripts/nanopub.py /app/output/result.json --out /app/output/nanopublications.trig` exits 0 and prints its self-check line (N nanopublications, M triples, 4 graphs each); spot-check one nanopublication against `resources/nanopub-format.md`. | Script error → fix the named `result.json` field and re-run; never hand-edit the `.trig` (it is derived; `result.json` is authoritative). A TriG failure never sends you back to re-split or re-bind. |
| 7. Final review | `change_log` in `result.json` (merges, fixes, decisions) | Spot-check two assertions at random: a stranger finds each snippet from its location fields alone in under a minute; no field contains a guessed author, year, DOI, or number; `nanopublications.md` matches `result.json`; the `.trig` was regenerated after the last `result.json` change. | Any mismatch → correct `result.json`, re-run Steps 5–6 once, and note the correction in `change_log`. Then stop — do not loop the review. |

## Failure-mode quick reference (from SKILL.md, kept here for the run)

- Scanned PDF / no text layer → `status: "partial"`, reason
  `no_text_layer`; Step 2 never starts; no text is invented.
- Source file missing → `status: "unjudgeable"`; no assertions are
  produced; the missing path is recorded in `unresolvable`.
- Evidence only in a figure/table → caption + printed values quoted,
  `evidence_type` figure/table, `confidence` at most `medium`.
- Two sources conflict → keep both assertions, note the conflict in
  `uncertainty`, do not silently pick one.
- Assertion has no supporting snippet → keep it, `evidence: null`,
  `confidence: "low"`, reason in `unresolvable`.
- Validator reports a non-verbatim snippet → re-copy the snippet from
  the extracted text, or mark the assertion unsupported.
- Validator reports an uncovered target sentence (Q6) → split that
  sentence or record in `change_log` why it carries no assertion.
- Validator reports a number missing from a snippet (Q7) → extend the
  snippet to include the number, or correct the assertion; an
  arithmetic-derived number needs an `evidence_note`.
