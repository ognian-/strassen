"""Independent finite tests of the first-return observer note. No numerical logs."""

import argparse
import json
from collections import Counter
from functools import cache
from itertools import combinations
from math import comb, gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LABELS = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43)
LIMIT = 144


@cache
def divisors(n):
    return tuple(i for i in range(1, n + 1) if n % i == 0)


@cache
def mu(n):
    return 1 if n == 1 else -sum(mu(i) for i in divisors(n)[:-1])


@cache
def units(n):
    return tuple(i for i in range(n) if gcd(i, n) == 1)


def mirror(m, j):
    return min(j % m, -j % m)


def signed(m, p, q):
    c = Counter()
    for j, s in ((p * q, 1), (1, 1), (p, -1), (q, -1)):
        k = mirror(m, j)
        assert k
        c[k] += s
    return tuple(sorted((k, v) for k, v in c.items() if v))


def divmod_monic(f, g):
    a = list(f)
    h = len(g) - 1
    result = [0] * max(0, len(f) - h)
    for i in range(len(f) - h - 1, -1, -1):
        t = result[i] = a[i + h]
        if t:
            for j, x in enumerate(g):
                a[i + j] -= x * t
    return tuple(result), tuple(a[:h]) + (0,) * max(h - len(a), 0)


@cache
def cyclo(n):
    if n == 1:
        return (-1, 1)
    f = (1,) * n
    for d in divisors(n)[1:-1]:
        f, r = divmod_monic(f, cyclo(d))
        assert not any(r)
    assert len(f) == len(units(n)) + 1
    return f


def det(M):
    if not M:
        return 1
    return sum(
        (-1) ** i * col[0] * det([c[1:] for j, c in enumerate(M) if i != j])
        for i, col in enumerate(M)
    )


def total(m, n):
    # The norm of Phi_m in the small target field has the same absolute value.
    return abs(
        det(
            [
                divmod_monic((0,) * j + cyclo(m), cyclo(n))[1]
                for j in range(len(cyclo(n)) - 1)
            ]
        )
    )


@cache
def square(n):
    f = cyclo(n)
    out = [0] * (2 * len(f) - 1)
    support = [(i, v) for i, v in enumerate(f) if v]
    for i, a in support:
        for j, b in support:
            out[i - j + len(f) - 1] += a * b
    return tuple((j - len(f) + 1, v) for j, v in enumerate(out) if v)


