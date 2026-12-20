"""One universal four-position ordered reading and the price of moving it."""

from collections import Counter
from itertools import permutations, product
from math import factorial
from time import perf_counter

from ..twentyfive import chiral as old
from ..twentyfive import representations as jones
from .common import XXIV, get


def row(D, word, pos):
    W = old.matrices(3, D)
    items = [W[i] for i in word]
    if pos >= 0:
        items.insert(pos, D)
    v = items[0]
    for x in items[1:]:
        v = old.bracket(3, v, x)
    return v


def orbit(D, k, pos):
    data = []
    for w in product(range(k), repeat=k):
        if tuple(dict.fromkeys(w)) != tuple(range(len(set(w)))):
            continue
        totals = [[0] * 9 for side in range(2)]
        for p, s in zip(old.pascal.ORDERS, old.pascal.SIGNS):
            block = row(D, [p[i] for i in w], pos)
            totals[s == -1] = [v + t for v, t in zip(totals[s == -1], block)]
        diff = [x - y for x, y in zip(*totals)]
        if k < 4 or len(set(w)) < 3:
            assert not any(diff)
        data.append([w, diff, totals[0][2], totals[1][2]])
    return data


def totals(D, pos, m):
    rows = actual(D, m, pos)
    return [sum(t for t, s in zip(rows, old.pascal.SIGNS) if s == z) for z in (1, -1)]


def literal(D, pos, m):
    y = [0, 0]
    which = dict(zip(old.pascal.ORDERS, old.pascal.SIGNS))
    for w in old.pascal.words((m,) * 4):
        t = which[tuple(dict.fromkeys(w))] == -1
        y[t] += row(D, w[:4], pos)[2]
    return y


def sweep(D):
    controls = []
    for k in (1, 2, 3):
        for pos in range(-1, k + 1):
            v = orbit(D, k, pos)
            assert all(not any(x[1]) for x in v)
            controls.append([k, pos, len(v)])
    positions = []
    for pos in range(-1, 5):
        result = orbit(D, 4, pos)
        c = [sum(h[2] for w, h, a, b in result if len(set(w)) == j) for j in (3, 4)]
        cases = []
        for m in (1, 2, 3, 7):
            a, b = totals(D, pos, m)
            x = factorial(4 * m - 4) // factorial(m - 1) ** 4
            assert m * (a - b) == x * (c[0] * (m - 1) + c[1] * m)
            if m <= 2:
                assert literal(D, pos, m) == [a, b]
            cases.append([m, a, b])
        positions.append(dict(pos=pos, coefficients=c, prefix=result, cases=cases))
    complete = []
    for m in range(1, 7):
        values = [old.difference(3, D, m, t)[2] for t in range(4 * m + 1)]
        if D == old.SIGNED:
            assert values[0] == old.signed_gap(m)
        complete.append([m, values])
    return dict(D=D, controls=controls, positions=positions, full=complete)


def actual(D, m, pos):
    # Raw scalar per order, including all words in that class.
    x = []
    for order in old.pascal.ORDERS:
        total = 0
        for w in product(range(4), repeat=4):
            k = len(set(w))
            if tuple(dict.fromkeys(w)) != tuple(range(k)) or max(w.count(i) for i in range(4)) > m:
                continue
            den = factorial(4 - k)
            for i in range(4):
                den *= factorial(m - w.count(i))
            count, rem = divmod(factorial(4 * m - 4), den)
            assert rem == 0
            total += count * row(D, [order[i] for i in w], pos)[2]
        x.append(total)
    return x


def recover(m, prior, cases):
    R = actual(old.D, m, 2)
    a, b = [sum(t for t, s in zip(R, old.pascal.SIGNS) if s == z) for z in (1, -1)]
    h = factorial(4 * m - 4) // factorial(m - 1) ** 4
    assert (a - b) * m == -2 * (7 * m - 8) * h
    cells = prior["bridge"][0]["cells"]
    pairs = old.probes.scalar_rows((m,) * 4)[2]
    system = [pairs[g][i] for g, i in cells] + [R]
    pivots = old.pascal.reduction(system)
    widths = []
    for values in cases:
        scores = [sum(x * y for x, y in zip(v, values)) for v in system]
        assert old.pascal.recover(pivots, scores) == values
        widths.append(abs(scores[-1]).bit_length() + 1)
    return dict(m=m, R=R, totals=[a, b], bits=widths)


def coupled(basis, prior):
    controls = prior["panels"][1]
    result = []
    for z in basis:
        a, b = z["totals"]
        for scale in old.AMPLITUDES:
            choices = []
            for kind in ("adaptive", "fixed"):
                good = controls["trials"][0]
                paths = good["adaptive"]["paths"] if kind == "adaptive" else [good["fixed"]] * 30
                queries = {}
                seen = set()
                stats = []
                for (S, e), path in zip(
                    product(old.old.states(6, 2), range(2)), paths, strict=True
                ):
                    prefix = ()
                    touched = bits = lab = mark = reset = 0
                    for mask, fresh, flag in path:
                        assert queries.setdefault(prefix, (mask, fresh, flag)) == (
                            mask,
                            fresh,
                            flag,
                        )
                        if fresh:
                            touched = 0
                        assert not mask & touched
                        touched |= mask
                        value = old.OBS[(S & touched).bit_count()] + flag * scale * (a, b)[e]
                        prefix += (value,)
                        bits += 1 + abs(value).bit_length()
                        lab += mask.bit_count() + 5 * flag
                        mark += flag
                        reset += fresh
                    assert prefix not in seen and mark == 1 and reset <= 1
                    seen.add(prefix)
                    stats.append((lab, bits, len(path)))
                choices.append(list(map(max, zip(*stats))))
            assert [v[0] for v in choices] == [11, 13]
            result.append([z["m"], scale, choices])
    return result


