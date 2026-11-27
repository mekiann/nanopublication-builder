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

---

# Appendix B — End-to-end worked example (second sample paragraph)

A complete run of the whole pipeline on a second sample paragraph, in a
different domain (batteries), to show the Skill works beyond the first
sample. Same warning as above: the Skill author's own writing, NOT an
official case. All six assertions below were validated with
`scripts/validate.py` (0 errors, 0 warnings) and serialized with
`scripts/nanopub.py` (6 nanopublications, 120 triples, 12,134 bytes) —
the TriG block quoted here is copied from that real output.

> SAMPLE PARAGRAPH B (own writing, labelled sample): "At 25 °C, the
> silicon-graphite anode retained 82% of its initial capacity after 500
> charge-discharge cycles, while the graphite-only control retained 91%.
> The capacity loss was attributed to silicon particle cracking, observed
> by scanning electron microscopy. No swelling data were reported for
> cycles beyond 500."

- A01 — assertion: "At 25 °C, the silicon-graphite anode retained 82% of its initial capacity after 500 charge-discharge cycles." subject: silicon-graphite anode; relation: other (relation_note: "retained"); object: "82% of its initial capacity after 500 charge-discharge cycles"; conditions: ["at 25 °C"]; snippet: "the silicon-graphite anode retained 82% of its initial capacity after 500 charge-discharge cycles"; support: direct; confidence: high. ("retained" has no term in the controlled vocabulary — `other` + `relation_note`, never a forced wrong relation.)
- A02 — assertion: "At 25 °C, the graphite-only control retained 91% of its initial capacity after 500 charge-discharge cycles." subject: graphite-only control; relation: other (relation_note: "retained"); object: "91% of its initial capacity after 500 charge-discharge cycles"; conditions: ["at 25 °C"]; snippet: "the graphite-only control retained 91%"; support: direct; confidence: high.
- A03 — assertion: "At 25 °C, the silicon-graphite anode retained less capacity after 500 charge-discharge cycles than the graphite-only control (82% versus 91%)." subject: silicon-graphite anode; relation: differs_from; object: "capacity retention after 500 charge-discharge cycles (82% versus 91%)"; conditions: ["at 25 °C"]; snippet: "the silicon-graphite anode retained 82% of its initial capacity after 500 charge-discharge cycles, while the graphite-only control retained 91%"; support: indirect (the comparison follows from the two stated values by arithmetic only — evidence_note names this); confidence: medium.
- A04 — assertion: "The capacity loss was attributed to silicon particle cracking." subject: capacity loss; relation: other (relation_note: "was attributed to"); object: "silicon particle cracking"; conditions: []; snippet: "The capacity loss was attributed to silicon particle cracking"; support: direct; confidence: medium. (Interpretation, not observation — split-rules S6.)
- A05 — assertion: "Silicon particle cracking was observed by scanning electron microscopy." subject: silicon particle cracking; relation: other (relation_note: "observed by"); object: "scanning electron microscopy"; conditions: []; snippet: "observed by scanning electron microscopy"; support: direct; confidence: high. (Method separated from finding — split-rules S7.)
- A06 — UNSUPPORTED EXAMPLE: "No swelling occurred in the anode beyond 500 cycles." — the paragraph only states that no swelling data were reported. Output form: evidence: null, confidence: low, unresolvable reason: `no_supporting_snippet`. (Absence of data is not evidence of absence — evidence-rules E7.)

TriG serialization of A01 (real output of `scripts/nanopub.py`,
`--created 2026-11-27T00:00:00Z`):

```trig
<https://example.org/nanopub/EXAMPLE-sample-paragraph-B/A01#assertion> {
  <https://example.org/nanopub/entity/silicon-graphite-anode> rdfs:label "silicon-graphite anode" ;
    rdfs:comment "relation: retained" ;
    npv:other "82% of its initial capacity after 500 charge-discharge cycles" .
  <https://example.org/nanopub/EXAMPLE-sample-paragraph-B/A01#assertion> rdf:value "At 25 °C, the silicon-graphite anode retained 82% of its initial capacity after 500 charge-discharge cycles." ;
    ex:confidence "high" .
  <https://example.org/nanopub/EXAMPLE-sample-paragraph-B/A01#assertion> npv:hasCondition "at 25 °C" .
}
```

And the provenance graph of the unsupported A06 (no snippet invented):

