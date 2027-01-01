"""Independent arithmetic and small witnesses for the LXV bridge studies."""

import json
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

import numpy as np

from composition.sixtyfive import mirror, subsets
from composition.sixtythree.rootlaw import ratio

ARCHIVE = Path(__file__).parent / "artifacts" / "campaign65"


def report(key):
    return json.loads((ARCHIVE / (key + ".json")).read_text())


def test_angular_shadow():
    steps = iter(report("subsets")["nodes"])
    leaves = []

    def visit(f):
        if len(f) < 300:
            leaves.append(len(f))
            return
        t = next(steps).split()
        assert len(set("".join(t))) == sum(map(len, t)) == len(t) + 7
        for a in t:
            assert a in f
            visit(
                {
                    w
                    for w in f
                    if not any(
                        all(i <= j for i, j in zip(a, b, strict=True))
                        for b in combinations(w, len(a))
                    )
                }
            )

    visit(
        {
            "".join(x)
            for n, k in [(14, 2), (12, 3), (10, 4)]
            for x in combinations("abcdefghijklmn"[:n], k)
        }
    )
    assert leaves == subsets.run()["terminal_upper_bounds"]


def test_calibration_minors_and_tag_distances():
    for key in ["sparse", "positive"]:
        data = report("pilots")[key]
        M = np.array(data["matrix"])
        assert (
            min(
                abs(round(np.linalg.det(M[list(t)]))) for t in combinations(range(7), 4)
            )
            == data["minor"]
            > 0
        )
        for i, j in combinations(range(7), 2):
            p, q = [np.delete(M[:, 0], h) for h in (i, j)]
            for k in combinations(range(6), 4):
                x, y = p[list(k)], q[list(k)]
                if any(i <= h < j for h in k):
                    assert max(abs(x / x.max() - y / y.max())) >= 0.5


def test_chart_assignments():
    for u, v in [(3, 5), (1, 3), (1, 7), (7, 7)]:
        a = u * u - v * v
        val = (a & -a).bit_length() - 1 if a else 99
        for d, k in product(range(1, 8), range(5)):
            m = 1 << d
            overlap = any(
                (u * pow(v, -1, m) - v * pow(u, -1, m) - t) % m == 0
                for t in range(0, m, 2**k)
            )
            assert overlap == (min(d, k) <= val)
            for s in (-1, 1):
                assert ((u * u - s * v * v) % m == 0) == (d <= (val if s == 1 else 1))


def test_curvature():
    for m, h in product((2, 3, 4, 9), range(1, 7)):
        mod = m ** (h + 2)
        x = ratio(h, Fraction(1, m), h + 17)
        w = [
            int(a * m ** (j + 1)) * pow(1 + m, -2 * j, mod) % mod
            for j, a in enumerate(x)
        ]
        v = [(c - 2 * b + a) % mod for a, b, c in zip(w, w[1:], w[2:])]
        assert all(t % m ** min(k + 2, h) == 0 for k, t in enumerate(v))
        if h > 1:
            assert len(set(v[h:])) == 1 and (v[h] + m**h) % m ** (h + 1) == 0
        else:
            assert all((t + m - k * m * m) % mod == 0 for k, t in enumerate(v))


def test_mirror_weighted_support():
    t = report("mirror")
    z = mirror.contacts()
    xy = np.concatenate((np.ones((len(z), 1), int), z), axis=1)
    N = np.array(t["weighted"]["left"])
    J = mirror.evals(z)
    for i, j in product((0, 1, 2), (0, 3, 4)):
        assert not ((N.T * (xy[:, i] * xy[:, j])) @ J % 457).any()
    assert min(np.count_nonzero(N @ np.array([a, 1]) % 457) for a in range(457)) == 54
    assert np.count_nonzero(N[:, 0]) >= 54
    assert t["regular"][0]["labels"] == t["broken"]["labels"]
    for row in [*t["regular"], t["broken"]]:
        assert (
            np.flatnonzero(J @ np.array(row["tangent"]) % 457 == 0).tolist()
            == row["labels"]
        )


def test_legal_guard_sets():
    x = report("blinds")
    assert len(set(x["legal"])) == 16 and min(w.count("1") for w in x["legal"]) == 8
    for i, c in x["powers"].items():
        assert sum(c.values()) == 4 * 3 ** (int(i) - 1) and max(map(int, c)) <= 2


def test_arbitrary_forks():
    src = json.loads((ARCHIVE.parent / "campaign64/guards.json").read_text())
    for mode in ("open", "home"):
        steps = src["gallery"]["whole_" + mode]["transitions"]

        def walk(i, w, steps=steps):
            k = 0
            for a in w:
                i, v = steps[i]["st".index(a)]
                k += v
            return i, k

        for i in range(len(steps)):
            s, t = walk(i, "sts"), walk(i, "tst")
            assert s[0] in [5, 9] and t[0] in [7, 9]
            assert s[1] + (s[0] != 9) == t[1] + (t[0] != 9)
        for i in (5, 8):
            assert walk(i, "tst") == (9, 1)
        for i in (7, 10):
            assert walk(i, "sts") == (9, 1)


def test_reference_differences():
    pairs = list(combinations(range(5), 2))
    for omitted in combinations(pairs, 3):
        live = [p for p in pairs if p not in omitted]
        for k in range(1, 128):
            rows = [0] * 5
            for l, (i, j) in enumerate(live):
                if k >> l & 1:
                    rows[i] |= 1 << j
                    rows[j] |= 1 << i
            assert any(r.bit_count() in (1, 2, 3) for r in rows)


def test_all_ten_physical_exchanges():
    from composition.sixtyfour.fresh import solve
    from composition.sixtytwo.jones import mask
    from composition.sixtytwo.retire import read

    s = report("exchange")
    assert s["winners"] == len(s["first"]) == 10
    for names, (r, triple) in zip(s["first"], s["tested"], strict=True):
        assert len(set(names)) == 80 and r == 70
        _, null = solve([mask(w) for w in names])
        assert len(null) == 10
        columns = {
            sum((x >> j & 1) << i for i, x in enumerate(null)) for j in range(80)
        }
        assert len(columns) == 80 and 0 not in columns
        assert all(not any((a ^ b) in columns for b in columns) for a in columns)
        # Recompute the rank directly after the three specific erasures.
        A = np.array([read(w) for i, w in enumerate(names) if i not in triple]) % 3
        k = 0
        for c in A.T:
            if not c[k:].any():
                continue
            u = k + np.flatnonzero(c[k:])[0]
            A[[u, k]] = A[[k, u]]
            A[k] = A[k] * c[k] % 3
            A[k + 1 :] = (A[k + 1 :] - c[k + 1 :, None] * A[k]) % 3
            k += 1
        assert k < 70
