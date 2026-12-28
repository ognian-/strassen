"""A second exposure of a degree-nine quadratic leader, then a simultaneous jump."""

from collections import Counter
from functools import cache
from itertools import chain, combinations, combinations_with_replacement
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fiftyfour.common import past

AXES = "abdelnprstuy"
GOALS = ["aaeeee", "aayy", "aarryyyy", "aall", "dduuuuuuuuyy", "bnn", "pps", "ppt"]
ORDERS = ("udynptsblera", "yudnptsblera")
V = "aeuuuuuyy"
SHIFT = {"a": -6, "e": -3, "d": -12, "u": 2, "y": 2, "r": -4}


def cost(w, bias=False, special=False):
    return sum(
        1000
        + (SHIFT.get(a, 0) if bias else 0)
        + (2000 if special and a in "pst" else 0)
        for a in w
    )


def order(key, bias=False, special=False):
    @cache
    def k(w):
        s = cost(w, bias, special)
        for c in key:
            s = 32 * s + w.count(c)
        return s

    return k


def check(S, k):
    """Necessary cancellation and accessibility in the fixed monomial order k."""
    pool = list(map(k, AXES))
    waiting = set(map(k, S))
    while True:
        products = Counter(a + b for a, b in combinations_with_replacement(pool, 2))
        spare = sorted(
            (x for x, t in products.items() for _ in range(t - 1)), reverse=True
        )
        if not waiting:
            break
        cap = spare[0] if spare else 0
        new = {x for x in waiting if x in products or x < cap}
        if not new:
            return False
        waiting.difference_update(new)
        pool.extend(new)
    needs = sorted({k(x) for x in (*S, *GOALS)} - products.keys(), reverse=True)
    return len(needs) <= len(spare) and all(j < i for i, j in zip(spare, needs))


def native():
    data = past(53, "degree")["obstructions"][0]
    assert "".join(data["letters"]) == AXES
    fields = list(chain.from_iterable(data["points"]))
    for cc, w, t in data["cones"]:
        fields.extend([*cc, w, *t])
    fields.append(V)
    with TemporaryDirectory() as d:
        path = Path(d) / "doubleface"
        check_call(
            [
                "cc",
                "-std=c17",
                "-O2",
                Path(__file__).with_name("_doubleface.c"),
                "-lm",
                "-o",
                path,
            ]
        )
        out = check_output(
            [path], text=True, input=" ".join(map(str, fields))
        ).splitlines()
    scan = {}
    for line in out[1:-2]:
        tag, w, n, *others = line.split()
        assert tag == "scan"
        scan[w] = int(n), others
    head, *X = out[-2].split()
    assert head == V and X == scan[V][1]
    matches = {w: int(m) for w, m in (q.split("=") for q in out[-1].split()[1:])}
    return int(out[0]), scan, matches


def target(X, orderkey, scan, matches, bias):
    O = order(orderkey)
    A = order(orderkey, bias)
    B = order(orderkey, bias, True)
    bound = max((A(w), w) for w, (n, _) in scan.items() if n >= 8 and O(w) < O(V))
    assert bound[0] < A(V)
    assert all(len(q) < 9 and not set(q) & set("pst") for q in X)
    high = cost(V, bias, True)
    low = max(cost(q, bias, True) for q in X)
    if bias:
        assert low < 6000 and high + 3000 > max(2 * low, 9000, high)
    potential = {w: m for w, m in matches.items() if B(w) > B(V) and A(w) < A(V)}
    rows = []
    for I in combinations(range(len(X)), 8):
        if not check([V, *(X[j] for j in I)], A):
            continue
        mask = sum(1 << j for j in I)
        candidates = [s for s, m in potential.items() if m & mask == mask]
        if bias:
            assert not candidates
        rows.append([mask, candidates])
    assert rows
    return {
        "high": high,
        "low": low,
        "next": bound[1],
        "options": len(potential),
        "large": sum(m.bit_count() >= 8 for m in potential.values()),
        "rows": rows,
    }


def run(times, inputs):
    n, scan, matches = native()
    X = scan[V][1]
    assert n == 2344 and len(X) == 11
    trials = []
    for key in ORDERS:
        k = order(key)
        local = {}
        for v, (d, Q) in scan.items():
            if 8 <= d <= 11:
                local[v] = sum(check((v, *q), k) for q in combinations(Q, 8))
        trials.append(
            {
                "key": key,
                "initial": local,
                "plain": target(X, key, scan, matches, False),
                "biased": target(X, key, scan, matches, True),
            }
        )
    return {
        "singles": n,
        "leaders": scan,
        "trials": trials,
        "shift": SHIFT,
        "masks": matches,
    }