```trig
<https://example.org/nanopub/EXAMPLE-sample-paragraph-B/A06#provenance> {
  <https://example.org/nanopub/EXAMPLE-sample-paragraph-B/A06#assertion> prov:wasDerivedFrom <https://example.org/nanopub/EXAMPLE-sample-paragraph-B/source> ;
    prov:wasGeneratedBy "nanopublication-builder skill" .
  <https://example.org/nanopub/EXAMPLE-sample-paragraph-B/A06#assertion> ex:evidenceStatus "unsupported" ;
    ex:unsupportedReason "no_supporting_snippet" .
  <https://example.org/nanopub/EXAMPLE-sample-paragraph-B/A06#assertion> rdfs:comment "Sample paragraph B states no swelling data were reported for cycles beyond 500; absence of swelling cannot be asserted." .
}
```

---

# Appendix C — End-to-end worked example (third sample paragraph)

A complete run of the whole pipeline on a third sample paragraph, in a
third domain (catalysis), to show table evidence (evidence-rules E6),
a comparison derived by arithmetic (split-rules S11), a causal chain
kept whole with its method split off (S3/S7), and a `contradicted`
unsupported case. Same warning as above: the Skill author's own
writing, NOT an official case. All nine assertions below were validated
with `scripts/validate.py` (0 errors, 0 warnings, including the new Q6
coverage check with `--target` and the Q7 numbers check) and serialized
with `scripts/nanopub.py` (9 nanopublications, 178 triples, 17,270
bytes, sha256
`607663702025c7934ba994d8ee52b628593cf2cad1193346008041af530d9afe`) —
the TriG block quoted here is copied from that real output.

> SAMPLE PARAGRAPH C (own writing, labelled sample): "At 350 °C,
> catalyst Pt/Al2O3 converted 94% of the inlet NO, compared with 61%
> for the Cu-ZSM-5 catalyst (Table 2). The higher conversion was caused
> by the larger number of accessible Pt sites, measured by CO
> chemisorption. No N2O was detected above the 5 ppm detection limit.
> The authors conclude that Pt/Al2O3 is the better catalyst for
> lean-burn exhaust, but note that sulfur in the feed may deactivate it
> over time."
>
> Table 2 (sample table, values as printed): "Table 2. NO conversion at
> 350 °C. Pt/Al2O3: 94%. Cu-ZSM-5: 61%."

- A01 — assertion: "At 350 °C, catalyst Pt/Al2O3 converted 94% of the inlet NO." subject: catalyst Pt/Al2O3; relation: other (relation_note: "converted"); object: "94% of the inlet NO"; conditions: ["at 350 °C"]; snippet: "At 350 °C, catalyst Pt/Al2O3 converted 94% of the inlet NO" (the temperature qualifier is part of the assertion, so the snippet keeps it — quality-check Q7 caught the shorter snippet that dropped it); support: direct; confidence: high.
- A02 — assertion: "At 350 °C, the Cu-ZSM-5 catalyst converted 61% of the inlet NO." subject: Cu-ZSM-5 catalyst; relation: other (relation_note: "converted"); object: "61% of the inlet NO"; conditions: ["at 350 °C"]; snippet: "NO conversion at 350 °C. Pt/Al2O3: 94%. Cu-ZSM-5: 61%" (evidence_type: table, figure_or_table: "Table 2" — caption + printed values, evidence-rules E6); support: direct; confidence: medium (table evidence is capped at medium).
- A03 — assertion: "At 350 °C, catalyst Pt/Al2O3 converted more NO than the Cu-ZSM-5 catalyst (94% versus 61%)." subject: catalyst Pt/Al2O3; relation: differs_from; object: "NO conversion at 350 °C (94% versus 61%)"; conditions: ["at 350 °C"]; snippet: "At 350 °C, catalyst Pt/Al2O3 converted 94% of the inlet NO, compared with 61% for the Cu-ZSM-5 catalyst"; support: indirect (the comparison follows from the two stated values by arithmetic only — evidence_note names this, split-rules S11); confidence: medium.
- A04 — assertion: "The higher conversion was caused by the larger number of accessible Pt sites." subject: higher conversion; relation: causes; object: "the larger number of accessible Pt sites"; conditions: []; snippet: "The higher conversion was caused by the larger number of accessible Pt sites"; support: direct; confidence: medium. (Causal claim as stated by the authors — split-rules S3.)
- A05 — assertion: "The number of accessible Pt sites was measured by CO chemisorption." subject: number of accessible Pt sites; relation: measures; object: "CO chemisorption"; conditions: []; snippet: "the larger number of accessible Pt sites, measured by CO chemisorption"; support: direct; confidence: high. (Method separated from finding — split-rules S7; the snippet keeps the subject definition so the subject is evidenced.)
- A06 — assertion: "No N2O was detected above the 5 ppm detection limit." subject: N2O; relation: other (relation_note: "was not detected above"); object: "the 5 ppm detection limit"; conditions: []; snippet: "No N2O was detected above the 5 ppm detection limit."; support: direct; confidence: high. (Negation kept — split-rules S8.)
- A07 — assertion: "The authors conclude that Pt/Al2O3 is the better catalyst for lean-burn exhaust." subject: authors; relation: reports; object: "Pt/Al2O3 is the better catalyst for lean-burn exhaust"; conditions: []; snippet: "The authors conclude that Pt/Al2O3 is the better catalyst for lean-burn exhaust"; support: direct; confidence: medium. (Interpretation, not observation — split-rules S6.)
- A08 — assertion: "Sulfur in the feed may deactivate Pt/Al2O3 over time." subject: sulfur in the feed; relation: other (relation_note: "may deactivate"); object: "Pt/Al2O3 over time"; conditions: []; snippet: "sulfur in the feed may deactivate it over time"; support: direct; confidence: medium. (Hedge kept, "it" resolved to Pt/Al2O3 — split-rules S8/S9.)
- A09 — UNSUPPORTED EXAMPLE (`contradicted`): "Pt/Al2O3 is unaffected by sulfur in the feed." — the paragraph states sulfur "may deactivate it over time". Output form: evidence: null, confidence: low, unresolvable reason: `contradicted`, detail quotes the contradicting sentence.

