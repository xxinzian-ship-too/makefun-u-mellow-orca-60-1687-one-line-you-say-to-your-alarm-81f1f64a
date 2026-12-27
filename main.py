#!/usr/bin/env python3
"""One line said to an alarm, written out as entry.txt."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

TEXT = 'Five more minutes and I swear I will become the kind of person who makes the bed, drinks water, and does not lie to appliances.'
MAX_CHARS = 160


def gate(line: str) -> None:
    """Reject anything that is not exactly one clean, in-limit line."""
    problems = []
    if not line:
        problems.append("blank")
    if line.strip() != line:
        problems.append("padded")
    if len(line.splitlines()) != 1:
        problems.append("multi-line")
    if len(line) > MAX_CHARS:
        problems.append(f"too long: {len(line)} > {MAX_CHARS}")
    if problems:
        raise ValueError("entry rejected (" + ", ".join(problems) + ")")


def resolve_target() -> Path:
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    folder = Path(configured) if configured else Path("/output")
    return folder / "entry.txt"


def publish(target: Path, content: str) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    descriptor, staging = tempfile.mkstemp(dir=target.parent, prefix=".staging-")
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as out:
            out.write(content)
            out.flush()
            os.fsync(out.fileno())
        os.replace(staging, target)
        os.chmod(target, 0o644)
    except BaseException:
        Path(staging).unlink(missing_ok=True)
        raise


def main() -> int:
    gate(TEXT)
    content = f"{TEXT}\n"
    target = resolve_target()
    publish(target, content)
    # Byte-exact read-back, not just a visual once-over.
    if target.read_bytes() != content.encode("utf-8"):
        raise RuntimeError("entry.txt read-back did not match")
    print(TEXT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
