"""Signed returns on the historical chamber arrows and a split control."""

import hashlib
import json
from collections import Counter
from itertools import product
from pathlib import Path

PINS = {
    "theory230-inertial-weil.json": "f28a6fefaab61a84fde30759e4b37c3e2deecb2bcd5d1c58b655f1a5ade8366c",
    "theory231-hecke-receiver.json": "66c0474c73de1b97a8b9d956fb9a6f3fad1d3a22000be0d5bfd2de8d2040d40e",
    "theory232-parahoric-shadow.json": "e9178e8dacfb4e88e2d54f3d6c36ad379ab832d8337acf2f8e31f93560469435",
}
# First matrix in each fibre of FullToMinimalConvolution.quotient_map.
LIFTS = """1000010000100001 2000010000100002 0002001002001000 0001001002002000
0010200000020200 0100000210000010 1000001002000001 2000001002000002
0002020000201000 0001020000202000 0010000210000200 0100100000010010
0010100000010200 0100000120000010 0010000120000200 0100200000020010"""
QMAP = [
    *range(12),
    1,
    0,
    3,
    2,
    12,
    13,
    7,
    6,
    9,
    8,
    14,
    15,
    10,
    15,
    14,
    11,
    13,
    4,
    5,
    12,
]
S, T, H = 11, 6, 1
V = range(8)
Q = range(16)


def original():
    """Rebuild the order-32 group and the labelled action from the saved representatives."""
    reps = [tuple(map(int, row)) for row in LIFTS.split()]
    full = [
        reps[g] if QMAP.index(g) == i else tuple(-x % 3 for x in reps[g])
        for i, g in enumerate(QMAP)
    ]
    I = range(4)
    keys = {m: i for i, m in enumerate(full)}
    assert len(keys) == 32
    chambers = [(i, j) for i in I for j in I if i != j and i + j != 3]
    table, action = [], []
    for a in full:
        table.append(
            [
                keys[
                    tuple(
                        sum(a[4 * i + k] * b[4 * k + j] for k in I) % 3
                        for i, j in product(I, repeat=2)
                    )
                ]
                for b in full
            ]
        )
        p = [next(i for i in I if a[4 * i + j]) for j in I]
        action.append([chambers.index((p[i], p[j])) for i, j in chambers])
    G = [[QMAP[table[QMAP.index(g)][QMAP.index(k)]] for k in Q] for g in Q]
    P = [action[QMAP.index(g)] for g in Q]
    for i, row in enumerate(table):
        assert [QMAP[x] for x in row] == [G[QMAP[i]][j] for j in QMAP]
        assert action[i] == P[QMAP[i]]
    assert all(G[g][H] == G[H][g] for g in Q)
    assert G[T][T] == H and G[S][S] == 0
    return G, P, full, table, action


def historical(root):
    """Optional independent comparison to raw poly_complex files. No downloads."""
    files = []
    for name, pin in PINS.items():
        raw = (root / name).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == pin
        files.append(json.loads(raw))
    raw, minimal, shadow = files
    a = raw["LinkRestrictionWithNormalizerIsotropy"]["action_groupoid"]
    b = minimal["FullToMinimalConvolution"]
    c = shadow["MinimalActionGroupoid"]
    G, P, full, table, action = original()
    assert a["matrices"] == [list(m) for m in full]
    assert a["multiplication_table"] == table and a["apartment_permutations"] == action
    assert b["quotient_map"] == QMAP and b["quotient_group_table"] == G
    assert a["trace9_nonzero_smith"] == [1] * 36
    assert a["homology_kernel_indices"] == [i for i, g in enumerate(QMAP) if g == 0]
    assert a["kernel_H1_traces"] == sorted(
        a["all_H1_traces"][i] for i in a["kernel_indices"]
    )
    for i in a["kernel_indices"]:
        assert a["all_H1_traces"][i] == (81, 9)[QMAP[i]]
    assert c["arrows"] == len(P) * len(V) and c["orbits"] == [list(V)]
    assert c["stabilizers"] == {str(j): [g for g in Q if P[g][j] == j] for j in V}
    rows = shadow["FiniteSheafFunction"]["simple_trace_rows"]
    assert [r["inertia_values"] for r in rows] == [[1, sign] * 8 for sign in (1, -1)]
    corner = shadow["SphericalHeckeCorner"]
    assert corner["double_cosets"] == [[g, G[g][H]] for g in Q if g < G[g][H]]
    return list(PINS)


def quotient(G, P):
    """Effective multiplication, and extension by the independent two-element group."""
    lifts = [min(g, G[g][H]) for g in Q]
    classes = sorted(set(lifts))
    flatten = {g: classes.index(k) for g, k in enumerate(lifts)}
    bare = [[flatten[G[g][k]] for k in classes] for g in classes]
    split = [
        [G[lifts[G[g][k]]][(g != lifts[g]) ^ (k != lifts[k])] for k in Q] for g in Q
    ]
    return bare, [P[g] for g in classes], split


