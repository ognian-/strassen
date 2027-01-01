"""LXIII. Price all 1,326 pairs beyond two and retain previously bought settings separately."""

from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..sixtyone.calibrations import old
from ._write import emit

P = (2, 3, 4, 5, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128, 199, 256, 512, 1024, 0)
V = 1 << 24


def graph():
    pairs = list(combinations(old(59, "sharedlengths")["widths"], 2))
    t = [str(len(pairs)), *[f"{a} {b}" for a, b in pairs], "0"]
    for _, _, n, X, _ in old(54, "pascaldata"):
        A = np.frombuffer(bytes.fromhex(X), dtype="<i2")
        assert len(A) == 2 * n
        t.extend([str(n), " ".join(map(str, A.tolist()))])
    source = (
        Path(__file__).parent.parent / "sixtyone/calibrationsweight.cpp"
    ).read_text()
    # Use the same physical path search and stock solver at the new integer prices.
    a, b = source.index("constexpr int N ="), source.index("using Costs")
    denom = ",".join(str(int(p != 0)) for p in P)
    numer = ",".join(str(p or 1) for p in P)
    header = f"constexpr int N = {len(P)};\nconstexpr int den[N] = {{{denom}}}, num[N] = {{{numer}}};\n"
    with TemporaryDirectory() as d:
        path = Path(d) / "w"
        check_output(
            ["g++", "-x", "c++", "-std=c++20", "-O2", "-march=native", "-o", path, "-"],
            input=source[:a] + header + source[b:],
            text=True,
        )
        words = np.fromstring(
            check_output([path], text=True, input="\n".join(t) + "\n"),
            sep=" ",
            dtype=np.int64,
        )
    n = 12 * len(P) * len(pairs)
    return words[:n].reshape(12, len(pairs), len(P)), words[n:].reshape(len(P), 12, 13)


def price(p, w):
    x, y = divmod(int(w), V)
    return [x - p * y, y] if p else [y, x]


def quote(p, rows):
    cost = [b + p * s if p else s for b, s, *_ in rows]
    low = max(Q(cost[4] - z, i - 4) for i, z in enumerate(cost) if i > 4)
    high = min(Q(cost[4] - z, i - 4) for i, z in enumerate(cost) if i < 4)
    return [str(low), str(high)]


def run():
    grid, paths = graph()
    historic = old(61, "calibrationsweight")["plans"]
    results = []
    for k, p in enumerate(P):
        free = []
        fixed = []
        for j, (best, *ids) in enumerate(paths[k].tolist()):
            assert len(set(ids)) <= j + 1
            assert best == sum(int(grid[i, l, k]) for i, l in enumerate(ids))
            free.append([*price(p, best), ids])
            offers = []
            for n, (_, plans, *_) in enumerate(historic):
                kept = sorted(set(plans[j][3]))
                chosen = [
                    min(kept, key=lambda l, i=i: grid[i, l, k]) for i in range(12)
                ]
                cost = sum(int(grid[i, l, k]) for i, l in enumerate(chosen))
                offers.append((cost, chosen, n))
            win, chosen, n = min(offers)
            assert win >= best
            fixed.append([*price(p, win), chosen, n])
        results.append([p, quote(p, free), quote(p, fixed), free, fixed])
        print(p, quote(p, free), quote(p, fixed), flush=True)
    for i, k in ((0, -2), (-1, -1)):
        assert [x[:2] for x in results[i][-2]] == [x[:2] for x in historic[k][1]]
    return results


if __name__ == "__main__":
    emit(run)
