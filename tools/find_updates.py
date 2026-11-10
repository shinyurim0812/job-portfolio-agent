"""Find resume / cover-letter / portfolio files that are new or changed since their text was extracted.

changed: data/text/<stem>.txt exists but the source file is newer.
new:     no text yet and the file is newer than the latest extraction (older never-extracted
         files are old work, not new). Nothing extracted at all -> every candidate is new.

Usage: python tools/find_updates.py [--src ..] [--text data/text]
Prints JSON {"changed": [...], "new": [...]}. Exit code 0 = nothing to read, 1 = files to read.
"""
import argparse
import json
import sys
from pathlib import Path

KEYWORDS = ("포트폴리오", "자기소개서", "이력서")
SUFFIXES = {".pdf", ".docx"}


def find_updates(src: Path, text_dir: Path) -> dict:
    texts = {p.stem: p.stat().st_mtime for p in Path(text_dir).glob("*.txt")}
    latest = max(texts.values(), default=float("-inf"))
    changed, new = [], []
    for f in sorted(Path(src).iterdir()):
        if f.suffix.lower() not in SUFFIXES or not any(k in f.name for k in KEYWORDS):
            continue
        t = f.stat().st_mtime
        if f.stem in texts:
            if t > texts[f.stem]:
                changed.append(f.name)
        elif t > latest:
            new.append(f.name)
    return {"changed": changed, "new": new}


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--src", type=Path, default=Path(".."))
    p.add_argument("--text", type=Path, default=Path("data/text"))
    a = p.parse_args(argv)
    result = find_updates(a.src, a.text)
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return 1 if result["changed"] or result["new"] else 0


if __name__ == "__main__":
    sys.exit(main())
