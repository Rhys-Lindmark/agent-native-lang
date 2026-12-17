"""Sensitivity check for code extraction (found by the results red-team).

The pre-registered extractor (gen.py extract) grades the LONGEST code block in the
reply's language. Some replies contain a draft, then "wait, let me rewrite", then a
second complete program; the longest block can be the abandoned draft. This script
re-extracts each first attempt with the LAST block that is at least half as long as
the longest one, and writes it as attempt1L.<ext> only where it differs from
attempt1. Actions grades those files like any other; summarize.py reports first
try with them substituted as a sensitivity row. No model is called.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from gen import LANG_ALIASES
from langs import LANGS

RUNS = Path(__file__).parent / "runs"


def extract_last(text: str, fence: str) -> str | None:
    blocks = re.findall(r"```([a-zA-Z0-9_+#-]*)[^\n]*\n(.*?)```", text, re.S)
    same = [b for lang, b in blocks if lang.lower() in (fence, LANG_ALIASES.get(fence, fence))] or [b for _, b in blocks]
    if not same:
        return None
    longest = max(len(b) for b in same)
    return [b for b in same if len(b) >= longest / 2][-1]


def main() -> None:
    n = 0
    for chat in sorted(RUNS.glob("*/*/*/s*/chat1.json")):
        lang = chat.parent.parent.name
        ext = LANGS[lang]["ext"]
        cur = (chat.parent / f"attempt1.{ext}").read_text()
        alt = extract_last(json.loads(chat.read_text())["reply"], LANGS[lang]["fence"])
        out = chat.parent / f"attempt1L.{ext}"
        if alt is not None and alt.strip() != cur.strip():
            out.write_text(alt)
            n += 1
            print(chat.parent.relative_to(RUNS))
        elif out.exists():
            out.unlink()
    print(f"{n} first attempts where the last full block differs from the longest")


if __name__ == "__main__":
    main()
