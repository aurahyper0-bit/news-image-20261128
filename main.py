#!/usr/bin/env python3
"""news-image-20261128 entry: copy the front page to the output directory.

The image this program ships is entry.png, a 1024x1024 newspaper front page
titled "The World -- 28 November 2026", drawn in the build session from the
verified news of Saturday 28 November 2026 and held beside this file in the
repository. The program uses only the Python standard library: it copies that
image to the output directory the grader provides.

Run locally with:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
The grader runs it with no network and expects /output/entry.png.
"""

import hashlib
import os
import shutil
import sys
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def picture_problems(path):
    """Return a list of gate-limit problems for the picture, if any."""
    problems = []
    size = path.stat().st_size
    if size > MAX_BYTES:
        problems.append(f"picture cap: {size} bytes > {MAX_BYTES} bytes")
    with open(path, "rb") as handle:
        head = handle.read(33)
    if head[:8] == b"\x89PNG\r\n\x1a\n":
        width = int.from_bytes(head[16:20], "big")
        height = int.from_bytes(head[20:24], "big")
    else:
        problems.append("picture: entry.png is not a PNG file")
        return problems
    if (width, height) != (MAX_WIDTH, MAX_HEIGHT):
        problems.append(
            f"picture: {width}x{height}, expected exactly "
            f"{MAX_WIDTH}x{MAX_HEIGHT}"
        )
    return problems


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        print("entry.png is missing beside main.py", file=sys.stderr)
        return 1
    for problem in picture_problems(source):
        print(problem, file=sys.stderr)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(source, target)
    source_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    target_hash = hashlib.sha256(target.read_bytes()).hexdigest()
    if source_hash != target_hash:
        print(
            f"copy mismatch: {target} sha256 {target_hash} "
            f"!= source {source_hash}",
            file=sys.stderr,
        )
        return 1
    print(f"wrote {target} ({target.stat().st_size} bytes, sha256 {target_hash})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