def braid():
    words = [(1, 2, -1, -2), (2, -2, -1, -2, 1, 2), (1, -2, -1, -1, 1, 2), (1, 2), (2, 1)]
    labels = {1: 0, 2: 1, -1: 2, -2: 3}
    out = []
    for D in (old.SIGNED, old.D):
        for w in words:
            reduced = []
            for a in w:
                if reduced and reduced[-1] == -a:
                    reduced.pop()
                else:
                    reduced.append(a)

            def vals(q):
                v = [labels[h] for h in q]
                return [row(D, v, p)[2] for p in range(-1, len(v) + 1)]

            out.append(dict(D=D, word=w, reduced=reduced, readings=vals(w), control=vals(reduced)))
    return out


def parity_probes():
    tests = []
    for D in (old.SIGNED, old.D):
        for a, b in permutations(range(4), 2):
            for pos in range(-1, 9):
                f = [row(D, [b if w >> i & 1 else a for i in range(8)], pos)[2] for w in range(256)]
                even, odd = [
                    sum(x for i, x in enumerate(f) if i.bit_count() % 2 == s) for s in (0, 1)
                ]
                if pos < 0:
                    assert even == odd
                tests.append((D[0], a, b, pos, f, even, odd))
    return tests


def reset(readings, prior):
    base = prior["panels"][1]["trials"][0]
    answer = []
    for paths in (base["adaptive"]["paths"], [base["fixed"]] * 30):
        used = {}
        seen = set()
        stats = []
        for i, s in enumerate(old.old.states(6, 2)):
            for value in readings:
                # The phase tree did not see its held value until the
                # marked question. Route all later steps as in phase 0.
                prefix = ()
                T = labels = bits = 0
                for mask, fresh, flag in paths[2 * i]:
                    act = (mask, fresh, flag)
                    assert used.setdefault(prefix, act) == act
                    if fresh:
                        T = 0
                    assert not T & mask
                    T |= mask
                    labels += mask.bit_count() + 9 * flag
                    x = old.OBS[(s & T).bit_count()] + value * flag
                    bits += 1 + abs(x).bit_length()
                    prefix += (x,)
                assert prefix not in seen
                seen.add(prefix)
                stats.append([labels, bits, len(prefix)])
        assert len(seen) == 60
        answer.append(list(map(max, zip(*stats))))
    assert [z[0] for z in answer] == [15, 17]
    return answer


def conflict(info, weights, probes, prior):
    charges = Counter(dict(zip(jones.LETTERS, weights)))
    outcome = {}
    for e in (0, 1):
        inputs = [
            Counter(i for i in range(256) if i.bit_count() % 2 == s) + charges + Counter({32: e})
            for s in (0, 1)
        ]
        for law in (2, 3):
            u, v, z = [jones.optimize(info, law, t) for t in (*inputs, inputs[0] + inputs[1])]
            gap = z[0] - u[0] - v[0]
            assert bool(gap) == bool(e)
            outcome[f"{law}/{e}"] = [u, v, z, gap]
    tests = []
    for sign, a, b, pos, f, u, v in probes:
        offset = sum(f[i % 256] * z for i, z in charges.items())
        readings = [offset + x + e * f[32] for e in (0, 1) for x in (u, v)]
        width = max(1 + abs(r).bit_length() for r in readings)
        tests.append([sign, a, b, pos, readings, width])
    calls = [x for x in tests if x[4][0] != x[4][1]]
    exact = [x for x in calls if len(set(x[4])) == 4]
    best = min(exact, key=lambda x: x[-1])
    assert len({x + t for x in best[4] for t in old.OBS}) == 12
    return dict(
        size=sum(weights) + 128,
        weights=weights,
        outcome=outcome,
        phase=len(calls),
        exact=len(exact),
        best=best,
        panel=reset(best[4], prior),
        tests=tests,
    )


def run(times, inputs):
    begin = perf_counter()
    before = get("chiral")
    cert = old.universal(before["bridge"][0]["cells"])
    assert cert == before["newton"] and min(cert) >= 0
    controls = before["panels"][1]["trials"]
    for row0 in controls:
        alpha = row0["alpha"]
        assert old.audit(row0["adaptive"]["paths"], alpha, 1)["peak"] == 7
        assert old.audit([row0["fixed"]] * 30, alpha, 1)["peak"] == row0["bill"]["peak"]
    assert controls[0]["bill"]["peak"] == 9
    times["controls"] = perf_counter() - begin
    begin = perf_counter()
    tests = [sweep(D) for D in (old.SIGNED, old.D)]
    cases = [x["delta"] for x in get("pascal")["controls"]]
    basis = [recover(m, before, cases) for m in (1, 2, 3, 4)]
    panels = coupled(basis, before)
    times["currents"] = perf_counter() - begin
    begin = perf_counter()
    probes = parity_probes()
    prev = get("representations")
    letter = get("common_order", XXIV)["compact"]["extra"]
    info = jones.batch([jones.row(i) for i in range(256)] + [letter])
    records = [
        conflict(info, w, probes, before)
        for w in (prev["trials"][-1][1], [3, 92, 24, 0, 36, 16, 0, 94, 34, 4])
    ]
    assert records[0]["outcome"] == prev["trials"][-1][2]
    times["orders"] = perf_counter() - begin
    return dict(scans=tests, bridge=basis, panels=panels, braid=braid(), orders=records)
