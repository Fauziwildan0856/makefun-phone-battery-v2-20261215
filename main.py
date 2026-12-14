#!/usr/bin/env python3
"""Entry generator for the make.fun bounty
'What Your Phone Battery Really Thinks of You Wins'.

The entry is one sentence in the voice of a phone battery at 3%,
judging its owner's life choices through a Screen Time artifact:
54 minutes on the ex's new fiancé, four on the dentist, and a
commitment verdict landing in the final clause.

Writes the entry plus a trailing newline to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output), then reads it back
and verifies it against the gate before exiting 0.
"""

import os
import sys

ENTRY = (
    "3% left: Screen Time logged 54 minutes on your ex's new fiancé "
    "and four on your dentist — I've seen less commitment in "
    "relationships that lasted."
)

# Key artifacts that must appear, in beat order: the Screen Time
# tally first, the dentist contrast second, the verdict last.
ARTIFACTS = (
    "Screen Time logged 54 minutes",
    "four on your dentist",
    "less commitment in relationships that lasted",
)

VERDICT_ENDING = "less commitment in relationships that lasted."

MIN_CHARS = 1
MAX_CHARS = 200
MAX_WORDS = 25


def fail(message):
    print(f"FAIL: {message}", file=sys.stderr)
    return 1


def main():
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")

    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(ENTRY + "\n")

    with open(path, "rb") as fh:
        raw = fh.read()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return fail(f"entry.txt is not valid UTF-8: {exc}")

    if not text.endswith("\n") or text.count("\n") != 1:
        return fail("entry.txt must be exactly one line plus a trailing newline")
    entry = text[:-1]

    if entry != ENTRY:
        return fail("read-back entry does not match the intended entry")

    if not MIN_CHARS <= len(entry) <= MAX_CHARS:
        return fail(f"entry is {len(entry)} characters, outside {MIN_CHARS}-{MAX_CHARS}")

    # Count lexical words only: punctuation-only tokens (the em dash
    # beat separator) are not words under the 25-word brief.
    words = [tok for tok in entry.split() if any(ch.isalnum() for ch in tok)]
    if len(words) > MAX_WORDS:
        return fail(f"entry has {len(words)} words, over the {MAX_WORDS}-word brief")

    positions = []
    for artifact in ARTIFACTS:
        idx = entry.find(artifact)
        if idx < 0:
            return fail(f"missing key artifact: {artifact!r}")
        positions.append(idx)
    if positions != sorted(positions):
        return fail("key artifacts are out of beat order")

    if not entry.endswith(VERDICT_ENDING):
        return fail("entry must end on the commitment verdict")

    # Judge criterion 1: stay in the 3%-battery voice, one sentence.
    if not entry.startswith("3% left:"):
        return fail("entry must open in the 3%-battery voice")
    if entry.count(".") != 1:
        return fail("entry must be exactly one sentence")

    print(f"entry: {entry}")
    print(f"characters: {len(entry)} (gate {MIN_CHARS}-{MAX_CHARS})")
    print(f"words: {len(words)} (brief max {MAX_WORDS})")
    print(f"wrote: {path}")
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
