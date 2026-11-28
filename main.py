#!/usr/bin/env python3
"""Entry program for make.fun news-image-20261127 (v3).

Copies the pre-drawn entry image to /output/entry.png.
Stdlib only. Deterministic: the output bytes are exactly the bytes of
the bundled entry.png, written with mode 0644.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "entry.png")
    with open(src, "rb") as f:
        data = f.read()
    # Fail loudly on a corrupt bundle instead of writing a bad entry.
    if data[:8] != b"\x89PNG\r\n\x1a\n" or len(data) > 1048576:
        raise SystemExit("entry.png is not a valid PNG under 1 MiB")
    os.makedirs("/output", exist_ok=True)
    out = "/output/entry.png"
    with open(out, "wb") as f:
        f.write(data)
    os.chmod(out, 0o644)


if __name__ == "__main__":
    main()