def section_rows(G, P, section):
    """One sign bit per actual arrow, indexed by source and acting element."""
    rows = []
    for i in V:
        row = []
        for g in Q:
            target = section[P[g][i]]
            a = G[g][section[i]]
            assert a in (target, G[target][H])
            row.append(int(a != target))
        rows.append(tuple(row))
    return rows


def transport(G, P):
    assert [g for g in Q if P[g] == list(V)] == [0, H]
    assert all(P[G[g][k]][i] == P[g][P[k][i]] for i, g, k in product(V, Q, Q))
    lifts = [[g for g in Q if P[g][0] == i] for i in V]
    assert all(len(t) == 2 for t in lifts)
    lifts[0] = [0]
    best, initial, seen = {}, None, set()
    counts = Counter()
    for section in product(*lifts):
        rows = section_rows(G, P, section)
        seen.add(tuple(rows))
        n = len(set(rows))
        counts[n] += 1
        distinct = sorted(set(rows))
        labels = [distinct.index(row) for row in rows]
        state = [[section[i] for i in V if labels[i] == r] for r in range(n)]
        for g, k in product(Q, repeat=2):
            for i in V:
                assert rows[i][G[g][k]] == rows[i][k] ^ rows[P[k][i]][g]
        if n not in best:
            for g in Q:
                assert len({(labels[i], labels[P[g][i]]) for i in V}) == n
            best[n] = {
                "chosen": section,
                "classes": labels,
                "lifts_by_class": state,
                "minus": [[g for g in Q if row[g]] for row in distinct],
            }
        if initial is None:
            initial = n
    assert len(seen) == 128
    return {
        "histogram": sorted(counts.items()),
        "initial": initial,
        "minimum": best[min(best)],
    }


