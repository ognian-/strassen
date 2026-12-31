"""What must a directory for the incoming phase know before hearing the client?"""

from ..fiftyeight.previewphase import reset_prefix
from ..fiftyseven.pending import Chart, G, L, liv
from ..fortyseven.common import past


def physical(m, mixed, client):
    chart = Chart(m, mixed)
    if mixed:
        chart.widths = (1, 2)
    a, b, control = client["reset"]
    a, b = tuple(a), tuple(b)

    def path(right):
        return [reset_prefix(chart, a, right, z) for z in range(2)]

    result = {"bits": path(b), "good": client["last"]["gain_phases"]}
    assert list(map(len, result["bits"])) == list(map(len, control))
    if mixed:
        result.update(short=path(b[:-1]), high=path(b + (255,)))
        assert all(
            len(x) + 10 == len(y)
            for x, y in zip(result["bits"], result["high"], strict=True)
        )
        for first in (b[-1], 255):
            for q in range(1, 10):
                assert (
                    min(len(liv.word(q, True, (first, 255), j)) for j in range(10))
                    == 19
                )
    return result


def choices(table, n, budget, reset, fee, *, extra=False, cross=False):
    """Shortest bodies at each reset and number of pairs touching the strip."""
    data = table["high" if extra else "bits"]
    cut = table.get("bits" if extra else "short")
    for z, bits in enumerate(data):
        for j in range(min(n // 2, budget - z) + 1):
            t = len(bits) + 10 * n - j
            yield z, j, 0, t, 2 * t + reset * z + fee * j
        if cross:
            for j in range(1, min((n + 1) // 2, budget - z) + 1):
                t = len(cut[z]) + 10 * (n + 1) - j
                yield z, j, 1, t, 2 * t + reset * z + fee * j


def losses(table, n, budget, reset, fee, **opts):
    """Rows are possible initial decisions, columns incoming phases."""
    good = set(table["good"])
    raw = list(choices(table, n, budget, reset, fee, **opts))
    late = []
    early = []
    for z, j, _, t, a in raw:
        x = [a if z + j < budget and (r + t) % 8 in good else None for r in range(8)]
        late.append([a + 2 if y is None else y for y in x])
        early += [[a + 2] * 8, [10**6 if y is None else y for y in x]]
    opt = list(map(min, zip(*late, strict=True)))

    def diff(X):
        return [[a - b for a, b in zip(row, opt, strict=True)] for row in X]

    return opt, diff(late), diff(early)


def witness(table):
    # The caller chooses how many positive bytes, after the name has been sent.
    seen = {}
    for n in range(2, 33):
        args = n, n // 2 + 2, 0, 1
        opt, late, _early = losses(table, *args)
        for k, row in enumerate(late):
            if row.count(0) == 1 and sum(t[row.index(0)] == 0 for t in late) == 1:
                seen.setdefault(row.index(0), [args, k, row, opt])
        if len(seen) == 8:
            break
    assert len(seen) == 8
    return [seen[r] for r in range(8)]


def blocks(table):
    """Maximal compatible sets on explicit finite subfamilies."""
    full = 255
    rows = []
    if "isolated" in table:
        probes = [
            (0, 2, 12, 0),
            (1, 2, 12, 0),
            (2, 2, 12, 2),
            (2, 3, 0, 2),
            (2, 3, 12, 0),
            (3, 2, 12, 2),
            (3, 3, 0, 2),
            (3, 3, 12, 0),
            (4, 3, 14, 2),
            (6, 4, 0, 2),
            (6, 5, 12, 0),
            (10, 7, 12, 0),
            (4, 2, 12, 2),
            (4, 3, 12, 2),
            (5, 2, 12, 2),
            (5, 3, 12, 2),
            (6, 3, 12, 2),
            (7, 3, 12, 2),
            (0, 1, 12, 0),
            (0, 2, 0, 0),
            (1, 2, 0, 0),
            (2, 2, 12, 0),
            (2, 3, 0, 0),
            (3, 3, 0, 0),
        ]
        probes.extend(info[0] for info in table["isolated"])
    else:
        probes = [(0, B, f, 0) for B in (0, 1, 2) for f in range(16)]
    for args in probes:
        _, L0, E0 = losses(table, *args)
        rows.append([L0, E0])
    table["contracts"] = probes

    def maximal(i, regret):
        B = {full}
        for v in rows:
            masks = [
                sum(1 << j for j, t in enumerate(row) if t <= regret) for row in v[i]
            ]
            C = {q & m for q in B for m in masks}
            B = {x for x in C if all(x == y or x & y != x for y in C)}
        return sorted(B)

    return [[maximal(i, regret) for regret in (0, 1)] for i in (0, 1)]


def run(times, inputs):
    result = {}
    for name, client in past(58, "previewphase")["prices"].items():
        mixed = name.endswith("_mixed")
        tab = physical(L if name.startswith("line") else G, mixed, client)
        if mixed:
            tab["isolated"] = witness(tab)
            for n in (1, 2, 3, 4):
                budget = 2 + (n + 1) // 2
                cut = losses(tab, n, budget, 0, 0, extra=True)[0]
                opened = losses(tab, n, budget, 0, 0, extra=True, cross=True)[0]
                tab.setdefault("crossing", []).append([n, cut, opened])
        tab["blocks"] = blocks(tab)
        result[name] = tab
    return result
