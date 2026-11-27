# Assertion-splitting rules (拆得细)

Goal: every assertion is a single proposition that can be judged true or false
on its own, with nothing essential left out and nothing extra smuggled in.

## Rule S1 — One proposition per assertion
Split until each item has exactly one subject, one relation, one object.
Test: can you write "TRUE / FALSE / UNKNOWN" next to it without a "partly"?
If the answer is "partly", split further.

## Rule S2 — Split coordination
`A and B`, `A, B and C`, semicolon lists: one assertion per conjunct, each
keeping the shared subject/verb if the sentence shares them.
Example: "The catalyst increased yield and reduced waste." ->
A1: catalyst increases yield. A2: catalyst reduces waste.
Exception: keep together only when the conjunction itself is the claim
("A and B together produce C" — the joint action is the proposition).

## Rule S3 — Keep causation whole, split the mechanism
`X causes Y` stays ONE assertion with relation `causes`. If the sentence
also gives the mechanism ("by binding Z"), the mechanism is a separate
assertion with its own relation.
Example: "Heat denatures the protein by disrupting hydrogen bonds." ->
A1: heat causes protein denaturation (`causes`).
A2: heat disrupts hydrogen bonds (`causes` / `other`, note the phrase).

## Rule S4 — Preserve conditions and scope
Every qualifier that changes truth stays attached, in `conditions` AND in
the assertion text: organism, sample, temperature, pH, dose, time window,
subgroup, instrument, "in this study". Dropping a qualifier is the single
most common way to create a false assertion (see quality-check Q1).
Example: "In mice, drug D lowered blood pressure." -> assertion keeps
"in mice"; conditions: ["in mice"].

## Rule S5 — Numbers, units, directions, comparators are content
"Increased by 32%" is a different assertion from "increased". "Higher than
the control group" is different from "higher". Copy numbers and units exactly
as printed; never round, never convert units, never drop "approximately" /
"~" / "±" qualifiers.

## Rule S6 — Separate result from interpretation
A sentence that states a result AND what it means yields two assertions:
the observation (relation: increases / measures / occurs_in …) and the
interpretation (relation: `other` or `associated_with`, with `relation_note`
"interpreted as / suggests"). Mark interpretation assertions `confidence`
at most `medium`.

## Rule S7 — Separate method from finding
"This was measured by X" (method, relation `measures` / `enables`) is not
the same assertion as the measured value. Split them.

## Rule S8 — Negation and hedging stay in the assertion
"Did not increase", "no significant difference", "may improve", "suggests":
keep the negation / hedge verbatim. Never turn "no significant change" into
"no change", and never drop "may" / "suggests".

## Rule S9 — Pronouns must be resolved, or the assertion is rejected
Replace "it / they / this" with the explicit entity from the surrounding
sentences. If the referent cannot be resolved from the paper, mark the
assertion `unsupported` with reason `unresolved_subject` — do not guess.

## Rule S10 — Dedup and merge
After splitting, normalise each assertion (lowercase, strip punctuation and
extra spaces) and merge exact duplicates, keeping the first id and noting the
merge in `change_log`. Near-duplicates that differ only by a qualifier are
NOT duplicates — keep both (they differ in truth conditions).

## Rule S11 — Comparisons: one comparison assertion, values stay separate
`X is higher / better / larger than Y` is ONE assertion about the
comparison itself (relation `differs_from`, or `increases`/`decreases` /
`improves` when the direction and the metric are stated), with the two
compared values in the object text. The two underlying value assertions
("X is 94%", "Y is 61%") are separate assertions ONLY when both values
are stated in the paper — never invent the missing value to complete the
pair. A comparison that follows from two stated values by arithmetic only
is `indirect` (evidence-rules E4) and `confidence` at most `medium`.
Example: "Pt/Al2O3 converted 94% of NO, compared with 61% for Cu-ZSM-5."
-> A1: Pt/Al2O3 converted 94% of NO. A2: Cu-ZSM-5 converted 61% of NO.
A3: Pt/Al2O3 converted more NO than Cu-ZSM-5 (94% versus 61%)
(`differs_from`, indirect, medium).

## Worked mini-case
Source sentence: "At 25 °C, catalyst C increased the yield of product P
by 32% compared with the control, and reduced reaction time from 6 h to 2 h."
- A1: subject=catalyst C, relation=increases, object="yield of product P by 32% compared with the control", conditions=["at 25 °C"].
- A2: subject=catalyst C, relation=decreases, object="reaction time from 6 h to 2 h", conditions=["at 25 °C"].
Two assertions, not one; the temperature stays on both; both numbers kept.
