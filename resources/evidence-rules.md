# Evidence-binding rules (对得上)

Goal: every assertion is bound to the smallest verbatim text that actually
supports it, with a location precise enough that a stranger can find it in
under a minute.

## Rule E1 — Minimal sufficiency
The snippet is the shortest text that lets a reader verify the assertion.
Start with the sentence (or clause) that states it; extend only while a
needed number, qualifier, or subject is missing. Stop as soon as the
assertion is fully checkable. Recommended maximum: 400 characters. If the
shortest sufficient snippet exceeds 400 characters, keep it whole and
justify the length in `evidence_note` — never truncate a number or qualifier
to fit the limit.

## Rule E2 — Verbatim, not paraphrase
Copy the snippet character-for-character from the extracted paper text,
including numbers and units. Paraphrase belongs in the `assertion` field,
never in the `snippet`. The validator rejects any snippet that is not a
substring of the extracted text.

## Rule E3 — Exact location, always
Record `page` (1-based, from the PDF), `section` (as printed), and
`paragraph` (1-based within the section). For figures/tables record
`figure_or_table` ("Figure 2", "Table 1"), the caption text in the snippet
(or in `evidence_note` if the caption is long), and the cell/axis values as
printed. A snippet without a location is not evidence — it is a quote
without an address.

## Rule E4 — Direct vs indirect
- `direct`: the snippet states the assertion, or the assertion follows from
  it by arithmetic only (e.g. "32%" from "from 100 to 132").
- `indirect`: the assertion needs the snippet PLUS another premise stated
  elsewhere. Name that premise in `evidence_note`, cite its location, and
  cap `confidence` at `medium`.
- If the snippet merely mentions the same topic without supporting the claim,
  it is NOT evidence. Mark the assertion `unsupported`.

## Rule E5 — One snippet per assertion, one assertion per snippet (usually)
A snippet may support at most the assertions it fully covers. If a long
sentence supports two assertions, each assertion quotes only the clause it
needs — do not paste the whole sentence into both.

## Rule E6 — Figures and tables
Evidence in a figure/table: quote the caption plus the exact printed values
(e.g. "Table 1, row 'Yield': 68% (control 51%)"). Set
`evidence_type: "figure"` or `"table"`. Never describe a trend you remember
from looking at a plot — transcribe the numbers or the caption's own words.
Confidence at most `medium` when the evidence is a visual trend with no
printed numbers.

## Rule E7 — No snippet, no claim
If no snippet supports an assertion: `evidence: null`, `confidence: "low"`,
and an entry in `unresolvable` with `reason` one of:
`no_supporting_snippet`, `evidence_in_figure_only` (figure exists but values
are not legible / not transcribed), `contradicted` (the paper states the
opposite — quote the contradicting snippet in `detail`), `unresolved_subject`.
Never write a snippet from memory, from the abstract of a different paper,
or from general knowledge.

## Rule E8 — Cross-paragraph evidence
When the subject is defined in one paragraph and the result in another, the
snippet is the result paragraph; the definition's location goes in
`evidence_note` ("subject defined p. 2, Methods, para 1"). Do not join
non-contiguous text into one snippet and pretend it is contiguous.

## Rule E9 — Every number in the assertion must be evidenced
A number, percentage, or unit-bearing value in the `assertion` text must
appear in the evidence `snippet`, or follow from it by arithmetic only
(E4) with the derivation named in `evidence_note`. Copy numbers exactly
as printed (split-rules S5): never round, convert units, or drop "~" /
"±" / "approximately". The validator warns on any assertion number
missing from its snippet (quality-check Q7); a warning cleared by an
`evidence_note` is honest, a warning ignored is a failed check.

## Locating paragraphs
Count paragraphs within the printed section, starting at 1 for the first
paragraph after the section heading. Figure/table captions are not
paragraphs. If the extractor's paragraph breaks are uncertain, say so in
`uncertainty` and give page + section + a distinctive quoted phrase instead.
