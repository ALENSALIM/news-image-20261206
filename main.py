#!/usr/bin/env python3
"""Entry program for make.fun news-image-20261206.

Copies the bundled entry.png to /output/entry.png after verifying its
SHA-256. Standard library only; deterministic; exits 0 on success.

It never deletes its output folder: it only clears files inside /output.
"""

import hashlib
import os
import shutil
import sys

EXPECTED_SHA256 = "e4b6ea58750a4b6eb9574f7211316c2afddbebd6b790fa8d8d21dcd2dc494c5f"
OUTPUT_DIR = "/output"
OUTPUT_NAME = "entry.png"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    with open(src, "rb") as f:
        data = f.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        print(f"entry.png sha256 mismatch: got {digest}, "
              f"expected {EXPECTED_SHA256}", file=sys.stderr)
        return 1

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    # Clear only the files inside the output folder, never the folder itself.
    for name in os.listdir(OUTPUT_DIR):
        path = os.path.join(OUTPUT_DIR, name)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.remove(path)

    dst = os.path.join(OUTPUT_DIR, OUTPUT_NAME)
    with open(dst, "wb") as f:
        f.write(data)
    with open(dst, "rb") as f:
        written = hashlib.sha256(f.read()).hexdigest()
    if written != EXPECTED_SHA256:
        print(f"output sha256 mismatch: got {written}", file=sys.stderr)
        return 1
    print(f"wrote {dst} ({len(data)} bytes, sha256 {written})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
