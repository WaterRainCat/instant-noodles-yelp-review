#!/usr/bin/env python3
"""Write one instant-noodle Yelp review to entry.txt.

Pure standard library, deterministic: the same line every run.
Output directory comes from MAKEFUN_OUTPUT_DIR (default /output).
"""

import os
import tempfile
from pathlib import Path

LINE = (
    "2 stars: Third packet this week and he's eating me at 2:14am with a "
    "coffee stirrer \u2014 every fork is in the sink, the 9am deadline is "
    "'basically done,' and somehow I'm the one who expired in March."
)
# Competition cap is under 200 characters; keep one char of headroom
# so an off-by-one in a grader's counting cannot fail the entry.
MAX_CHARS = 199


def validate(line: str) -> None:
    """Reject blank, multi-line, over-length, or control-char entries.

    Leading/trailing whitespace is also rejected so the character
    count checked here matches exactly what the grader reads back.
    """
    if not line.strip():
        raise ValueError("entry must not be blank")
    if line != line.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in line):
        raise ValueError("entry must not contain control characters")
    if len(line) > MAX_CHARS:
        raise ValueError(f"entry is {len(line)} chars, limit is {MAX_CHARS}")


def main() -> None:
    validate(LINE)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"

    # Write to a temp file in the same directory, then rename over the
    # target so a reader never sees a half-written entry.
    fd, tmp_name = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(LINE + "\n")
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    # The grader may read as a different user; mkstemp creates 0600,
    # so make the finished entry world-readable.
    os.chmod(target, 0o644)


if __name__ == "__main__":
    main()
