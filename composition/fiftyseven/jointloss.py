"""Independent joint records after known deletion of date-columns."""

from itertools import combinations, permutations
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyseven.common import get
from .closing import compile_solver
from .sixturns import loops, permuting, record
from .turnjoint import labels, state

REQUIRES = ("turnjoint",)


def cover(table):
    # Swap the hidden layer names 77 and 143, then vary the assignment.
    # This adversary controls the amount of information outside date 4.
    P = list(permutations(range(5)))
    pi = (0, 1, 3, 2, 4)
    B = [P.index(tuple(pi[i] for i in p)) for p in P]
    result = []
    for k in range(1, 16):
        lo = sorted(
            [u for u in range(k + 1) if not u & ~k], key=int.bit_count, reverse=True
        )
        s = sum(
            k.bit_count()
            - next(
                u.bit_count() for u in lo if not u or table[u][0][a] == table[u][0][b]
            )
            for a, b in enumerate(B)
        )
        q = (k >> 2) & 1
        assert s <= 72 * q + 48 * (k.bit_count() - q)
        result.append(s)
    assert len(set(table[4][0])) == 10
    return result


def distance(p, q):
    return sum(
        (p.index(i) < p.index(j)) != (q.index(i) < q.index(j))
        for i, j in combinations(range(5), 2)
    )


def replay(T, S, path, closed, budget, lost, mark):
    P = list(permutations(range(5)))
    bill = sum(k.bit_count() for p, k in path)
    pos = 0
    for p, k in path:
        bill += distance(P[pos], P[p])
        pos = p
    if closed:
        bill += distance(P[pos], P[0])
    assert bill == budget
    atoms = [
        (i, 1 << r) for i, (p, k) in enumerate(path) for r in range(4) if k >> r & 1
    ]
    sub = 0
    floor = None
    for erased in combinations(atoms, lost):
        K = [k for p, k in path]
        for j, r in erased:
            K[j] ^= r
        views = set()
        for v in range(1 + mark):
            for a in range(120):
                w = tuple(
                    T[k][v][S[p][a]] for (p, t), k in zip(path, K, strict=True) if k
                )
                views.add(w)
        assert len(views) == 120 * (1 + mark)
        a = sum(k.bit_count() for k in K)
        floor = a if floor is None else min(floor, a)
        sub += 1
    return [sub, floor]


def run(times, inputs):
    z = get("turnjoint", inputs)
    p, X = loops(6)
    T = []
    _, S = state(5)
    jobs = []
    for s in (0, 1):
        H = labels([record(p, u) for u in X if not s or u[0] * 2 < p], permuting(5), 5)
        for k in H:
            A, B = map(set, H[k])
            assert A.isdisjoint(B) if s else H[k][0] == H[k][1]
        T.append(H)
        jobs.append(
            " ".join(["2500000", *(str(x) for k in range(1, 16) for x in H[k][0])])
        )
    with TemporaryDirectory() as h:
        f = compile_solver(h, "_jointloss")
        raw = iter(check_output([f], input="\n".join(jobs), text=True).splitlines())
    out = []
    for s, H in enumerate(T):
        tests = []
        for lost in range(3):
            for closed in range(2):
                counts = []
                while True:
                    row = next(raw).split()
                    _, r, c, b, n, t, tag, *U = row
                    assert int(r) == lost and int(c) == closed and tag in {"no", "yes"}
                    counts.append([int(b), int(n), int(t)])
                    if tag == "yes":
                        break
                assert [u[0] for u in counts] == list(
                    range((3, 4, 6)[lost], int(b) + 1)
                )
                path = list(zip(map(int, U[::2]), map(int, U[1::2]), strict=True))
                check = replay(H, S, path, closed, int(b), lost, s)
                if not lost:
                    assert int(b) == z[s]["joint"][closed][0]
                tests.append(
                    {
                        "lost": lost,
                        "closed": closed,
                        "bill": int(b) + s,
                        "attempts": counts,
                        "path": path,
                        "replay": check,
                    }
                )
        out.append({"mark": s, "exchange": cover(H), "tests": tests})
    assert not list(raw)
    return out
