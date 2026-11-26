# 20 example assertions (EXAMPLES — not official cases)

Source: the Skill author's own sample paragraph, written for this Skill.
It is NOT from any official Bohrium case, paper, or benchmark. Use it only
to learn the format.

> SAMPLE PARAGRAPH (own writing, labelled sample): "At 25 °C, catalyst C
> increased the yield of product P by 32% compared with the control group,
> and reduced the reaction time from 6 h to 2 h. The improvement was
> measured by gas chromatography. In mice, drug D lowered blood pressure
> by 18 mmHg after 4 weeks of treatment, but no significant change was
> observed in heart rate. Drug D was associated with mild nausea in 3 of
> 40 participants. The authors suggest that the effect may be mediated by
> receptor R. No data were reported for doses above 50 mg."

Each example below follows the schema: id, assertion, subject, relation,
object, conditions, evidence snippet (verbatim from the sample paragraph
above), location (sample pages are illustrative), support, confidence.

1. A01 — assertion: "At 25 °C, catalyst C increased the yield of product P by 32% compared with the control group." subject: catalyst C; relation: increases; object: "yield of product P by 32% compared with the control group"; conditions: ["at 25 °C"]; snippet: "catalyst C increased the yield of product P by 32% compared with the control group"; support: direct; confidence: high.
2. A02 — assertion: "At 25 °C, catalyst C reduced the reaction time from 6 h to 2 h." subject: catalyst C; relation: decreases; object: "reaction time from 6 h to 2 h"; conditions: ["at 25 °C"]; snippet: "reduced the reaction time from 6 h to 2 h"; support: direct; confidence: high.
3. A03 — assertion: "The improvement in yield was measured by gas chromatography." subject: improvement in yield; relation: measures; object: "gas chromatography"; conditions: []; snippet: "The improvement was measured by gas chromatography."; support: direct; confidence: high. (Note: "the improvement" resolved to the yield improvement in A01 — see split-rules S9.)
4. A04 — assertion: "In mice, drug D lowered blood pressure by 18 mmHg after 4 weeks of treatment." subject: drug D; relation: decreases; object: "blood pressure by 18 mmHg after 4 weeks of treatment"; conditions: ["in mice", "after 4 weeks of treatment"]; snippet: "In mice, drug D lowered blood pressure by 18 mmHg after 4 weeks of treatment"; support: direct; confidence: high.
5. A05 — assertion: "In mice, drug D caused no significant change in heart rate." subject: drug D; relation: other (relation_note: "no significant change in"); object: "heart rate"; conditions: ["in mice"]; snippet: "no significant change was observed in heart rate"; support: direct; confidence: high. (Hedge/negation kept — split-rules S8.)
6. A06 — assertion: "Drug D was associated with mild nausea in 3 of 40 participants." subject: drug D; relation: associated_with; object: "mild nausea in 3 of 40 participants"; conditions: []; snippet: "Drug D was associated with mild nausea in 3 of 40 participants."; support: direct; confidence: high. (associated_with, NOT causes — no causal claim in the source.)
7. A07 — assertion: "The authors suggest that the effect of drug D may be mediated by receptor R." subject: authors; relation: reports; object: "the effect of drug D may be mediated by receptor R"; conditions: []; snippet: "The authors suggest that the effect may be mediated by receptor R."; support: direct; confidence: medium. (Interpretation, not observation — split-rules S6.)
8. A08 — assertion: "No data were reported for doses of drug D above 50 mg." subject: drug D; relation: other (relation_note: "no data reported for"); object: "doses above 50 mg"; conditions: []; snippet: "No data were reported for doses above 50 mg."; support: direct; confidence: high. (An explicit absence is itself an assertion.)
9. A09 — BAD EXAMPLE (over-broad, Q1 fail): "Catalyst C increased yield." — drops "by 32%", "at 25 °C", and "compared with the control group". Do NOT produce assertions like this.
10. A10 — BAD EXAMPLE (wrong relation, Q3 fail): "Catalyst C causes higher yield." — the source reports an observed increase, not a proven causal mechanism; `increases` is correct, `causes` is not.
11. A11 — BAD EXAMPLE (subject confusion, Q4 fail): "Gas chromatography increased the yield of product P by 32%." — the instrument measured the improvement; it did not cause it.
12. A12 — BAD EXAMPLE (insufficient evidence, Q2 fail): "Drug D lowered blood pressure by 18 mmHg in humans." — the source says "in mice"; the snippet does not support the human claim.
13. A13 — BAD EXAMPLE (whole paragraph as one assertion, Q1 fail): the entire sample paragraph pasted into the `assertion` field. Never do this.
14. A14 — assertion: "The reaction time with catalyst C was 2 h." subject: reaction time with catalyst C; relation: equals; object: "2 h"; conditions: ["at 25 °C"]; snippet: "reduced the reaction time from 6 h to 2 h"; support: indirect (the value 2 h follows from the stated change, not a standalone sentence); confidence: medium.
15. A15 — assertion: "The control-group reaction time was 6 h." subject: control-group reaction time; relation: equals; object: "6 h"; conditions: ["at 25 °C"]; snippet: "reduced the reaction time from 6 h to 2 h"; support: indirect; confidence: medium.
16. A16 — assertion: "Mild nausea occurred in 3 of 40 participants." subject: mild nausea; relation: occurs_in; object: "3 of 40 participants"; conditions: []; snippet: "mild nausea in 3 of 40 participants"; support: direct; confidence: high.
17. A17 — assertion: "Blood pressure was measured after 4 weeks of treatment with drug D." subject: blood pressure; relation: measures; object: "after 4 weeks of treatment"; conditions: ["in mice"]; snippet: "after 4 weeks of treatment"; support: indirect (time window only; the measurement itself is implied); confidence: medium.
18. A18 — UNSUPPORTED EXAMPLE: "Drug D is safe at doses above 50 mg." — no evidence in the sample paragraph (A08 states the opposite: no data). Output form: evidence: null, confidence: low, unresolvable reason: `no_supporting_snippet`.
19. A19 — assertion: "Catalyst C was tested at 25 °C." subject: catalyst C; relation: occurs_in; object: "25 °C"; conditions: []; snippet: "At 25 °C, catalyst C increased the yield"; support: direct; confidence: high.
20. A20 — DEDUP EXAMPLE: A01 and the sentence "catalyst C increased the yield of product P by 32% compared with the control group" appearing twice in a paper produce ONE assertion (keep A01, note the merge in `change_log`). A01 and A19 are NOT duplicates — different propositions.

Source metadata for the sample (illustrative only): title: null (sample has
no paper), authors: [], year: null, version: "unknown", source_file:
"sample-paragraph.txt". A real case must fill these from the actual paper.
