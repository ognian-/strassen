"""LXIV. Exact exclusions and installations for one missing cone."""

import json
from functools import cache
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path

from ..sixtytwo.quartic import cone_rank, triples
from ._write import emit
from .quartic import FIXED

ALL = [(i, j, t) for i, j in combinations(range(8), 2) for t in range(4)]
# Each witness names two auxiliary edges with phases, a free word and a scale.
# The same recipe works at several phases, with a different actual input.
SEEDS = {
    ((1, 2, 3), 6): (
        "040573:1:1 241252:387:1 121340:15:1 341362:361:1 250351:891:1 "
        "242252:387:1 342372:361:1 343372:361:1 340361:361:1 243270:387:1 "
        "263363:892:1 273370:893:1 260360:892:1 270370:893:1 262360:892:1 "
        "240272:387:1 251351:891:1 250350:891:1 260362:892:1 271373:893:1 "
        "272373:893:1 261362:892:1 262362:892:1 270372:893:1 272370:893:1 "
        "273371:893:1 261361:892:1 271372:893:1 272372:893:1 263360:892:1 "
        "270371:893:1 260361:892:1 261363:892:1 262363:892:1 263361:892:1 "
        "271371:893:1 252353:891:1 251353:891:1 253351:891:1 250352:891:1 "
        "253353:891:1 252350:891:1 252352:891:1 251352:891:1 253350:891:1 "
        "273373:893:1 "
    ),
    ((1, 2, 3), 9): (
        "152370:20:1 053072:625:1 062063:626:1 060251:990:1 172251:891:1 "
        "163471:725:1 151171:721:1 072170:726:1 160370:725:1 152172:721:1 "
        "151162:720:1 171362:725:1 070173:726:1 150160:720:1 050343:397:1 "
        "050341:397:1 050242:397:1 150240:397:1 "
    ),
    ((1, 2, 3), 10): (
        "063340:1092:1 070340:1094:1 150231:388:1 071233:359:1 061240:1092:1 "
        "062343:1092:1 172232:360:1 072340:1094:1 173343:1094:1 160340:1092:1 "
        "171240:1094:1 150232:388:1 "
    ),
    ((1,), 5): (
        "052240:357:1 171341:1094:1 162241:1092:1 172341:1094:1 163341:1092:1 "
        "161341:1092:1 173241:1094:1 160341:1092:1 170341:1094:1 "
    ),
    ((1,), 4): ("153232:640:1 152232:640:1 173342:644:1 151241:362:1 "),
    ((1,), 8): ("151240:362:1 "),
    ((1, 2, 3), 7): ("153251:942:1 "),
    ((1,), 0): ("152451:907:1 153451:907:1 151451:907:1 "),
    ((1,), 1): ("151453:1017:1 152450:1017:1 153452:1017:1 "),
    ((2,), 5): (
        "163242:1092:1 052240:357:1 171341:1094:1 162241:1092:1 172341:1094:1 "
        "161342:1092:1 173342:1094:1 160341:1092:1 170341:1094:1 "
    ),
    ((2,), 4): ("151233:640:1 152232:640:1 152252:362:1 "),
    ((2,), 8): ("152240:362:1 "),
    ((2,), 0): ("153451:907:1 151450:907:1 "),
    ((2,), 1): ("152452:1017:1 151453:1017:1 152450:1017:1 "),
    ((2,), 2): ("153450:891:1 "),
    ((3,), 5): (
        "163242:1092:1 052240:357:1 161342:1092:1 160342:1092:1 162342:1092:1 "
        "173342:1094:1 171342:1094:1 172342:1094:1 170342:1094:1 "
    ),
    ((3,), 4): ("153232:640:1 152232:640:1 162341:644:1 153253:362:1 "),
    ((3,), 8): ("153240:362:1 "),
    ((3,), 0): ("153451:907:1 151453:907:1 152452:907:1 "),
    ((3,), 1): ("153453:1017:1 151451:1017:1 "),
    ((3,), 2): ("152453:894:1 "),
}


def signature(graph):
    adj = [[] for _ in range(8)]
    for i, j in graph:
        adj[i].append(j)
        adj[j].append(i)
    return tuple(
        sorted(tuple(sorted((len(adj[j]), v.count(j)) for j in v)) for v in adj)
    )


