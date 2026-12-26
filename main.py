#!/usr/bin/env python3
"""Write the late-to-work excuse to /output/entry.txt.

The joke is a scheduling mix-up taken literally: the speaker was
punctual where modern offices actually notice people first, in the
group chat at 8:59, but the calendar invite never included the one
attendee who had to travel, their body, so that attendee turned up
at 9:20 like anyone who was only forwarded the meeting late.

The competition gate accepts UTF-8 text of 1 to 140 characters on a
single line, so this program validates the line against that gate
before writing it, and writes atomically so a partial file can never
be graded.
"""

import os
import sys
import tempfile

LINE = (
    "Sorry I'm late: I checked in on the group chat at 8:59, "
    "but my body wasn't on the invite, so it arrived at 9:20."
)
MAX_CHARS = 140  # the gate's ceiling; the line itself is 112


def validate(line: str) -> str:
    """Return the cleaned line, or raise ValueError if it breaks the gate."""
    if "\n" in line.strip() or "\r" in line.strip():
        raise ValueError("the excuse must be a single line")
    cleaned = " ".join(line.split())
    if not cleaned:
        raise ValueError("the excuse must not be empty")
    if len(cleaned) > MAX_CHARS:
        raise ValueError(
            f"the excuse has {len(cleaned)} characters; at most {MAX_CHARS} allowed"
        )
    cleaned.encode("utf-8")  # must be writable as UTF-8
    return cleaned


def output_path() -> str:
    """Prefer /output/entry.txt; fall back to ./entry.txt for local runs."""
    if os.path.isdir("/output"):
        return "/output/entry.txt"
    return os.path.join(os.getcwd(), "entry.txt")


def write_entry(line: str, path: str) -> None:
    """Write the line plus a trailing newline, replacing any old entry."""
    directory = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(line + "\n")
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def main() -> int:
    try:
        line = validate(LINE)
    except ValueError as exc:
        print(f"invalid entry: {exc}", file=sys.stderr)
        return 1
    path = output_path()
    write_entry(line, path)
    print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
