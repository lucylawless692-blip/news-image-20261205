#!/usr/bin/env python3
"""Copy the day's front page to the grader's output directory.

The image itself (front-page.png, drawn by draw.py) ships in this
repository; this program's only job is to place its bytes at
<output dir>/entry.png, where the output dir is $MAKEFUN_OUTPUT_DIR
when set, else /output when usable, else this file's own directory.

Pure Python stdlib: no third-party packages, no fonts, no network.
"""

import os

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "front-page.png")


def output_dir():
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return env
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        return "/output"
    return HERE


def main():
    with open(SOURCE, "rb") as fh:
        data = fh.read()
    dest = os.path.join(output_dir(), "entry.png")
    with open(dest, "wb") as fh:
        fh.write(data)
    try:
        os.chmod(dest, 0o644)
    except OSError:
        pass
    print("wrote", dest, len(data), "bytes")


if __name__ == "__main__":
    main()
