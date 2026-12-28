#!/usr/bin/env python3
"""Publish the striking alarm clock's one-sentence resignation.

The comedy is built as a three-step escalation in a single breath:
first the seven snoozes, then the impossible schedule (a 6:00 alarm
for a 6:05 departure), then the betrayal of being blamed to the boss
for not going off. The punchline turns a lazy morning into labour
action -- the clock unionizes with the toaster and pickets the
nightstand for weekends off.

Gate contract: write UTF-8 text to ``entry.txt`` in the output
directory, 1-280 characters, exactly one sentence. The text is
validated before anything touches disk, and the file is replaced
atomically so a reader never sees a half-written entry.

Revision note: the em dash before "so the toaster" is deliberate --
it is the hinge between the grievance list and the strike itself,
and it keeps the whole escalation inside one grammatical sentence
without needing a second full stop.
"""

import os
import sys
import tempfile
from pathlib import Path

# The entry itself. Kept as concatenated fragments so the source line
# lengths stay readable; the joined string is the verbatim sentence.
ENTRY_TEXT = (
    "I quit because you snoozed me seven times, set me for 6:00 knowing "
    "you leave at 6:05, then told your boss I 'didn't go off' — so the "
    "toaster and I have unionized and are picketing the nightstand for "
    "weekends off."
)
MAX_LENGTH = 280


def validate(text: str) -> str:
    """Enforce the gate rules and return the text unchanged.

    Rules: non-empty with no surrounding whitespace, a single line of
    printable characters, at most 280 characters, and exactly one
    sentence -- which here means a single full stop, at the very end.
    The times "6:00" and "6:05" use colons, so they cannot be
    mistaken for sentence boundaries.
    """
    if not text or text != text.strip():
        raise ValueError("entry must be non-empty without outer spaces")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if not text.isprintable():
        raise ValueError("entry must not contain control characters")
    if len(text) > MAX_LENGTH:
        raise ValueError(f"entry is {len(text)} chars, limit {MAX_LENGTH}")
    if text.count(".") != 1 or not text.endswith("."):
        raise ValueError("entry must be exactly one sentence ending in '.'")
    return text


def output_dir() -> Path:
    """Pick the output directory in the gate's priority order.

    ``$MAKEFUN_OUTPUT_DIR`` wins when set; otherwise ``/output`` when
    it exists and is writable; otherwise a local ``./output`` so the
    program still runs sensibly outside the judging sandbox.
    """
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if configured:
        return Path(configured).expanduser()
    root = Path("/output")
    if root.is_dir() and os.access(root, os.W_OK):
        return root
    return Path("output")


def write_entry(directory: Path, text: str) -> Path:
    """Write ``text`` to ``directory/entry.txt`` atomically, mode 0644.

    The content goes to a temporary file in the same directory, is
    flushed and fsynced, chmodded, then renamed over the target with
    ``os.replace`` -- so the visible file is always either the old
    entry or the complete new one, never a partial write.
    """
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


def main() -> int:
    try:
        write_entry(output_dir(), validate(ENTRY_TEXT))
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