Coverage audit (Q6): 4/4 target sentences covered by ≥1 assertion; 0
non-assertoric. The validator's Q7 numbers check also caught, during
construction, two snippets that had dropped the "350 °C" qualifier —
they were extended, not explained away.

TriG serialization of A01 (real output of `scripts/nanopub.py`,
`--created 2026-11-28T00:00:00Z`):

```trig
<https://example.org/nanopub/EXAMPLE-sample-paragraph-C/A01> {
  <https://example.org/nanopub/EXAMPLE-sample-paragraph-C/A01> a np:Nanopublication ;
    np:hasAssertion <https://example.org/nanopub/EXAMPLE-sample-paragraph-C/A01#assertion> ;
    np:hasProvenance <https://example.org/nanopub/EXAMPLE-sample-paragraph-C/A01#provenance> ;
    np:hasPublicationInfo <https://example.org/nanopub/EXAMPLE-sample-paragraph-C/A01#pubinfo> .
}

<https://example.org/nanopub/EXAMPLE-sample-paragraph-C/A01#assertion> {
  <https://example.org/nanopub/entity/catalyst-pt-al2o3> rdfs:label "catalyst Pt/Al2O3" ;
    rdfs:comment "relation: converted" ;
    npv:other "94% of the inlet NO" .
  <https://example.org/nanopub/EXAMPLE-sample-paragraph-C/A01#assertion> rdf:value "At 350 °C, catalyst Pt/Al2O3 converted 94% of the inlet NO." ;
    ex:confidence "high" .
  <https://example.org/nanopub/EXAMPLE-sample-paragraph-C/A01#assertion> npv:hasCondition "at 350 °C" .
}

<https://example.org/nanopub/EXAMPLE-sample-paragraph-C/A01#provenance> {
  <https://example.org/nanopub/EXAMPLE-sample-paragraph-C/A01#assertion> prov:wasDerivedFrom <https://example.org/nanopub/EXAMPLE-sample-paragraph-C/source> ;
    prov:wasGeneratedBy "nanopublication-builder skill" .
  <https://example.org/nanopub/EXAMPLE-sample-paragraph-C/A01#assertion> ex:evidenceSnippet "At 350 °C, catalyst Pt/Al2O3 converted 94% of the inlet NO" ;
    ex:evidencePage 2 ;
    ex:evidenceSection "Results" ;
    ex:evidenceParagraph 1 ;
    ex:evidenceType "text" ;
    ex:evidenceSupport "direct" .
}

<https://example.org/nanopub/EXAMPLE-sample-paragraph-C/A01#pubinfo> {
  <https://example.org/nanopub/EXAMPLE-sample-paragraph-C/A01> dcterms:created "2026-11-28T00:00:00Z"^^xsd:dateTime ;
    dcterms:creator "nanopublication-builder skill (Bohrium product-arena-09-0e8befd4)" ;
    ex:sourceFile "sample-paragraph-C.txt" .
}
```
