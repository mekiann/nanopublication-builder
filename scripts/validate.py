#!/usr/bin/env python3
"""Validate a nanopublication result.json (Python 3 stdlib only).

Checks: JSON parses; required top-level fields; every field the case's
output_contract requires (--contract, v1.3); assertion ids unique and
in order; relations in the controlled vocabulary (resources/relations.yaml
is read when present, otherwise a built-in copy); per-assertion checks
fields (Q1-Q5 plus Q7 numbers_evidenced); evidence snippets are verbatim
substrings of the paper text (--paper); no assertion equals a whole
paragraph; no duplicate assertions after normalisation; confidence rules
(unsupported => low). Warnings (do not fail the run, must be explained in
uncertainty): Q6 coverage (--target: target-paragraph sentences with no
assertion), numbers in an assertion missing from its snippet (Q7, unless
evidence_note names an arithmetic derivation), subject words absent from
the snippet (Q4 risk).

Usage:
  python3 scripts/validate.py /app/output/result.json --paper /app/work/paper.txt
  python3 scripts/validate.py result.json            # without paper text
  python3 scripts/validate.py result.json --paper paper.txt --target target-paragraph.txt
  python3 scripts/validate.py result.json --contract /input/case.json
      # also checks every output_contract field is present (v1.3)

Exit 0 = pass (warnings allowed, printed). Exit 1 = errors found.
"""
import json
import re
import sys
from pathlib import Path

BUILTIN_RELATIONS = {
    "increases", "decreases", "causes", "associated_with", "improves",
    "worsens", "inhibits", "promotes", "requires", "enables", "measures",
    "reports", "compares", "differs_from", "equals", "contains", "is_a",
    "occurs_in", "other",
}
CHECKS = ["over_broad", "evidence_sufficient", "relation_correct",
          "subject_correct", "source_present", "numbers_evidenced"]
# Words ignored when checking whether the subject appears in the snippet.
STOPWORDS = {"with", "from", "that", "this", "these", "those", "were",
             "been", "being", "into", "over", "under", "between", "their",
             "they", "them", "such", "than", "then", "also", "only"}


def split_sentences(text):
    """Naive sentence split for the Q6 coverage check (period / ! / ?).

    Abbreviations that end in a period (e.g. "e.g.", "et al.", "Fig.")
    must not split a sentence: their periods are masked before splitting
    and restored afterwards (v1.3 fix — the unguarded split produced
    false coverage warnings that pushed the agent to invent assertions
    for sentence fragments).
    """
    flat = re.sub(r"\s+", " ", text).strip()
    masked = flat
    for abbr in ("e.g.", "i.e.", "et al.", "Fig.", "Figs.", "Eq.",
                 "Eqs.", "Sec.", "Secs.", "pp.", "Vol.", "No.", "vs.",
                 "Dr.", "Prof.", "Mr.", "Mrs.", "Ms.", "St.", "U.S.",
                 "U.K.", "approx.", "cf."):
        masked = re.sub(re.escape(abbr), abbr.replace(".", "\x00"),
                        masked, flags=re.IGNORECASE)
    parts = re.split(r"(?<=[.!?])\s+", masked)
    return [p.replace("\x00", ".").strip() for p in parts
            if len(p.strip()) > 3]


def contract_fields(contract_path):
    """Field names a case's output_contract requires in result.json.

    Accepts the shapes a case file may use: a dict of field -> description
    (with an optional nested "fields"/"required" list or dict), or a list
    of names (strings, or dicts with a "name"/"field" key). A field spec
    that is a dict with "required": false is optional and skipped.
    Returns (fields, error) — error is a message string when the contract
    cannot be read, else None.
    """
    try:
        raw = json.loads(Path(contract_path).read_text(encoding="utf-8"))
    except Exception as e:
        return [], f"contract file does not parse as JSON: {e}"
    contract = raw.get("output_contract", raw) \
        if isinstance(raw, dict) else raw
    if isinstance(contract, dict) and ("fields" in contract
                                      or "required" in contract):
        contract = contract.get("fields", contract.get("required"))
    fields = []
    if isinstance(contract, dict):
        for name, spec in contract.items():
            if isinstance(spec, dict) and spec.get("required") is False:
                continue
            fields.append(str(name))
    elif isinstance(contract, list):
        for item in contract:
            if isinstance(item, str):
                fields.append(item)
            elif isinstance(item, dict):
                name = item.get("name") or item.get("field")
                if name and item.get("required") is not False:
                    fields.append(str(name))
    else:
        return [], "output_contract has an unrecognised shape " \
                   f"(expected dict or list, got {type(contract).__name__})"
    return fields, None


