"""Recheck every XXVI conflict using original host and projection order."""

from ..twentysix.check import failures
from .common import get, batch, HERE, ARCHIVE


def run(times, inputs):
    grouped = {}
    for k, item in failures(ARCHIVE):
        grouped.setdefault(k, []).append(item)
    chunks = [
        (k, sum(v[i : i + 48], []))
        for k, v in grouped.items()
        for i in range(0, len(v), 48)
    ]
    proof = batch("verify", chunks, times, 5, HERE.parent / "twentysix")
    assert proof == get("check")["pairs"]
    return {
        k: [len(v), sum(x[-1] for x in v if x[1] != x[2])] for k, v in proof.items()
    }
