#!/usr/bin/env python3
"""Extract text from a PDF (or copy a .txt) into /app/work/paper.txt.

Prefers `pdftotext -layout` (poppler) when present; preserves page breaks
as `[p. N]` markers so evidence locations stay findable. If the PDF has no
text layer, pdftotext produces (near-)empty output: this script reports
that honestly (exit code 2, message `no_text_layer`) instead of inventing
text. No OCR is attempted here — OCR needs tesseract, which is absent on
the build machine; see SKILL.md failure modes.

Usage:
  python3 scripts/extract.py paper.pdf --out /app/work/paper.txt
  python3 scripts/extract.py paper.txt --out /app/work/paper.txt
"""
import shutil
import subprocess
import sys
from pathlib import Path


def main(argv):
    if len(argv) < 1 or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    src = Path(argv[0])
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv \
        else Path("/app/work/paper.txt")
    if not src.exists():
        print(f"error: input not found: {src}")
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix.lower() == ".txt":
        out.write_text(src.read_text(encoding="utf-8", errors="replace"),
                       encoding="utf-8")
        print(f"copied text: {src} -> {out}")
        return 0
    pdftotext = shutil.which("pdftotext")
    if pdftotext is None:
        print("error: no PDF text extractor available (pdftotext missing); "
              "status: no_text_layer extractor unavailable")
        return 2
    raw = out.with_suffix(".raw.txt")
    r = subprocess.run([pdftotext, "-layout", str(src), str(raw)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(f"error: pdftotext failed: {r.stderr.strip()}")
        return 1
    # Insert page markers: pdftotext -layout emits form feeds between pages.
    text = raw.read_text(encoding="utf-8", errors="replace")
    pages = text.split("\f")
    parts = []
    for i, page in enumerate(pages, start=1):
        if page.strip():
            parts.append(f"\n[p. {i}]\n" + page.rstrip())
    merged = "\n".join(parts).strip() + "\n"
    out.write_text(merged, encoding="utf-8")
    raw.unlink(missing_ok=True)
    if len(merged.strip()) < 50:
        print(f"warning: extracted text is very short "
              f"({len(merged.strip())} chars) — the PDF may have no text "
              f"layer (scanned). status: no_text_layer suspected.")
        return 2
    print(f"extracted {len(merged)} chars, {len(parts)} page(s): "
          f"{src} -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
