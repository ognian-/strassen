"""Cross the symbolic boundary at p=0 once for all retained small masks."""

import json
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..twentytwo.variations import letters, mask
from .variations import power, small


def run(times, inputs):
    panel = json.loads((inputs / "variations.json").read_text())[1]
    ids = [i for i, r in enumerate(panel["rows"]) if r[1] == -2]
    with TemporaryDirectory() as d:
        exe = Path(d) / "big"
        check_call(
            [
                "g++",
                "-O3",
                "-std=c++17",
                Path(__file__).with_suffix(".cpp"),
                "-lgmpxx",
                "-lgmp",
                "-o",
                exe,
            ]
        )
        n, *v = map(int, check_output([exe], text=True).split())
    # Independent modular evaluation of each coordinate with nonzero denominator.
    for j, p in enumerate([1000000007, 1000000009, 998244353]):
        a = 4060
        u, y = power(a, 16 * a, p)
        E = (a + u * u * (u * u - a)) % p
        z = [
            (2 * E * E - 2 * a * a) * pow(u, -1, p),
            (E - 1) * pow(4 * a, -1, p),
            y * pow(16 * a * a, -1, p),
            u,
        ]
        assert [x % p for x in z] == v[j + 1 :: 4]
    expanded = 0
    for i in ids:
        f, _, k, bit = panel["rows"][i]
        q = list(small(f, 0))
        if k >= 0:
            q[k] += 1 << bit
        assert (
            mask(q) == f | 64 and q[0] == 4060 and q[23:25] == [2 * 4060**2 - 1, 8120]
        )
        expanded += sum(
            x.bit_length() for h, x in zip(letters, q) if h not in "cdru"
        ) + sum(v[::4])
    return dict(
        rows=ids,
        widths=v[::4],
        residues=[v[j::4] for j in (1, 2, 3)],
        products=n,
        expanded_bits=expanded,
        remaining=len(panel["rows"]) - len(ids),
    )
