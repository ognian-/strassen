"""Eight-pair physical route certificates, odd minors and legal extensions."""

import json
from math import gcd
from pathlib import Path
from time import perf_counter

from ..fiftyfour import _addresses as ad
from . import _oddminor as om


def schedule(name):
    return json.loads(Path(__file__).with_name("_eightwords.json").read_text())[name]


def verify(name, step, limit):
    word = schedule(name)
    batches = word.split(".")
    O, W = ad.route(8, word)
    assert len(O) == limit and len(W) == 1430 and sum(map(len, batches)) == 1422
    if name == "frozen":
        assert "7" not in word + step
    root = int(step, 16) % 8
    assert root not in [int(c, 16) % 8 for c in batches[-1]]
    T = ad.permute(O[-1], step)
    new = ad.observe(T)[root]
    _, extended = ad.route(8, word + step, True)
    assert sorted(extended) == sorted(W + [new])
    forced = ".".join([batches[0][0], batches[0][1:], *batches[1:]])
    U, V = ad.route(8, forced)
    assert len(U) == limit + 1 and sorted(V) == sorted(W)
    assert sorted(ad.route(8, forced + step, True)[1]) == sorted(extended)
    physical = ad.physical(8, [*O, T, U[1]])
    _, H, M = ad.panel(8)
    A = H[W]
    cert = om.certificate(A, H[[new]])
    assert cert["added"] == 0
    j, det = cert["replaced"], cert["det_abs"]
    assert gcd(det, cert["other_abs"]) == 1
    pairs = M[: len(M) // 2]
    attempts = om.candidates(A, H[pairs], det)
    levels = [min((int(m) & 255).bit_count(), (int(m) >> 8).bit_count()) for m in W]
    return {
        "checkpoints": limit,
        "after_compulsory": len(U),
        "addresses": len(W),
        "band_counts": [levels.count(i) for i in range(5)],
        "physical_rotations": physical,
        "final_move": step,
        "new_mask": new,
        "replaced_mask": W[j],
        "minors": cert,
        "one_exchange_candidates": attempts,
    }


def run(times, inputs):
    result = {}
    for name, i, bound in (("open", "1", 179), ("frozen", "b", 327)):
        t = perf_counter()
        result[name] = verify(name, i, bound)
        times[name] = perf_counter() - t
    return result
