"""Public centre sensor and book installation on the 992 ordered nonrepeat calls."""

from fractions import Fraction as Q
from math import ceil, floor

from ..liv_pilot import shells
from .feedback import charge

RATES = (Q(0), Q(1, 64), Q(1, 32), Q(1, 16), Q(1, 8))
FEW = 2695867050
ONE = 2505484650
ANTI = 2461356726


def books(board, hint=None):
    """Fixed allocation at each end. The inverse uses the known centre."""
    if hint is None:
        H = [shells.bounds(row) for row in board]
        width = [(x["hidden"] - 1).bit_length() for x in H]
        forward = [[x["code"]] for x in H]
    else:
        width = [(max(map(len, row)) - 1).bit_length() for row in board]
        forward = shells.codes(board, hint, False)
    slots = 1 if hint is None else 2
    inverse = {}
    counts = []
    calls = []
    for r, rows in enumerate(board):
        counts.append(sum(map(len, rows)))
        for x, S in enumerate(rows):
            h = 0 if hint is None else (hint >> x) & 1
            for y in S:
                c = forward[r][h][y - 1]
                assert 0 <= c < 1 << width[r]
                assert (x, r, c) not in inverse
                inverse[x, r, c] = y - 1
                calls.append((x, y - 1, r))
    assert len(calls) == len({(x, y) for x, y, _ in calls}) == 992
    for x, y, r in calls:
        h = 0 if hint is None else (hint >> x) & 1
        assert inverse[x, r, forward[r][h][y]] == y
    decoder = 32 * sum(1 << w for w in width)
    return {
        "width": width,
        "calls": counts,
        "sent": sum(w * c for w, c in zip(width, counts)),
        "setup_bits": 32 * slots * sum(width) + 5 * decoder,
        "row_writes": 32 * slots * len(width) + decoder,
        "encoder": forward,
    }


def devices(error, fold=False):
    """Rows are hint, static bits, raw reads, products, lookups, installed writes."""

    def read(n):
        return 2 * n + 1 if error else n

    depth, nodes = (7, 35) if error else (3, 5)
    menu = {
        "all": [FEW, 32, read(5), 0, 1, 32],
        "four": [FEW, 21, read(4), 0, 1, 16],
        "and": [ONE, charge(5, 1), read(5), 1, 0, 0],
        "fast_and": [FEW, 5 + charge(4, 2), read(4), 2, 0, 0],
        "tree": [FEW, 6 * nodes + 2, depth, 0, 0, 0],
    }
    if fold:
        menu["reverse"] = [ANTI, 16, read(5), 0, 1, 16]
    return menu


def envelope(rows):
    """All positive integer lifetimes, keeping ties on both lines."""
    result = []
    for tag, (a, b) in rows.items():
        lo, hi = 1, None
        for c, d in rows.values():
            if b < d:
                lo = max(lo, ceil((a - c) / (d - b)))
            elif b > d:
                t = floor((c - a) / (b - d))
                hi = t if hi is None else min(hi, t)
            elif c < a:
                hi = 0
        if hi is None or lo <= hi:
            result.append([lo, hi, tag, str(a), str(b)])
    assert (
        result and any(r[0] == 1 for r in result) and any(r[1] is None for r in result)
    )
    return sorted(result, key=lambda r: (r[0], r[2]))


def game(menu, inventory, rate, cold, fee, erased):
    """Free sensor programme wiring except for its static allocation.
    With a single announced loss the acquisition and any attempted fee remain.
    """

    def setup(tag):
        row = inventory[tag]
        return row["setup_bits"] + rate * row["row_writes"] if cold else Q(0)

    def use(tag):
        return Q(inventory[tag]["sent"], 992) + 2 * rate

    rows = {"raw": (Q(0), Q(5)), "hidden": (setup("hidden"), use("hidden"))}
    for tag, (_, bits, reads, gates, lookup, writes) in menu.items():
        base = bits + rate * writes + setup("shared") + erased * (5 - use("shared"))
        slope = use("shared") + fee + rate * (reads + gates + lookup)
        rows[tag] = base, slope
    return rows


def sweeps(board, inventory, menu):
    """Count accesses in two permutations, replaying actual decoder rows."""
    rate = Q(1, 32)
    result = []
    calls = [
        (x, y - 1, r)
        for r, groups in enumerate(board)
        for x, targets in enumerate(groups)
        for y in targets
    ]
    for tag, (mask, bits, reads, gates, lookup, writes) in menu.items():
        transport = inventory["shared"]
        forward = inventory["encoders"][str(mask)]
        for destination_first in (False, True):
            trace = sorted(
                calls, key=lambda z: (z[1], z[0]) if destination_first else (z[0], z[1])
            )
            for cache in (False, True):
                for broken in (False, True):
                    acquired = hits = saved = delivered = sent = 0
                    kept = None
                    for j, (x, y, r) in enumerate(trace):
                        if kept is not None:
                            hits += 1
                            h = kept
                        else:
                            acquired += 1
                            h = mask >> x & 1
                        if broken and j == 0:
                            sent += 5
                            assert int(format(y, "05b"), 2) == y
                            continue
                        delivered += 1
                        assert h == mask >> x & 1
                        w = transport["width"][r]
                        z = forward[r][h][y]
                        assert z in range(1 << w)
                        assert [
                            i - 1 for i in board[r][x] if forward[r][h][i - 1] == z
                        ] == [y]
                        sent += w
                        reuse = cache and j + 1 < len(trace) and trace[j + 1][0] == x
                        saved += int(reuse and kept is None)
                        kept = h if reuse else None
                    assert acquired + hits == 992 and delivered == 992 - broken
                    access = (
                        acquired * (reads + gates + lookup)
                        + 2 * delivered
                        + hits
                        + saved
                    )
                    setup = transport["setup_bits"] + bits + int(cache)
                    cold = writes + transport["row_writes"]
                    total = setup + sent + rate * (cold + access)
                    result.append(
                        [
                            tag,
                            int(destination_first),
                            int(cache),
                            int(broken),
                            acquired,
                            hits,
                            saved,
                            delivered,
                            sent,
                            access,
                            setup,
                            cold,
                            str(total),
                            str(total + acquired),
                        ]
                    )
    return result


def tariffs(board, named):
    inventory = {"hidden": books(board), "shared": books(board, FEW)}
    inventory["encoders"] = {str(name): books(board, name)["encoder"] for name in named}
    del inventory["shared"]["encoder"]
    D = {}
    for mode, error in [("reliable", False), ("transient", True)]:
        menu = devices(error)
        sensor = []
        lifetime = []
        for rate in RATES:
            for fold in (False, True):
                offers = devices(error, fold)
                rows = {
                    k: (Q(a), rate * (u + v + w))
                    for k, (_, a, u, v, w, _) in offers.items()
                }
                sensor.append([str(rate), int(fold), envelope(rows)])
            for cold in (False, True):
                for fee in (0, 1, 2, 3):
                    for loss in (0, 1):
                        rows = game(menu, inventory, rate, cold, fee, loss)
                        lifetime.append(
                            [str(rate), int(cold), fee, loss, envelope(rows)]
                        )
        D[mode] = {
            "devices": devices(error, True),
            "sensor": sensor,
            "lifetime": lifetime,
            "sweeps": sweeps(board, inventory, menu),
        }
    return {"books": inventory, "cases": D}
