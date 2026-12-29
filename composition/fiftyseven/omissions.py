"""Replay and extend the simultaneous odd-weight omission filter."""

from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fortyseven.common import past


def root(B):
    a = 1
    for j in range(2, B):
        if (a * a - a + 4) % (2 << j):
            a += 1 << j
        assert (a * a - a + 4) % (2 << j) == 0
    return a


def parity(exe, b, terms, scales):
    assert len(terms) == b
    data = f"{b} {len(scales)}\n" + " ".join(map(str, terms + scales))
    u = check_output([exe], input=data, text=True).strip()
    assert len(u) == len(scales)
    return list(map(int, u))


def raw(exe, k, n):
    u = [2, 1]
    while len(u) <= k:
        u.append(u[-1] - 4 * u[-2])
    for b in range(1, n + 1):
        q = 1 << (b + 2)
        terms = [((2 * u[k - i - 1] - u[k - i]) << i) % q for i in range(b)]
        if parity(exe, b, terms, [1]) == [1]:
            return b
    return 0


def sweep(exe, depth):
    old = past(56, "switchdegree")["residues"]
    assert old["survivors"][:3] == [0, 744, 14312]
    a = root(depth + 2)
    rows = []
    survived = [0]
    for b in range(1, depth + 1):
        q = 1 << (b + 2)
        if b > 1:
            survived = survived + [z + (1 << (b - 1)) for z in survived]
        oldterms = [(pow(a, -i, q) << i) % q for i in range(b)]
        period = 1 << max(1, b - 2)
        keys = sorted({k % period for k in survived})
        base = pow(a, -1, q) * (2 - a) % q
        assert (pow(a, period, q) - 1) % (1 << b) == 0
        scores = parity(exe, b, oldterms, [base * pow(a, k, q) % q for k in keys])
        D = dict(zip(keys, scores, strict=True))
        if b <= 17:
            control = parity(
                exe, b, oldterms, [base * pow(a, k, q) % q for k in survived]
            )
            assert control == [D[k % period] for k in survived]
        survived = [z for z in survived if not D[z % period]]
        rows.append(
            [b, len(keys), len(survived), min(survived[1:], default=None), survived]
        )
        if b == 20:
            assert survived == old["survivors"]
    return rows


def run(times, inputs):
    depth = 27
    with TemporaryDirectory() as h:
        exe = Path(h) / "omit"
        check_call(
            [
                "g++",
                "-std=c++17",
                "-Wall",
                "-Wextra",
                "-O3",
                "-march=native",
                Path(__file__).with_name("_omissions.cpp"),
                "-o",
                exe,
            ]
        )
        waves = sweep(exe, depth)
        trials = {}
        for k in [*range(6, depth + 2, 2), 744, 14312, 26344, 29128]:
            t = raw(exe, k, min(k - 2, depth))
            if k >= depth + 2:
                pred = next((b for b, _, _, _, s in waves if k % (1 << b) not in s), 0)
                assert t == pred
            trials[k] = t
    return {"waves": waves, "direct": trials}
