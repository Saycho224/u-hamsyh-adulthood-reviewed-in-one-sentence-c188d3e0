#!/usr/bin/env python3
"""Adulthood, Reviewed in One Sentence — make.fun entry.

Writes one single-sentence product review of being an adult to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output/entry.txt), validates it
against the competition gate (UTF-8, 1-160 characters, not only
whitespace, exactly one sentence, at most 25 words, single line, no
control characters), then verifies the written file byte-for-byte.
Python 3 standard library only, no network.
"""

import hashlib
import os
import re
import sys

ENTRY = "Adulthood promised freedom and delivered a subscription to bills, back pain, and meetings about meetings."

MAX_CHARS = 160
MAX_WORDS = 25


def fail(message):
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def main():
    text = ENTRY

    # Gate validation, before writing anything.
    try:
        encoded = text.encode("utf-8")
    except UnicodeEncodeError as exc:
        fail(f"entry is not valid UTF-8: {exc}")

    if not (1 <= len(text) <= MAX_CHARS):
        fail(f"entry is {len(text)} characters, gate requires 1-{MAX_CHARS}")

    if not text.strip():
        fail("entry is only whitespace")

    if "\n" in text or "\r" in text:
        fail("entry must be a single line")

    if any(ord(ch) < 32 or ord(ch) == 127 for ch in text):
        fail("entry contains control characters")

    # The task allows plain text only: no links and no doubled spaces.
    if re.search(r"https?://|www\.", text):
        fail("entry must contain no links")
    if "  " in text:
        fail("entry contains doubled spaces")

    words = text.split()
    if len(words) > MAX_WORDS:
        fail(f"entry is {len(words)} words, gate allows at most {MAX_WORDS}")

    # Exactly one sentence: a single terminal period, no other
    # sentence-ending punctuation inside the text.
    sentence_enders = re.findall(r"[.!?]", text)
    if len(sentence_enders) != 1 or not text.endswith("."):
        fail(f"entry must be exactly one sentence, found enders: {sentence_enders}")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output/entry.txt")
    out_path = out_dir if out_dir.endswith("entry.txt") else os.path.join(out_dir, "entry.txt")
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)

    with open(out_path, "wb") as fh:
        fh.write(encoded)

    # Byte-for-byte verification of what was written.
    with open(out_path, "rb") as fh:
        written = fh.read()

    if written != encoded:
        fail("written file does not match entry bytes")

    digest = hashlib.sha256(written).hexdigest()
    print(f"wrote {out_path} ({len(written)} bytes, sha256 {digest})")
    print(f"entry: {text}")


if __name__ == "__main__":
    main()