def primitive(m, poly):
    # Inverse finite Fourier transform on primitive frequencies only, multiplied by m.
    a = [0] * m
    for j, v in poly:
        a[j % m] += v
    out = [0] * m
    for d in divisors(m):
        k = d * mu(m // d)
        if k:
            b = [k * sum(a[i::d]) for i in range(d)]
            out = [x + y for x, y in zip(out, b * (m // d), strict=True)]
    return tuple(out)


def stab(a):
    m = len(a)
    return tuple(
        j
        for j in units(m)
        if a[j] == a[1 % m] and all(a[i * j % m] == x for i, x in enumerate(a))
    )


def classes(a):
    return len(units(len(a))) // len(stab(a))


def good(m, n):
    return (
        m != n
        and total(m, n) == 1
        and classes(primitive(m, square(n))) == max(1, len(units(m)) // 2)
    )


def small(m):
    return 2 if m % 2 else (1 if m & (m - 1) else 3)


def menus():
    sets = {}
    counts = [0, 0]
    for m in range(1, LIMIT + 1):
        sensors = sets[m] = [n for n in range(1, 7) if good(m, n)]
        if m > 2:
            assert small(m) in sensors
            counts[int(m > 64)] += len(units(m))
        if m not in (1, 2, 3, 4, 6):
            assert 2 in sensors or 3 in sensors
        pick = 5 if m in (2, 3) or m % 6 == 0 else 6
        assert pick in sensors
        if m > 2:
            # theta derivative of the squared magnitude divided by i.
            assert any(primitive(m, [(i, x * i) for i, x in square(pick)]))
    choices, later = {}, {}
    for pair in combinations(range(1, 7), 2):
        bad = next((m for m, v in sets.items() if set(v).isdisjoint(pair)), 0)
        choices[str(pair)] = bad
        later[str(pair)] = next(
            (m for m, v in sets.items() if m >= 3 and set(v).isdisjoint(pair)), 0
        )
    assert counts[0] == 1258 and choices["(5, 6)"] == 0
    return {
        "addresses": counts,
        "first_miss": choices,
        "from_three": later,
        "histogram": dict(Counter("".join(map(str, x)) for x in sets.values())),
    }


def verify_old():
    groups = json.loads((ROOT / "artifacts/campaign56/layersignals.json").read_text())[
        "unit"
    ]
    targets = {p * q: (p, q) for p, q in combinations(LABELS[:5], 2)}
    assert len({len(units(n)) for n in targets}) == 10
    assert set(targets) == {row[0] for row in groups}
    ties = zeroes = comparisons = 0
    for m, number, partition, columns in groups:
        pred, observed = {}, {}
        one = primitive(m, [(0, 1)])
        for n, (p, q) in targets.items():
            if m != n:
                pred[n], observed[n] = signed(m, p, q), primitive(m, square(n))
        assert len(set(pred.values())) == number
        assert {n for c in partition for n in c} == set(pred)
        actual = {frozenset(c) for c in partition}
        for data in (pred, observed):
            assert actual == {
                frozenset(n for n, v in data.items() if v == c)
                for c in set(data.values())
            }
        assert (
            {n for n, _, test, _ in columns if test}
            == {n for n in pred if not pred[n]}
            == {n for n, v in observed.items() if v == one}
        )
        zeroes += sum(v == one for v in observed.values())
        ties += sum(comb(len(g), 2) for g in partition)
        comparisons += comb(len(columns), 2)
    assert (comparisons, ties, zeroes) == (360, 48, 13)
    return [comparisons, ties, zeroes]


def census():
    marks = sorted((p * q, p, q) for p, q in combinations(LABELS, 2))
    stats, surprises, lost, rows = Counter(), [], [], []
    for m in range(2, LIMIT + 1):
        one = primitive(m, [(0, 1)])
        predicted, actual = {}, {}
        for n, p, q in marks:
            if n == m:
                stats["self"] += 1
            elif n % m == 0:
                stats["excluded"] += 1
                assert m in (p, q)
                assert primitive(m, square(n)) != one
            else:
                predicted[n] = signed(m, p, q)
        for n, p, q in marks:
            if n not in predicted:
                continue
            v = actual[n] = primitive(m, square(n))
            assert (
                (v == one)
                == (not predicted[n])
                == (mirror(m, p) == 1 or mirror(m, q) == 1)
            )
            if v != one and classes(v) < max(1, len(units(m)) // 2):
                lost.append([m, n, classes(v), sorted({mirror(m, j) for j in stab(v)})])
        ct = Counter()
        ct["directed"] = len(predicted)
        ct["zeroes"] = sum(not r for r in predicted.values())
        for a, b in combinations(predicted, 2):
            s = predicted[a] == predicted[b]
            t = actual[a] == actual[b]
            if s:
                assert t
            if t and not s:
                surprises.append([m, a, b])
            ct["ties"] += t
            ct["predicted"] += s
            ct["comparisons"] += 1
        stats.update(ct)
        if ct["ties"] != ct["predicted"]:
            rows.append([m, ct["ties"], ct["predicted"]])
    return {
        "counts": dict(stats),
        "misses": len(surprises),
        "sources": rows,
        "examples": surprises[:10],
        "partial": len(lost),
        "partial_by_order": dict(Counter(x[0] for x in lost)),
        "partial_examples": lost[:12],
    }


def run():
    return {"old": verify_old(), "menus": menus(), "board": census()}


def replay(name, calculate):
    parser = argparse.ArgumentParser(description=f"Replay the {name} panel")
    parser.add_argument("--out", type=Path)
    opt = parser.parse_args()
    if not __debug__:
        parser.error("checks require assertions")
    output = (json.dumps(calculate(), sort_keys=True, indent=2) + "\n").encode()
    name += ".json"
    if opt.out:
        opt.out.mkdir(exist_ok=True, parents=True)
        (opt.out / name).write_bytes(output)
    elif output != (ROOT / "artifacts/campaign57_pilot" / name).read_bytes():
        raise SystemExit("different report")
    print("wrote" if opt.out else "matched", name)


if __name__ == "__main__":
    replay("niven", run)
