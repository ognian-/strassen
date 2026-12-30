"""Stop a streaming export at the last theorem in an ordered selection.

This is an optional shortcut after validating the full compressed file.
Feed zstd output on stdin. The decompressor can receive SIGPIPE at the end.
"""

import argparse
import hashlib
import sys
from pathlib import Path

TARGETS = {
    b"SolubleTowers.algebraicTwistSeparation_holds": 2744668,
    b"SolubleTowers.step1": 2797260,
    b"SolubleTowers.M.tpu": 3451059,
    b"SolubleTowers.N.sep1": 2743389,
    b"SolubleTowers.M.s1": 3545271,
    b"AdmissibleClasses.T.step1G_of": 3448427,
}


def process(selection, stream, out):
    i, kind, name = selection.read_bytes().splitlines()[-1].split(b"\t")
    assert kind == b"thm" and int(i) == TARGETS[name]
    token = b'\n{"thm":{"all":[' + i + b'],"levelParams":[],"name":' + i + b","
    rest = b""
    n = 0
    digest = hashlib.sha256()
    while data := stream.read(1024 * 1024):
        buf = rest + data
        found = buf.find(token)
        if found != -1 and (stop := buf.find(b"\n", found + 1)) != -1:
            block = buf[: stop + 1]
            out.write(block)
            digest.update(block)
            return n + len(block), digest.hexdigest()
        # A declaration here is one short line. Keep it intact even if
        # the needle falls either side of the buffer boundary.
        count = max(0, len(buf) - 2048)
        block = buf[:count]
        out.write(block)
        digest.update(block)
        n += count
        rest = buf[count:]
    raise ValueError("the final theorem record was absent or incomplete")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("selection", type=Path)
    args = p.parse_args()
    print(
        *process(args.selection, sys.stdin.buffer, sys.stdout.buffer), file=sys.stderr
    )