def numbers_in(text):
    """Number tokens in an assertion: standalone integers/decimals.

    Word-boundary aware, so subscripts inside chemical formulae (the 2
    and 3 in Al2O3) are not treated as quantities. A number followed by
    % or a unit still counts (94 in "94%").
    """
    return re.findall(r"(?<![A-Za-z0-9])\d+(?:\.\d+)?(?![A-Za-z0-9])", text)


def load_relations(script_dir):
    yaml_path = script_dir.parent / "resources" / "relations.yaml"
    if not yaml_path.exists():
        return BUILTIN_RELATIONS
    rels = set()
    in_list = False
    for line in yaml_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## Relations"):
            in_list = True
            continue
        if in_list:
            if line.startswith("## "):
                break
            m = re.match(r"^- ([a-z_]+):", line)
            if m:
                rels.add(m.group(1))
    return rels or BUILTIN_RELATIONS


def normalise(text):
    return re.sub(r"\s+", " ", text.lower().strip().rstrip(". "))


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    result_path = Path(argv[0])
    paper_text = None
    if "--paper" in argv:
        paper_path = Path(argv[argv.index("--paper") + 1])
        if paper_path.exists():
            paper_text = paper_path.read_text(encoding="utf-8", errors="replace")
        else:
            print(f"warning: paper file not found: {paper_path} "
                  f"(verbatim-snippet check skipped)")
    target_text = None
    if "--target" in argv:
        target_path = Path(argv[argv.index("--target") + 1])
        if target_path.exists():
            target_text = target_path.read_text(encoding="utf-8", errors="replace")
        else:
            print(f"warning: target file not found: {target_path} "
                  f"(coverage check skipped)")
    contract_file = None
    if "--contract" in argv:
        contract_file = Path(argv[argv.index("--contract") + 1])
        if not contract_file.exists():
            print(f"warning: contract file not found: {contract_file} "
                  f"(output_contract check skipped)")
            contract_file = None
    errors, warnings = [], []

    try:
        data = json.loads(result_path.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"error: result.json does not parse as JSON: {e}")
        return 1
    if not isinstance(data, dict):
        print("error: top level must be a JSON object")
        return 1

    for field in ("case_id", "status", "nanopublications", "source",
                  "unresolvable", "uncertainty"):
        if field not in data:
            errors.append(f"missing top-level field: {field}")
    # v1.3: every field the case's output_contract requires must be
    # present, with the same name. A missing contract field is an error,
    # not a warning — the platform contract demands all of them.
    if contract_file is not None:
        required, cerr = contract_fields(contract_file)
        if cerr:
            errors.append(f"contract check failed: {cerr}")
        for field in required:
            if field not in data:
                errors.append(f"missing output_contract field: {field} "
                              f"(required by {contract_file})")
    if data.get("status") not in ("complete", "partial", "unjudgeable"):
        errors.append(f"bad status: {data.get('status')!r}")
    nps = data.get("nanopublications") or []
    if not isinstance(nps, list):
        errors.append("nanopublications must be an array")
        nps = []
    src = data.get("source") or {}
    for field in ("title", "authors", "year", "version", "source_file"):
        if field not in src:
            errors.append(f"source missing field: {field}")
    if src.get("version") in (None, ""):
        errors.append("source.version must be present (use 'unknown' if not known)")

    relations = load_relations(Path(__file__).resolve().parent)
    seen_ids, seen_assertions = set(), {}
    unsupported_ids = set()
    for i, npub in enumerate(nps):
        tag = npub.get("id", f"index {i}")
        for field in ("id", "assertion", "subject", "relation", "object",
                      "conditions", "source_sentence", "evidence",
                      "confidence", "checks"):
            if field not in npub:
                errors.append(f"{tag}: missing field {field}")
        if npub.get("id") in seen_ids:
            errors.append(f"{tag}: duplicate id")
        seen_ids.add(npub.get("id"))
        if not re.match(r"^A[0-9]{2,}$", str(npub.get("id", ""))):
            errors.append(f"{tag}: id must match A01, A02, ...")
        rel = npub.get("relation")
        if rel not in relations:
            errors.append(f"{tag}: relation {rel!r} not in controlled vocabulary")
        if rel == "other" and not npub.get("relation_note"):
            errors.append(f"{tag}: relation 'other' requires relation_note")
        if npub.get("confidence") not in ("high", "medium", "low"):
            errors.append(f"{tag}: bad confidence {npub.get('confidence')!r}")
        assertion = str(npub.get("assertion", ""))
        norm = normalise(assertion)
        if norm in seen_assertions:
            errors.append(f"{tag}: duplicate assertion of "
                          f"{seen_assertions[norm]}")
        seen_assertions[norm] = tag
        # Over-broad guard: assertion that is (nearly) a whole paragraph.
        src_sentence = str(npub.get("source_sentence", ""))
        if src_sentence and len(assertion) >= 0.9 * len(src_sentence) \
                and len(assertion) > 200:
            warnings.append(f"{tag}: assertion is >=90% of its source "
                            f"sentence and >200 chars (possible whole-"
                            f"paragraph assertion, Q1)")
        checks = npub.get("checks") or {}
        for c in CHECKS:
            if checks.get(c) not in ("pass", "fail"):
                errors.append(f"{tag}: checks.{c} must be 'pass' or 'fail'")
        ev = npub.get("evidence")
        if ev is None:
            unsupported_ids.add(tag)
            if npub.get("confidence") != "low":
                errors.append(f"{tag}: unsupported assertion must have "
                              f"confidence 'low'")
            continue
        if not isinstance(ev, dict):
            errors.append(f"{tag}: evidence must be an object or null")
            continue
        for field in ("snippet", "page", "section", "paragraph",
                      "evidence_type", "support"):
            if field not in ev:
                errors.append(f"{tag}: evidence missing field {field}")
        snippet = str(ev.get("snippet", ""))
        if len(snippet) > 400 and not ev.get("evidence_note"):
            warnings.append(f"{tag}: snippet >400 chars without justification")
        if ev.get("support") not in ("direct", "indirect"):
            errors.append(f"{tag}: evidence.support must be direct/indirect")
        if ev.get("evidence_type") not in ("text", "figure", "table"):
            errors.append(f"{tag}: bad evidence_type")
        if paper_text is not None and snippet:
            flat_paper = re.sub(r"\s+", " ", paper_text)
            flat_snippet = re.sub(r"\s+", " ", snippet)
            if flat_snippet not in flat_paper:
                errors.append(f"{tag}: evidence snippet is NOT a verbatim "
                              f"substring of the paper text")
        if npub.get("confidence") == "high" and ev.get("support") != "direct":
            errors.append(f"{tag}: confidence 'high' requires direct evidence")
        # Q7: every number in the assertion must be evidenced by the snippet
        # (or arithmetic-derived, named in evidence_note).
        nums = numbers_in(assertion)
        flat_snippet = re.sub(r"\s+", " ", snippet)
        note = str(ev.get("evidence_note", "")).lower()
        missing = [n for n in nums if n not in flat_snippet]
        if missing and "arithmetic" not in note:
            warnings.append(f"{tag}: number(s) {missing} in assertion but "
                            f"not in evidence snippet (Q7; explain an "
                            f"arithmetic derivation in evidence_note or fix)")
        # Q4 risk: no subject word appears in the snippet at all.
        subj_words = [w.strip(".,;:()\"'").lower()
                      for w in str(npub.get("subject", "")).split()]
        subj_words = [w for w in subj_words
                      if len(w) >= 4 and w not in STOPWORDS]
        if subj_words and snippet:
            flat_low = flat_snippet.lower()
            if not any(w in flat_low for w in subj_words):
                warnings.append(f"{tag}: no subject word in evidence snippet "
                                f"(Q4 risk: subject may not match evidence)")

    # Q6 coverage: every target-paragraph sentence must be the
    # source_sentence of >=1 assertion (or noted non-assertoric).
    if target_text is not None:
        covered = {normalise(str(n.get("source_sentence", "")))
                   for n in nps}
        for s in split_sentences(target_text):
            if normalise(s) not in covered:
                warnings.append(f"coverage (Q6): target sentence has no "
                                f"assertion: {s[:100]}")
        for n in nps:
            ss = str(n.get("source_sentence", ""))
            if ss and normalise(ss) not in \
                    {normalise(s) for s in split_sentences(target_text)}:
                warnings.append(f"{n.get('id')}: source_sentence is not a "
                                f"sentence of the target paragraph (Q6)")

    # Unsupported assertions must be explained in unresolvable.
    unresolved = {str(u.get("item")) for u in data.get("unresolvable") or []}
    for tag in unsupported_ids:
        if tag not in unresolved:
            errors.append(f"{tag}: unsupported but not listed in unresolvable")
    if data.get("status") == "complete" and (unsupported_ids or
            any((n.get("checks") or {}).get(c) == "fail"
                for n in nps for c in CHECKS)):
        errors.append("status 'complete' but some assertion is unsupported "
                      "or a check failed")

    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}")
    print(f"{len(errors)} error(s), {len(warnings)} warning(s), "
          f"{len(nps)} nanopublication(s) checked.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