def minimum_actions(G, P, extensions):
    """Classify the two-state sections, ordering the states from the initial chamber."""
    lifts = [[g for g in Q if P[g][0] == i] for i in V]
    lifts[0] = [0]
    forms = []
    for section in product(*lifts):
        rows = section_rows(G, P, section)
        if len(set(rows)) != 2:
            continue
        state = [int(row != rows[0]) for row in rows]
        actions = []
        for g in Q:
            images = {(state[i], (-1) ** rows[i][g] * (1 + state[P[g][i]])) for i in V}
            assert len(images) == 2
            actions.append(tuple(y for _, y in sorted(images)))
        # Signed permutations act on basis vectors by their signed target indices.
        for g, k in product(Q, repeat=2):
            assert actions[G[g][k]] == tuple(
                (1 if j > 0 else -1) * actions[g][abs(j) - 1] for j in actions[k]
            )
        commute = actions[G[S][T]] == actions[G[T][S]]
        if not commute:
            assert actions[G[S][T]] == tuple(-k for k in actions[G[T][S]])
        chars = [
            e
            for e in extensions
            if all(e[s] == state[i] for i, s in enumerate(section))
        ]
        assert len(chars) == int(commute)
        for e in chars:
            for i, g in product(V, Q):
                total = state[i] + e[g]
                assert state[P[g][i]] == total % 2 and rows[i][g] == (total // 2) % 2
        forms.append([section, state, actions[S], actions[T], commute])
    assert len({(s, t) for _, _, s, t, _ in forms}) == 12
    return forms


def extensions(G):
    """Enumerate all images of S,T,h in exponents of fourth roots."""
    steps = (S, T, H)
    roots = []
    for x, y, z in product(range(4), repeat=3):
        value = {0: 0}
        queue = [0]
        for g in queue:
            for a, r in zip(steps, (x, y, z), strict=True):
                b = G[g][a]
                if b not in value:
                    value[b] = (value[g] + r) % 4
                    queue.append(b)
        assert len(value) == 16
        if all(
            (value[i] + value[j] - value[G[i][j]]) % 4 == 0
            for i, j in product(Q, repeat=2)
        ):
            roots.append([value[g] for g in Q])
    characters = [v for v in roots if v[H] == 2]
    fields = []
    for p in (5, 7):
        imag = [x for x in range(1, p) if (x * x + 1) % p == 0]
        usable = 0
        for row in characters:
            if all(x % 2 == 0 for x in row):
                phi = [(-1) ** (x // 2) % p for x in row]
            elif imag:
                phi = [pow(imag[0], x, p) for x in row]
            else:
                continue
            assert phi[H] == p - 1
            assert all(
                phi[G[g][k]] == phi[g] * phi[k] % p for g, k in product(Q, repeat=2)
            )
            usable += 1
        fields.append([p, imag, usable])
    return {
        "total": len(roots),
        "negative": characters,
        "real": sum(all(x % 2 == 0 for x in row) for row in characters),
        "fields": fields,
    }


def relations(G, P, rows):
    """Signed identifications among arrows. A single term is an identification with zero."""
    n = len(G) * 8
    graph = [set() for _ in range(n + 1)]
    pairs = Counter()

    def link(x, y, sign):
        graph[x].add((y, sign))
        graph[y].add((x, sign))

    for a, b in product(range(n), repeat=2):
        g, i = divmod(a, 8)
        k, j = divmod(b, 8)
        x = 8 * G[g][k] + j if i == P[k][j] else n
        y = 8 * G[k][g] + i if j == P[g][i] else n
        sign = -1 if rows and rows[i][g] else 1
        pairs[(x != n) + (y != n)] += 1
        if x != n or y != n:
            link(x, y, sign)
    left = set(range(n + 1))
    comp = []
    while left:
        init = max(left)
        seen = {init: 1}
        bad = False
        todo = [init]
        for x in todo:
            for y, sign in graph[x]:
                if seen.setdefault(y, sign * seen[x]) != sign * seen[x]:
                    bad = True
                if y in left and y != init:
                    todo.append(y)
                    left.remove(y)
        left.remove(init)
        comp.append([len(seen) - (init == n), 1 if init == n else 2 if bad else 0])
    smith = Counter(value for _, value in comp if value != 1)
    return {
        "arrows": n,
        "orders": [pairs[i] for i in range(3)],
        "components": comp,
        "units": n - sum(smith.values()),
        "twos": smith[2],
        "free": smith[0],
    }


def cycle_readings():
    """Recover the old degree-one cycle action and compare it with character evaluations."""
    from ..lvii_pilot.gln.sp4 import Gallery

    gallery = Gallery(3)
    # Conjugation by diag(-1,1,1,-1) in the LVII apartment basis.
    sigma = []
    for i, (a, b, c, d) in enumerate(gallery.U):
        j = gallery.U.index((-a % 3, -b % 3, c, d))
        p, t, u, v = gallery.F.columns((a, b, c, d))
        cols = tuple(
            tuple(s * x * m % 3 for x, m in zip(w, (-1, 1, 1, -1), strict=True))
            for s, w in zip((-1, 1, 1, -1), (p, t, u, v), strict=True)
        )
        assert cols == gallery.F.columns(gallery.U[j])
        sigma.append(j)
    assert all(sigma[j] == i for i, j in enumerate(sigma))
    # Coefficient by opposite chamber at one explicitly moved apartment.
    i = gallery.U.index((1, 0, 0, 0))
    j = sigma[i]
    assert i != j
    assert gallery.rows[gallery.opp[j]].get(i, 0) == 0
    assert gallery.rows[gallery.opp[j]][sigma[i]] == 1
    fixed = sum(i == j for i, j in enumerate(sigma))
    moving = (len(sigma) - fixed) // 2
    assert (fixed, moving) == (9, 36)
    fees = []
    for k in range(1, 8):
        m = 2**k
        counts = Counter()
        for x, y in product(range(m), repeat=2):
            a, b = (x + y) % m, (x - y) % m
            c, d = (81 * x + fixed * y) % m, (fixed * x + 81 * y) % m
            for key, pair in enumerate(((a, b), (a, c), (c, d), (a, y), (a, a))):
                counts[key] += int(pair == (0, 0))
        assert [counts[i] for i in range(5)] == [2, min(m, 8), min(m, 16), 1, m]
        fees.append([k, *[counts[i] for i in range(5)]])
    return {"fixed": fixed, "swaps": moving, "apartments": [i, j], "kernel_sizes": fees}


def middle(G, P, section, exps):
    """Match the two intermediate labels or change one only."""
    rows = section_rows(G, P, section)
    for row in exps:
        for i, g in product(V, Q):
            q = row[section[i]] + row[g] - row[section[P[g][i]]]
            assert q % 4 == 2 * rows[i][g]
    changes = 0
    for i, g, k in product(V, Q, Q):
        j = P[k][i]
        l = P[g][j]
        a = rows[i][k]
        b = rows[j][g]
        c = rows[i][G[g][k]]
        assert a ^ b == c
        # A local sign at 0, first perturb both labels at the join, then only one.
        assert (a ^ (j == 0)) ^ (b ^ (j == 0)) == c
        changes += int((a ^ (j == 0)) ^ b != c)
        if l == i:
            assert G[g][k] == c
    return changes


def panel(G, P):
    paths = transport(G, P)
    choose = paths["minimum"]["chosen"]
    ext = extensions(G)
    mismatch = middle(G, P, choose, ext["negative"])
    assert mismatch == 256
    rows = section_rows(G, P, choose)
    ordinary = relations(G, P, None)
    twisted = relations(G, P, rows)
    assert (ordinary["units"], ordinary["free"]) == (126, 2)
    assert (twisted["units"], twisted["twos"]) == (126, 2)
    return {
        "ordinary": ordinary,
        "twisted": twisted,
        "transport": paths,
        "extensions": ext,
        "one_sided_changes": mismatch,
        "squares": [G[x][x] for x in (S, T, G[S][T])],
    }


def run(times, inputs):
    G, P, *_ = original()
    bare, action, split = quotient(G, P)
    old = panel(G, P)
    control = panel(split, P)
    assert (
        old["ordinary"] == control["ordinary"] and old["twisted"] == control["twisted"]
    )
    old["actions"] = minimum_actions(G, P, old["extensions"]["negative"])
    folded = relations(bare, action, None)
    assert folded["units"] == 63 and folded["free"] == 1
    return {
        "sources": PINS,
        "historical": old,
        "split": control,
        "bare": folded,
        "cycles": cycle_readings(),
    }


if __name__ == "__main__":
    import sys

    print(historical(Path(sys.argv[1])))
