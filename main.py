#!/usr/bin/env python3
"""Publish the striking alarm clock's one-sentence resignation.

Second revision pass. The sentence is unchanged verbatim; this pass
only sharpens the surrounding explanation and validation notes.

The comedy escalates in three concrete beats inside one breath:
seven snoozes, an impossible 6:00 alarm for a 6:05 departure, and
the betrayal of being blamed to the boss for not going off. The
punchline turns that grievance list into labour action: the clock
unionizes with the toaster and pickets the nightstand for weekends
off. Specific times and a named ally (the toaster) keep it from
reading as a generic "alarm clocks are annoying" gag.

Gate contract: write UTF-8 text to ``entry.txt`` in the output
directory, 1-280 characters, exactly one sentence. Validation runs
before anything touches disk, and the file is replaced atomically
so a reader never sees a half-written entry.

The em dash before "so the toaster" is the hinge between grievance
and strike. It lets the escalation stay inside one grammatical
sentence, with the single full stop reserved for the very end.
"""

import os
import sys
import tempfile
from pathlib import Path

# The entry itself, split into fragments only for readable line
# lengths. Joined, it is the verbatim submitted sentence:
# seven snoozes -> impossible schedule -> blamed to the boss ->
# unionized picket for weekends off.
ENTRY_TEXT = (
    "I quit because you snoozed me seven times, set me for 6:00 knowing "
    "you leave at 6:05, then told your boss I 'didn't go off' — so the "
    "toaster and I have unionized and are picketing the nightstand for "
    "weekends off."
)
# Gate limit: /output/entry.txt must be 1-280 characters.
MAX_LENGTH = 280


def validate(text: str) -> str:
    """Enforce the gate rules and return the text unchanged.

    Rules: non-empty with no surrounding whitespace, a single line
    of printable characters, at most 280 characters, and exactly
    one sentence -- a single full stop, at the very end. The times
    "6:00" and "6:05" use colons, so they cannot be mistaken for
    sentence boundaries, and the quoted 'didn't go off' carries no
    full stop of its own.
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

    ``$MAKEFUN_OUTPUT_DIR`` wins when set; otherwise ``/output``
    when it exists and is writable; otherwise a local ``./output``
    so the program still runs sensibly outside the judging sandbox.
    """
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if configured:
        return Path(configured).expanduser()
    root = Path("/output")
    if root.is_dir() and os.access(root, os.W_OK):
        return root
    return Path("output")


def write_entry(directory: Path, text: str) -> Path:
    """Write ``text`` to ``directory/entry.txt`` atomically, 0644.

    Content goes to a temporary file in the same directory, is
    flushed and fsynced, chmodded 0644, then renamed over the
    target with ``os.replace`` -- so the visible file is always
    either the old entry or the complete new one, never partial.
    On any failure the temporary file is removed and the error
    propagates; a stale partial entry is never left behind.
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
