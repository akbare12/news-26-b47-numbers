#!/usr/bin/env python3
"""news-26-b47-numbers — make.fun news-image-20261126 entry runner.

Layout V45: masthead + DATE CHECK (2 lines) -> 3 hero BANDS stacked
full-width (art LEFT 25% / text MIDDLE 50% / stat bar RIGHT 25% vertical)
-> cards 2x5 full-width -> map strip (12 pins) -> ALSO 3 columns ->
timeline strip -> footer. 50 stories total (3 heroes + 10 cards + 37 ALSO).

This runner is STANDARD LIBRARY ONLY (os / shutil / sys). It must run
inside the grader's stdlib-only sandbox, where PIL and numpy are NOT
installed, the repo is copied read-only, and the working directory is
unrelated to the repo. It therefore does NO rendering at all: the image
is rendered at build time by gen.py (PIL) and shipped as entry.png next
to this file. All this runner does is copy that pre-rendered PNG into
the grader's output directory.

Contract (per bounty RULES / grader):
  - DST = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"),
                       "entry.png")
  - the output directory may not exist yet -> created here
  - the output file must be a valid PNG, 1024x1024, RGB
  - exit code 0 on success, non-zero with a message on failure

No network, no subprocess, no third-party imports, no writes anywhere
except the single output file. Safe to run from any cwd, read-only repo.
The copy is verified byte-for-byte, so the graded image is exactly the
image the builder verified locally (same sha256, same dimensions).
"""

import hashlib
import os
import shutil
import sys

# Expected fingerprint of the shipped image (build-time render).
# The runner verifies the copy byte-for-byte so a truncated or swapped
# entry.png fails loudly here instead of silently grading wrong.
EXPECTED_SHA256 = "a88f638095d7d26085522babd21acd481ab569235df6bc10608dd68f99b00cf7"
EXPECTED_BYTES = 207786
EXPECTED_SIZE = (1024, 1024)


def _sha256(path):
    """Return the hex sha256 of a file, streaming so big files stay cheap."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _png_size(path):
    """Read PNG width/height from the IHDR chunk without any imaging lib."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 33 or head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    if head[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    w = int.from_bytes(head[16:20], "big")
    h = int.from_bytes(head[20:24], "big")
    return (w, h)


def main(argv=None):
    """Copy entry.png next to this file into MAKEFUN_OUTPUT_DIR/entry.png."""
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        print("error: entry.png missing next to main.py", file=sys.stderr)
        return 1
    if _sha256(src) != EXPECTED_SHA256:
        print("error: entry.png sha256 mismatch (re-render with gen.py)",
              file=sys.stderr)
        return 1
    if os.path.getsize(src) != EXPECTED_BYTES:
        print("error: entry.png size mismatch", file=sys.stderr)
        return 1
    if _png_size(src) != EXPECTED_SIZE:
        print("error: entry.png is not 1024x1024", file=sys.stderr)
        return 1
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, "entry.png")
    shutil.copyfile(src, dst)
    if _sha256(dst) != EXPECTED_SHA256:
        print("error: copied entry.png sha256 mismatch", file=sys.stderr)
        return 1
    print("wrote %s (%d bytes, sha256 %s)" % (dst, EXPECTED_BYTES, EXPECTED_SHA256))
    return 0


if __name__ == "__main__":
    sys.exit(main())
