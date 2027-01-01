"""Price a damaged five-bit instruction before moving the physical cut."""

from collections import Counter
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyseven.rightsets import read
from ..fiftysix.causalbill import bill
from .rightsets_common import emit


def first_overlap(A, U):
    return next(
        (
            [i, j, r]
            for i, j in combinations(range(6, 19), 2)
            if i in U
            for r in range(32)
            if all((A[d - 6] ^ r).bit_count() <= 1 for d in (i, j))
        ),
        None,
    )


def actual(A, U, blind):
    assert len(A) == 13 and all(w in range(32) for w in A)
    load = []
    charges = Counter()
    for r in range(32):
        H = [i for i, w in enumerate(A, 6) if (r ^ w).bit_count() <= 1]
        assert not set(H[:-1]) & U
        load.append(len(H))
        for t in H:
            for err in (None, *blind):
                answer = H[-1]
                asks = 0
                for d in H[:-1]:
                    asks += 1
                    if (d >= t) ^ (d == err):
                        answer = d
                        break
                assert answer == t
                charges[asks] += 1
    assert sum(charges.values()) == 234
    return load, sorted(charges.items())


def independent(data):
    cases = []
    for i, j, n, A, *_ in data:
        for h in range(6, 17):
            if h not in (i, j):
                cases.append((i, j, h, A))
    text = "".join(" ".join(map(str, [i, j, h, *A])) + "\n" for i, j, h, A in cases)
    with TemporaryDirectory() as d:
        exe = Path(d) / "cuts"
        check_output(
            ["g++", "-std=c++20", "-O3", "-o", exe, Path(__file__).with_suffix(".cpp")]
        )
        raw = check_output([exe], input=text, text=True).splitlines()

    histogram = Counter()
    out = []
    for (i, j, h, A), line in zip(cases, raw, strict=True):
        cap, k, nodes, *V = map(int, line.split())
        s, t, u = sorted((i, j, h))
        assert cap == (
            3 if s >= 9 and t >= 13 and u == 16 else max(4, (18 - t + 1) // 2, 18 - u)
        )
        assert k == sum(a != b for a, b in zip(A, V, strict=True))
        L, Q = actual(V, {i, j, h, 18}, (i, j))
        assert max(L) == cap and Q[-1][0] == cap - 1
        histogram[cap - 1, k] += 1
        # The old codes also fail when 18 becomes the newly protected cut.
        old = [first_overlap(A, {i, j, h, m}) for m in (18, 17)]
        assert all(old)
        out.append([i, j, h, A, V, k, nodes, old, L, Q])
    return {"runs": out, "counts": [[*k, n] for k, n in sorted(histogram.items())]}


def geometry():
    # Up to translating the first unprotected centre to zero.
    W = [v for v in range(32) if v.bit_count() >= 3]
    counts = Counter()
    for H in combinations(W, 3):
        if any((u ^ v).bit_count() < 3 for u, v in combinations(H, 2)):
            continue
        C = (0, *H)
        for t in W:
            V = [u for u in W if (u ^ t).bit_count() >= 3]
            if t not in H:
                continue
            u, v = [x for x in H if x != t]
            assert [x for x in V if (x ^ u).bit_count() >= 3] == [v]
            for x in C:
                assert sorted((x ^ y).bit_count() for y in C) == [0, 3, 3, 4]
            assert not any(
                (x ^ v).bit_count() >= 3 and (x ^ u).bit_count() >= 3 for x in V
            )
            counts[t.bit_count()] += 1
    lo = [
        sum(
            x.bit_count() in (0, 1, 4, 5) for x in range(32) if (x ^ w).bit_count() <= 1
        )
        for w in range(32)
    ]
    assert min(lo) == 2 and lo[0] == 6 and lo[15] == 2
    return {
        "punctures": [[k, v * 2 * 32] for k, v in sorted(counts.items())],
        "layers": lo,
    }


def shared(data):
    records = []
    for h in range(6, 17):
        V = (
            [0, 7, 11, 11, 13, 19, 21, 21, 25, 30, 30, 7, 25]
            if h < 8
            else [0, 12, 0, 7, 11, 11, 21, 21, 25, 30, 30, 7, 25]
        )
        V.insert(h - 6, V.pop(0 if h < 8 else 2))
        assert not first_overlap(V, {h, 17})
        assert not first_overlap(V, {h, 18})
        L = bill(5, tuple(V), 0, 0)
        q = max(t[2] for t in L)
        assert q == (4 if h < 8 else 3)
        records.append([h, V, q, sorted(Counter(t[2] for t in L).items())])
    ctrl = []
    for words, x, y, z in data:
        L = bill(3, tuple(words), 0, 2)
        assert [x, y, z] == [max(t[4] for t in L if t[0] == k) for k in (11, 18)] + [
            max(t[4] for t in L)
        ]
        ctrl.append([x, y, z])
    return {"placements": records, "bills": ctrl}


def run():
    data = read("rightsets_service", 60)["execution"]
    return {
        "independent": independent(data["rows"]),
        "shared": shared(data["shared"]),
        "geometry": geometry(),
    }


if __name__ == "__main__":
    emit(run)
