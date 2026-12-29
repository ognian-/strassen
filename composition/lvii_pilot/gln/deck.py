"""Integral cycle readings on the historical Sp4 deck and two different towers."""

import hashlib
import json
from collections import Counter
from itertools import combinations, product

PINS = {
    "theory236-dynamics.json": "d606ec8e65ce4d19b5e86ca4f1b2b65699a16b65c7fc77a673f4fdb3a7b7e2a2",
    "theory237-mathematics.json": "9da47e973cfcf3324dad80c34e512523d28d25428ddd7799b657b000be1f93e8",
}
PAIRS = list(combinations(range(4), 2))
O = (0,) * 4


def add(x, y):
    return tuple((a + b) % 3 for a, b in zip(x, y, strict=True))


def step(x, i):
    v = list(x)
    v[abs(i) - 1] += 1 if i > 0 else -1
    v[abs(i) - 1] %= 3
    return tuple(v)


def path(v):
    return tuple(j + 1 for j, t in enumerate(v) for _ in range(t))


def reverse(word):
    return tuple(-i for i in reversed(word))


def walk(word, start=O):
    v = start
    f = Counter()
    for i in word:
        w = step(v, i)
        f[(v if i > 0 else w, abs(i))] += 1 if i > 0 else -1
        v = w
    assert start == v
    return {t: a for t, a in f.items() if a}


def observables(f):
    count = Counter()
    area = Counter()
    for (v, i), a in f.items():
        count[i - 1] += a
        for j in range(i - 1):
            area[j, i - 1] += a * v[j]
    assert all(v % 3 == 0 for v in count.values())
    return tuple(count[i] // 3 for i in range(4)), tuple(area[p] % 3 for p in PAIRS)


def trees():
    out = {}
    for v in product(range(3), repeat=4):
        for i in range(1, 5):
            w = step(v, i)
            g = path(v) + (i,) + reverse(path(w))
            f = walk(g)
            if f:
                out[v, i] = g
    for v, g in out.items():
        assert {k: t for k, t in walk(g).items() if k in out} == {v: 1}
    return out


def smith(rows):
    """Sparse integral diagonalization using unit row/column elimination only."""
    base = []
    while rows:
        pivot = next(
            ((j, k) for j, d in enumerate(rows) for k, v in d.items() if abs(v) == 1),
            None,
        )
        if pivot is None:
            assert all(t % 3 == 0 for v in rows for t in v.values())
            rows = [{k: t // 3 for k, t in v.items()} for v in rows]
            return base + [3 * z for z in smith(rows)]
        i, k = pivot
        row = rows.pop(i)
        pivot_sign = row[k]
        for d in rows:
            c = d.get(k, 0) * pivot_sign
            if c:
                for j, v in row.items():
                    d[j] = d.get(j, 0) - v * c
                    if not d[j]:
                        del d[j]
        rows = [v for v in rows if v]
        base.append(1)
    return base


def lattice():
    basis = trees()
    assert len(basis) == 244
    index = {v: i for i, v in enumerate(basis)}
    rel = []
    translated = 0
    for v, g in basis.items():
        f = walk(g)
        expected = observables(f)
        for t in product(range(3), repeat=4):
            w = {(add(x, t), i): a for (x, i), a in f.items()}
            assert observables(w) == expected
            translated += 1
            if sum(t) == 1:
                r = Counter({index[e]: a for e, a in w.items() if e in index})
                r[index[v]] -= 1
                rel.append({i: a for i, a in r.items() if a})
    assert len(rel) == 976
    S = Counter(smith([r for r in rel if r]))
    assert S == {1: 234, 3: 6}
    return {
        "cycles": len(basis),
        "translations": translated,
        "relation_smith": [[a, b] for a, b in sorted(S.items())],
        "free": len(basis) - sum(S.values()),
    }


def high(w, h=1, mixed=False):
    """Multiply the actual 4x4 elementary matrices, retaining two significant digits.

    For equal characteristic the coefficients are pairs in consecutive degrees h,h+1.
    Cross products exceed the truncation except in degree 1, where h+h=h+1.
    """
    t = 3**h
    modulus = t * 9
    M = [[0] * 4 for _ in range(4)]
    for i in w:
        a, j = (1 if i > 0 else -1), abs(i)
        entries = [
            (),
            ((0, 1, 1), (2, 3, -1)),
            ((0, 2, 1), (1, 3, 1)),
            ((0, 3, 1),),
            ((1, 2, 1),),
        ][j]
        old = [row.copy() for row in M]
        for r, c, d in entries:
            for k in range(4):
                if mixed:
                    M[k][c] = (
                        M[k][c] + a * d * t * (old[k][r] + int(k == r))
                    ) % modulus
                else:
                    # An entry x+3y encodes x T^h + y T^(h+1) over F3.
                    v = M[k][c]
                    M[k][c] = (v % 3 + a * d * int(k == r)) % 3 + 3 * (
                        (v // 3 + a * d * old[k][r] * int(h == 1)) % 3
                    )
    v = [M[r][c] for r, c in ((0, 1), (0, 2), (0, 3), (1, 2))]
    den = 3 * t if mixed else 3
    assert not any(a % den for row in M for a in row)
    assert M[1][3] == M[0][2] and (M[2][3] + M[0][1]) % (3 * den) == 0
    return tuple(z // den for z in v)


def read(word, h, mixed):
    wind, ar = observables(walk(word))
    v = (0, ar[2], 2 * ar[0] % 3, 0) if h == 1 else O
    return add(v, wind) if mixed else v


def generators():
    C = [(i,) * 3 for i in range(1, 5)]
    E = [(i + 1, j + 1, -1 - i, -1 - j) for i, j in PAIRS]
    return C + E


def checks():
    counts = []
    W = generators() + list(trees().values())
    for h, mixed in product((1, 2, 3), (False, True)):
        v = [high(w, h, mixed) for w in W]
        assert v == [read(w, h, mixed) for w in W]
        counts.append([h, mixed, len(v), v[:10]])
    base = [(read(w, 1, False), read(w, 1, True)) for w in generators()]
    answers = Counter()
    for z in product(range(3), repeat=10):
        first = (0, z[6], 2 * z[4] % 3, 0)
        second = add(first, z[:4])
        answers[first, second] += 1
    assert len(answers) == 729 and set(answers.values()) == {81}
    return {
        "basis_images": base,
        "towers": counts,
        "joint_cardinality": len(answers),
        "hidden_per_answer": 81,
    }


def old_panel(root):
    for name, pin in PINS.items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == pin
    a, b = [json.loads((root / name).read_bytes()) for name in PINS]
    z = a["SecondCongruenceLift"]
    assert z["source_order"] == 27**4 and z["target_order"] == 9**4
    L = b["CongruenceActionChain"]
    assert L["H1_dimension"] == len(trees()) == 244
    assert L["vertices"] == z["kernel_order"] == L["deck_translations_checked"] == 81
    assert L["oriented_edges"] == 324 and L["bouquet_quotient"]["loops"] == 4
    return list(PINS)


def run():
    return {"legacy": PINS, "lattice": lattice(), "responses": checks()}
