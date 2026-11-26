#!/usr/bin/env python3
"""Validate a nanopublication result.json (Python 3 stdlib only).

Checks: JSON parses; required top-level fields; assertion ids unique and
in order; relations in the controlled vocabulary (resources/relations.yaml
is read when present, otherwise a built-in copy); per-assertion checks
fields; evidence snippets are verbatim substrings of the paper text
(--paper); no assertion equals a whole paragraph; no duplicate assertions
after normalisation; confidence rules (unsupported => low).

Usage:
  python3 scripts/validate.py /app/output/result.json --paper /app/work/paper.txt
  python3 scripts/validate.py result.json            # without paper text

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
          "subject_correct", "source_present"]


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
