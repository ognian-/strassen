"""Conditional averages, exact degree thresholds, and editable wire ideals."""

import json
from collections import Counter, defaultdict
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter
from zlib import decompress

from ..campaign24 import ARCHIVE
from ..nine.matrix import build
from ..twentyfour import harmonics as old
from ..twentyfour import wires


def arguments():
    a = json.loads((ARCHIVE / "harmonics.json").read_text())
    lines = [str(len(a["menus"]))]
    for w, s in a["ranks"]:
        lines.extend([str(w), " ".join(map(str, decompress(bytes.fromhex(s))))])
    lines.extend(" ".join(map(str, row)) for row in a["menus"])
    return a, "\n".join(lines) + "\n"


def bits(v):
    while v:
        b = v & -v
        yield b.bit_length() - 1
        v -= b


def sub(m):
    whole = m
    while True:
        yield m
        if not m:
            break
        m = (m - 1) & whole


def price_terms(cells):
    demand = sum(v[0] for v in cells)
    capacity = sum(v[1] for v in cells)
    return ((demand + capacity - 1) // capacity, demand - 2 * capacity, demand, capacity)


def shadows(width):
    dom = 1 << width
    low = [sum(1 << j for j in sub(i)) for i in range(dom)]
    high = [sum(1 << j for j in range(dom) if j & i == i) for i in range(dom)]
    return low, high


def collapse(m, width=5):
    a = 1 << (width - 2)
    return sum(1 << j for j in {(x & (a - 1)) | (a if x & (3 * a) else 0) for x in bits(m)})


def expansion(m, high):
    # Union of principal ideals, adding one maximal element at a time.
    out = Counter()
    for i in bits(m):
        if high[i] & m != 1 << i:
            continue
        oldterms = list(out.items())
        out[i] += 1
        for x, y in oldterms:
            out[x & i] -= y
    return {x: v for x, v in out.items() if v}


def buildwire(a):
    cells = a["cells"]
    masks = sorted(m for m, k in wires.ideals(5))
    loc = {m: j for j, m in enumerate(masks)}
    low, high = shadows(5)
    inserts = [[loc[m | v] for m in masks] for v in low[1:]]
    clears = [[loc[m & ~v] for m in masks] for v in high[1:]]
    direct = []
    cost = Counter()
    examples = []
    principal = [price_terms([cells[i] for i in bits(v)])[1:] for v in low]
    for m in masks:
        r = price_terms([cells[i] for i in bits(m)])
        direct.append(r)
        terms = expansion(m, high)
        cost[len(terms), max(map(abs, terms.values()))] += 1
        if any(sum(principal[j][d] * v for j, v in terms.items()) != r[d + 1] for d in range(3)):
            raise ArithmeticError("union")
        if len(examples) < 2 or r[0] > 2:
            examples.append([m, sorted(terms.items()), r])
    if sorted([m, r[1]] for m, r in zip(masks, direct) if r[0] > 2) != a["extra"]:
        raise ArithmeticError("violations")
    aliased = [direct[loc[collapse(m)]] for m in masks]
    return (
        masks,
        inserts,
        clears,
        direct,
        aliased,
        dict(usage=[[*k, v] for k, v in sorted(cost.items())], samples=examples),
    )


def partition(values):
    codes = {}
    return [codes.setdefault(v, len(codes)) for v in values], len(codes)


def threshold(values, edges):
    # b(h)=sum_{all binary futures s} f(h after s).
    # Degree <=d moments and all b(h after I), |I|<=d, are invertible
    # triangular transforms of one another.
    avg = values.copy()
    for e in edges:
        avg = [x + avg[t] for x, t in zip(avg, e)]
    ids, n = partition(avg)
    levels = []
    progress = []
    before, _ = partition(values)
    for r in range(len(edges) + 1):
        levels.append(ids)
        merged, count = partition(zip(values, ids))
        witness = []
        seen = {}
        for y, k in enumerate(before):
            x = seen.setdefault(k, y)
            if merged[x] != merged[y]:
                a, b = x, y
                subset = []
                for h in range(r - 1, -1, -1):
                    j = next(i for i, t in enumerate(edges) if levels[h][t[a]] != levels[h][t[b]])
                    subset.append(j + 1)
                    a, b = edges[j][a], edges[j][b]
                if len(set(subset)) != r or avg[a] == avg[b]:
                    raise ArithmeticError("split")
                witness = [x, y, subset, avg[a], avg[b]]
                break
        progress.append([n, count, witness])
        nxt, size = partition((ids[i], *(ids[t[i]] for t in edges)) for i in range(len(ids)))
        if size == n:
            break
        ids, n = nxt, size
        before = merged
    current, _ = partition(values)
    true = 1
    while True:
        nxt, size = partition(
            (current[i], *(current[t[i]] for t in edges)) for i in range(len(current))
        )
        if size == len(set(current)):
            break
        true += 1
        current = nxt
    if count != size:
        raise ArithmeticError("future class")
    return [next(i for i, v in enumerate(progress) if v[1] == count), true - 1, progress]


def wires_panel():
    data = json.loads((ARCHIVE / "wires.json").read_text())
    a = data["replay"][0]
    masks, add, clear, direct, alias, union = buildwire(a)
    spectra = {}
    for i, (tag, values) in enumerate((("raw", direct), ("alias", alias))):
        spectra[tag] = [threshold([r[d] for r in values], add) for d in (0, 1)]
    # Identity or tied aliases can themselves be undisclosed.
    both = direct + alias
    arcs = [e + [v + len(masks) for v in e] for e in add]
    spectra["both"] = [threshold([r[d] for r in both], arcs) for d in (0, 1)]
    # Repeat the principal expansion and failed ideals for the entire old search.
    from ..twentyfour.wires import certify, x

    replay = list(certify(data["search"], x.menu()))
    if json.loads(json.dumps(replay)) != data["replay"]:
        raise ArithmeticError("flow")
    return dict(
        ideals=len(masks),
        violations=len(a["extra"]),
        flow=len(replay),
        union=union,
        spectra=spectra,
    )


def panel(a, raw):
    cases = defaultdict(list)
    state = []
    for line in raw.splitlines():
        j, d, k, n, classes, *r = map(int, line.split())
        row = [n, classes, r[:24], r[24:29], r[29:34]]
        if k != len(cases[j, d]):
            raise ArithmeticError("stage")
        cases[j, d].append(row)
    oldrecords = []
    totals = Counter()
    checks = 0
    tables = {}
    lookups = {(j, z): old.slots(menu, z) for j, menu in enumerate(a["menus"]) for z in (0, 1)}
    # Verify each old marked spectrum, including edited ranks and both aliases.
    for g, (width, blob) in enumerate(a["ranks"]):
        ranks = decompress(bytes.fromhex(blob))
        for d in (2, 3):
            tables[g, d] = old.tables(width, ranks, d)[0]
        for j in range(24):
            for z in range(2):
                for d in (2, 3):
                    index = lookups[j, z]
                    result = old.compare([tables[g, d][q] for q in index])
                    trial = a["readings"][g][2 * j + z][d - 2]
                    if json.loads(json.dumps(result)) != a["spectra"][trial]:
                        raise ArithmeticError("rank control")
                    oldrecords.append([g, j, z, d, trial, result["first"], result["smith"]])
                    checks += 1
    if (
        sum(
            1
            for g in a["profile"][1:]
            for j in range(24)
            if a["spectra"][a["readings"][g][2 * j][0]]["first"] == 4
        )
        != 1426
    ):
        raise ArithmeticError("quartic")
    for (j, d), series in sorted(cases.items()):
        thresholds = []
        for i, final in enumerate(series[-1][2]):
            k = next(k for k, r in enumerate(series) if r[2][i] == final)
            thresholds.append(k)
            totals[d, i % 2, k] += a["profile"].count(i // 2)
        for k, r in enumerate(series):
            # Replay a separating Fourier coefficient using literal zeta sums.
            for x, y, s, b, c in r[3:]:
                if x < 0:
                    continue

                def conditional(code, v):
                    f, m = divmod(code, 16384)
                    prefix = m | v
                    table = tables[f // 2, d]
                    indices = lookups[j, f % 2]
                    return (
                        sum(table[indices[prefix | i]] for i in sub(16383 ^ prefix))
                        << prefix.bit_count()
                    )

                if [conditional(x, s), conditional(y, s)] != [b, c]:
                    raise ArithmeticError("literal")
                if s.bit_count() != k or b == c:
                    raise ArithmeticError("coefficient")
        state.append(
            [
                j,
                d,
                next(k for k, r in enumerate(series) if r[1] == series[-1][1]),
                thresholds,
                series,
            ]
        )
    return dict(
        menus=state,
        counts=[[*k, v] for k, v in sorted(totals.items())],
        signed=oldrecords,
        control=a["reciprocal"],
    )


def run(times, inputs):
    t = perf_counter()
    a, args = arguments()
    with TemporaryDirectory(prefix="xxv-digits-") as tmp:
        raw = check_output([build(tmp, "harmonics", Path(__file__).parent)], input=args, text=True)
    times["refine"] = perf_counter() - t
    t = perf_counter()
    digits = panel(a, raw)
    times["verify"] = perf_counter() - t
    t = perf_counter()
    wire = wires_panel()
    times["ideal"] = perf_counter() - t
    return dict(digits=digits, wire=wire)
