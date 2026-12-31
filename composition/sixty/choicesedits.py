"""Which questions must move on the two old address trees?"""

from functools import lru_cache
from itertools import islice
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive.stopaddress import games
from ..fiftysix._datescope import instance, replay
from ..fortyseven.common import past
from .choicesbase import emit


def trial(V, T, A, t, changes):
    rows, n = instance(V, A)
    allmask = (1 << len(rows)) - 1
    yes = [
        sum(1 << j for j, (_, x) in enumerate(rows) if x >> k & 1) for k in range(28)
    ]
    reject = [
        sum(1 << j for j, (b, x) in enumerate(rows) if not b >> k & 1) for k in range(n)
    ]
    forced = [
        sum(1 << j for j, (b, x) in enumerate(rows) if b == (1 << k)) for k in range(n)
    ]
    calls = [0] * (t + 1)

    def terminal(X):
        return any(not (X & r) for r in reject)

    @lru_cache(maxsize=180000)
    def suffix(X, U, q):
        if not U or terminal(X):
            return True
        if not q or (q == 1 and not terminal(U)):
            return False
        for y in yes:
            if suffix((X & ~y) | U, U & ~y, q - 1) and suffix(
                (X & y) | U, U & y, q - 1
            ):
                return True
        return False

    def go(X, U, k, q, d):
        calls[q] += 1
        if not U or terminal(X):
            return True
        if q <= 2:
            return suffix(X, U, q)
        i, l, r = T[k]
        if i < 0:
            return True
        for j in range(28) if d else (i,):
            y = yes[j]
            rem = d - (i != j)
            if go((X & ~y) | U, U & ~y, l, q - 1, rem) and go(
                (X & y) | U, U & y, r, q - 1, rem
            ):
                return True
        return False

    root = []
    for i, y in enumerate(yes):
        d = changes - (i != T[0][0])
        root.append(
            [
                go(allmask, allmask & y, T[0][2], t - 1, d),
                go(allmask, allmask & ~y, T[0][1], t - 1, d),
            ]
        )
    h = suffix.cache_info()
    suffix.cache_clear()
    return {
        "bound": changes,
        "calls": calls,
        "roots": root,
        "suffix": [h.hits, h.misses],
        "forced": [x.bit_count() for x in forced],
        "passed": any(a and b for a, b in root),
    }


def native(exe, V, T, A, t, root):
    rows, n = instance(V, A)
    stream = [
        (len(rows), n, len(T), t),
        *rows,
        *T,
        (1, 50000000),
        (2, 50000000),
        (3, 50000000),
    ]
    lines = check_output(
        [str(exe)],
        input="".join(" ".join(map(str, row)) + "\n" for row in stream),
        text=True,
    )
    records = [list(map(int, line.split())) for line in lines.splitlines()]
    assert records[1][1] == 28
    assert records[1][2:4] == [
        sum(1 << j for j, r in enumerate(root) if r[h]) for h in range(2)
    ]
    return records


def run():
    with TemporaryDirectory() as d:
        exe = Path(d) / "edits"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(exe),
            ]
        )
        record = []
        for (shape, A, V, T), (s, checks) in zip(
            islice(games(), 2), past(58, "choicesprefix"), strict=True
        ):
            assert s == shape
            proofs = []
            for g, _, tree, book, _ in checks:
                if tree:
                    proof = replay(V, A, tree, book[0], 2)
                    assert proof[0] <= g
                    proofs.append([g, len(tree), proof[0]])
            assert min(x[0] for x in proofs) == 17
            t = 9 + (shape[0] == 3)
            test = trial(V, T, A, t, 2)
            record.append([shape, proofs, test, native(exe, V, T, A, t, test["roots"])])
        return record


if __name__ == "__main__":
    emit(run)