def twelve():
    path = Path(__file__).resolve().parents[2] / "artifacts/campaign63/quartic.json"
    codes = json.loads(path.read_text())["lists"]["11"]["cases"]
    graphs = [
        tuple(zip(map(int, w[::2]), map(int, w[1::2]), strict=True)) for w in codes
    ]
    allowed = {signature(g) for g in graphs}
    tried = 0
    for g in graphs:
        for edge in combinations(range(8), 2):
            h = (*g, edge)
            tried += 1
            assert not all(signature(h[:t] + h[t + 1 :]) in allowed for t in range(11))
    return len(graphs), len(allowed), tried


def insert(pivots, edge):
    i, j, t = edge
    a, b = pow(4, t + 1, 17), pow(4, 2 * t + 1, 17)
    for h, k, m in triples(i, j):
        row = {h: 1, k: a, m: b}
        reduced = {}
        while row:
            l = min(row)
            v = row.pop(l)
            if l not in pivots:
                reduced[l] = v
                continue
            for r, c in pivots[l]:
                z = (row.get(r, 0) - v * c) % 17
                if z:
                    row[r] = z
                else:
                    row.pop(r, None)
        if reduced:
            key = min(reduced)
            scale = pow(reduced.pop(key), -1, 17)
            pivots[key] = [(j, x * scale % 17) for j, x in reduced.items()]


@cache
def closest(residue):
    return min(
        (a * a + b * b, a, b)
        for a, b in product(range(-4, 5), repeat=2)
        if (a + 4 * b) % 17 == residue
    )[1:]


def revive(pivots, seed):
    s, key, scale = seed.split(":")
    data = list(map(int, s))
    extra = tuple(data[:3]), tuple(data[3:])
    matrix = pivots.copy()
    for e in extra:
        insert(matrix, e)
    assert int(key) not in matrix
    v = {int(key): int(scale)}
    for h in sorted(matrix, reverse=True):
        x = -sum(a * v.get(j, 0) for j, a in matrix[h]) % 17
        if x:
            v[h] = x
    return {j: closest(x) for j, x in v.items()}, extra


def rotate(z, power):
    x, y = z
    return [(x, y), (-y, x), (-x, -y), (y, -x)][power % 4]


def invisible(vector, e):
    i, j, t = e
    for h, k, m in triples(i, j):
        if h not in vector and k not in vector and m not in vector:
            continue
        x, y = vector.get(h, (0, 0))
        a, b = rotate(vector.get(k, (0, 0)), t + 1)
        c, d = rotate(vector.get(m, (0, 0)), 2 * t + 1)
        if x + a + c or y + b + d:
            return False
    return True


def exclusion(phase):
    pool = set(combinations_with_replacement(ALL, 2))
    table = []
    base = [*FIXED, (1, 4, phase)]
    for (phases, loss), seeds in SEEDS.items():
        if phase not in phases:
            continue
        keep = base[:loss] + base[loss + 1 :]
        pivots = {}
        for e in keep:
            insert(pivots, e)
        sizes = []
        for seed in seeds.split():
            v, aux = revive(pivots, seed)
            assert v
            missed = {e for e in ALL if invisible(v, e)}
            assert all(e in missed for e in (*keep, *aux))
            pool = {p for p in pool if not (p[0] in missed and p[1] in missed)}
            sizes.append((len(v), len(missed)))
        table.append([loss, len(pool), sizes])
    return {"remaining": sorted(pool), "steps": table}


def run():
    pairs = [[(1, 5, 2), (4, 5, 2)], [(1, 5, 1), (4, 5, 1)]]
    phases = []
    for phase in (1, 2, 3):
        result = exclusion(phase)
        assert result["remaining"] == ([tuple(pairs[phase - 1])] if phase <= 2 else [])
        extras = pairs[0] + [(0, 5, 1)] if phase == 3 else pairs[phase - 1]
        menu = [*FIXED, (1, 4, phase), *extras]
        result["positive"] = [
            cone_rank(menu[:i] + menu[i + 1 :]) for i in range(len(menu))
        ]
        assert min(result["positive"]) == 1107
        phases.append(result)
    # A single pair for phase 1 plus one further cone works at all three gains.
    common = []
    for phase in (1, 2, 3):
        menu = [*FIXED, (1, 4, phase), *pairs[0], (0, 5, 1)]
        common.append([cone_rank(menu[:i] + menu[i + 1 :]) for i in range(len(menu))])
    assert min(min(row) for row in common) == 1107
    return {"twelve": twelve(), "phases": phases, "common": common}


if __name__ == "__main__":
    emit(run)
