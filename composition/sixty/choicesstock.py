"""The two-label experiment on word 538."""

from collections import Counter

from ..fiftynine.anypair import alphabet
from ..fiftyseven._outstock import board, fringe, params, s


def data(wide=True, physical=True):
    (I, P, T), _, S, _ = params()
    B = set(I) | set(P) | S | {t for r in T for t in r[1:]}
    all_rows = [w for v in fringe(S).values() for w in v]
    if wide:
        all_rows += [w for v in alphabet()[1] for w in v]
    {s.column(r) for r in B}
    tags = Counter()
    for x, y, z in all_rows:
        a, b, c = (v if v in B else -1 for v in (x, y, z))
        ghost = {s.column(r) for r in (x, y, z) if r not in B}
        mask = sum(
            1 << j
            for j, t in enumerate(T)
            if any(s.column(r) in ghost for r in s.sides(t)[1])
        )
        block = tuple(sorted(v for v in B if s.column(v) in ghost)) if physical else ()
        tags[(min(a, b), max(a, b), c, mask, block)] += 1
    minimal = Counter()
    for (x, y, z, m, q), v in tags.items():
        subset = min(
            (
                r
                for a, b, c, n, r in tags
                if (a, b, c, n) == (x, y, z, m) and set(r) <= set(q)
            ),
            key=lambda r: (len(r), r),
        )
        minimal[x, y, z, m, subset] += v
    tags = minimal
    msg = (
        board()
        + str(len(tags))
        + "\n"
        + "".join(
            " ".join(map(str, (*row[:-1], len(row[-1]), *row[-1]))) + "\n"
            for row in sorted(tags)
        )
    )
    return msg, tags


def invert(S, paid, proof):
    """Undo each of the 16 calls and each action separately, including debt."""
    I, _, T = S
    h = set(proof["terminal"])
    d = Counter()

    def undo(z):
        a, b = s.sides(z)
        assert h.issuperset(b) and not h.intersection(a)
        h.difference_update(b)
        h.update(a)
        assert len({s.column(x) for x in h}) == len(h)

    date = len(T)
    rows = []
    for j in reversed(range(len(paid))):
        k, n, a, b, c = paid[j]
        while date > k:
            date -= 1
            undo(T[date])
        undo((n, a, b, c))
        u = s.label(n, a, b, c)[2]
        d[u] += 1 if n == 1 else -1
        assert d[u] >= 0
        assert (k, sorted(h), sorted(d.elements())) == proof["slots"][j]
        rows.append([j, k, n, a, b, c, len(h), sum(d.values())])
    while date:
        date -= 1
        undo(T[date])
    assert h == set(I) and not +d
    return rows


def physical():
    from itertools import product

    from ..fiftyseven import outwalk as o

    S, _labels, (paid, _), _ = o.jobs()
    assert len(paid) == 130 and not s.ledger(paid)
    R = s.history(*S, paid)
    reverse = invert(S, paid, R)
    I, p, T = S
    B = params()[2] | set(I) | set(p) | {t for r in T for t in r[1:]}
    j = 18
    k, h, d = R["slots"][j]
    assert k == 2 and len(set(d)) == 2
    V = [w for v in alphabet()[1] for w in v]
    C = {s.column(t) for t in h}

    def ok(a, b, c):
        return (
            c in d
            and c in h
            and not {s.column(a), s.column(b)} & (C - {s.column(c)})
            and not {a, b} & B
        )

    names = [[x for x in V if ok(*x) and x[2] == u] for u in d]
    assert [len(z) for z in names] == [39, 39]
    assert len({t for z in names for a, b, c in z for t in (a, b)}) == 156
    want, _ = s.sides(T[k])
    assert not set(want) <= set(h)
    bad = []
    counts = Counter()
    witness = []
    for (i, x), (l, y) in product(enumerate(names[0]), enumerate(names[1])):
        if len(set(map(s.column, x + y))) < 6:
            bad.append([i, l])
            continue

        def loop(rows, H=h, D=d):
            live = set(H)
            owe = set(D)
            peak = len(live)
            for _, n, a, b, c in rows:
                assert not live.issuperset(want)
                take, give = s.sides((n, a, b, c))
                assert live.issuperset(take)
                if n == 1:
                    owe.remove(a)
                else:
                    assert not set(take) & (set(want) | owe)
                    owe.add(c)
                live.difference_update(take)
                live.update(give)
                assert len(live) == len({s.column(q) for q in live})
                peak = max(peak, len(live))
            assert live == set(H) and owe == set(D)
            return peak

        for r, t in product(range(2), repeat=2):
            rows = [[k, 1, u, a, b] for a, b, u in ((x, y) if r else (y, x))] + [
                [k, 2, *v] for v in ((x, y) if t else (y, x))
            ]
            assert not s.ledger(rows)
            counts[loop(rows), r, t] += 1
            if len(witness) < 4:
                word = paid[:j] + rows + paid[j:]
                q = s.history(*S, word)
                assert (
                    q["terminal"] == R["terminal"]
                    and q["slots"][:j] + q["slots"][j + 4 :] == R["slots"]
                )
                assert not s.ledger(word)
                invert(S, word, q)
                witness.append([rows, q["slots"][j : j + 5]])
    assert len(bad) == 1
    return {
        "terms": len(B),
        "reverse": reverse,
        "names": names,
        "conflicts": bad,
        "prices": sorted(counts.items()),
        "examples": witness,
        "end": R["terminal"],
    }


def run():
    from pathlib import Path
    from subprocess import check_output
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as td:
        prog = Path(td) / "price"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(prog),
            ]
        )
        raw = [z for t in fringe(params()[2]).values() for z in t]
        narrow = (
            board()
            + str(len(raw))
            + "\n"
            + "\n".join(" ".join(map(str, (*z, 0, 0))) for z in raw)
            + "\n"
        )
        wide, tags = data()
        trials = []
        for i in [1, 2, 0]:
            lines = check_output(
                [str(prog), "2200000", "64", str(i)],
                input=narrow if i else wide,
                text=True,
            ).splitlines()
            trials.append(
                [i, [[row[0], *map(int, row[1:])] for row in map(str.split, lines)]]
            )
    return {
        "gates": trials,
        "classes": [len(tags), sum(tags.values())],
        "paid": physical(),
    }


if __name__ == "__main__":
    from .choicesbase import emit

    emit(run)
