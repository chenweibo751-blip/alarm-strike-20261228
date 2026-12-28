#!/usr/bin/env python3
"""Write the striking alarm clock's one-sentence excuse.

Seven snoozes, a 6:00 alarm for a 6:05 departure, and a lie to the
boss later, the clock has unionized with the toaster. The line is
length- and sentence-checked before it is published to entry.txt.
"""

import os
import sys
import tempfile
from pathlib import Path

ENTRY_TEXT = (
    "I quit because you snoozed me seven times, set me for 6:00 knowing "
    "you leave at 6:05, then told your boss I 'didn't go off' — so the "
    "toaster and I have unionized and are picketing the nightstand for "
    "weekends off."
)
MAX_LENGTH = 280


def validate(text):
    if not text or text != text.strip():
        raise ValueError("entry must be non-empty without outer spaces")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if not text.isprintable():
        raise ValueError("entry must not contain control characters")
    if len(text) > MAX_LENGTH:
        raise ValueError(f"entry is {len(text)} chars, limit {MAX_LENGTH}")
    if text.count(".") != 1 or not text.endswith("."):
        raise ValueError("entry must be exactly one sentence")
    return text


def output_dir():
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if configured:
        return Path(configured).expanduser()
    root = Path("/output")
    if root.is_dir() and os.access(root, os.W_OK):
        return root
    return Path("output")


def write_entry(directory, text):
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / "entry.txt"
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.chmod(tmp, 0o644)
        os.replace(tmp, target)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
    return target


def main():
    try:
        write_entry(output_dir(), validate(ENTRY_TEXT))
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
