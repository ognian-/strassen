"""LXI. Calibrated Niven dates for one early sector and two aperture widths."""

from functools import cache

from ..fiftyseven.nivenwalk import ROWS, STARTS, step
from .aperture import output
from .aperture_transport import slots


def history(h):
    x, y, u = h % 2, (h // 2) % 2, h // 4
    raw = STARTS[h % 4] * 5**u
    theta = (raw - 1) // 2 % 4
    assert theta == y + 2 * (x ^ u)
    wide = slots(theta, 2)
    narrow = slots(theta, 1)
    return (theta, 2 if wide else 1, narrow, wide or narrow, u)


@cache
def compatible(mask, goal, announced):
    cells = {}
    for h in range(8):
        _theta, w, s, S, u = history(h)
        key = tuple(
            (h & r).bit_count() % 2 for j, r in enumerate(ROWS) if mask >> j & 1
        )
        if announced == "width":
            key += (w,)
        if announced == "attachment":
            key += (u,)
        cells.setdefault(key, []).append((w, s, S, u))
    for group in cells.values():
        idx = 1 if goal == "early" else 2
        if not set.intersection(*(row[idx] for row in group)):
            return False
        if goal in ("width", "algebra") and len({row[0] for row in group}) > 1:
            return False
        if goal == "algebra" and len({row[3] for row in group}) > 1:
            return False
    return True


@cache
def robust(vec, loss, goal, announced="none"):
    # A row still heard once supplies exactly the same partition.
    for keep in range(16):
        if sum(
            n for j, n in enumerate(vec) if not keep >> j & 1
        ) <= loss and not compatible(keep, goal, announced):
            return False
    return True


@cache
def options(t, e):
    return tuple(step(t, e))


def advance(states, t, loss, e):
    new = {}
    for counts, (cost, taps) in states.items():
        for row, bill, n in options(t, e):
            after = list(counts)
            if row:
                j = ROWS.index(row)
                if counts[j] > loss:
                    continue
                after[j] += 1
            key = tuple(after)
            value = (cost + bill, taps + ((t, n, row, bill),) if row else taps)
            if key not in new or value < new[key]:
                new[key] = value
    return new


def best(cells, loss, goal, announcement="none"):
    return min(
        (val for vec, val in cells.items() if robust(vec, loss, goal, announcement)),
        default=None,
    )


def change(bank, t, vec):
    if vec and (not bank or vec[0] < bank[-1][1]):
        bank.append((t, *vec))


def schedule(loss, e):
    prefix = [{(0, 0, 0, 0): (0, ())}]
    fronts = {k: [] for k in ("early", "stable", "width", "algebra")}
    for t in range(1, 25):
        prefix.append(advance(prefix[-1], t, loss, e))
        for g, bank in fronts.items():
            change(bank, t, best(prefix[-1], loss, g))
    start = fronts["early"][0][0]
    menus = {}
    for mode in ("retain", "move", "retain_minimum", "move_minimum"):
        goals = {
            k: []
            for k in ("width", "algebra", "width_announced", "attachment_announced")
        }
        need = "stable" if mode.startswith("retain") else "early"
        early = prefix[start]
        cells = {
            v: y
            for v, y in early.items()
            if robust(v, loss, need)
            and (not mode.endswith("minimum") or y[0] == fronts["early"][0][1])
        }
        for t in range(start, 25):
            if t > start:
                cells = advance(cells, t, loss, e)
            for name, rows in goals.items():
                clue = name.split("_")[0] if "_" in name else "none"
                change(
                    rows,
                    t,
                    best(
                        cells, loss, "algebra" if name == "algebra" else "width", clue
                    ),
                )
        menus[mode] = goals
    return {"frontiers": fronts, "early_tick": start, "menus": menus}


def odd_q(j):
    return (j + 1) // 3


def prediction(h, e):
    b = 3 if not e else e + 3
    c = b + 1
    v = odd_q(h)
    r = odd_q(2 * h) - v
    early = (h - v) * b + v * c
    base = h * (b + c)
    extra = (2 * c - b) * r
    dated = []
    for j in range(2 * h, 2 * h + h + 1):
        gap = max(0, 2 * h - v - (j - odd_q(j)))
        dated.append([2 * j - 1, base + (2 * c - b) * gap])
        if not gap:
            break
    even_late = sum(k % 6 in (1, 5) for k in range(h, 2 * h))
    even_all = sum(k % 6 in (1, 5) for k in range(1, 2 * h))
    assert even_late >= r
    assert (even_all < max(r, h - r)) == (h % 3 == 2)
    if h % 3 == 2:
        assert even_all >= max(h - r - 1, r + 1)
    return {
        "early": early,
        "stable": h * c,
        "free_width": base,
        "surcharge": extra,
        "kept": dated,
        "new_pair_count": r,
        "even_after": even_late,
        "even_total": even_all,
        "algebra_retained_tick": 4 * h - 1 + 2 * int(h % 3 == 2),
    }


def laws():
    ans = []
    for mask in range(16):
        a, b, c, d = [int(mask >> k & 1) for k in range(4)]
        ok = [
            bool(b + d + min(a, c)),
            bool(d),
            bool(d and b + min(a, c)),
            bool(d and min(a + b, a + c, b + c)),
        ]
        assert ok == [
            compatible(mask, g, "none") for g in ("early", "stable", "width", "algebra")
        ]
        ans.append(ok)
    return ans


def check(record, h, e):
    front = record["frontiers"]
    p = prediction(h, e)
    assert front["early"][0][:2] == (2 * h - 1, p["early"])
    assert front["stable"][0][:2] == (2 * h - 1, p["stable"])
    assert front["width"][0][:2] == (4 * h - 1, p["free_width"])
    M = record["menus"]
    assert M["retain"]["algebra"][0][0] == p["algebra_retained_tick"]
    for t, bill in p["kept"]:
        assert min(cost for j, cost, word in M["retain"]["width"] if j <= t) == bill
    assert not M["retain_minimum"]["width"]
    assert M["move_minimum"]["width"][0][:2] == (4 * h - 1, p["free_width"])


def run():
    calibrated = []
    for h in range(8):
        t, w, s, S, u = history(h)
        calibrated.append(
            {
                "raw_start": STARTS[h % 4],
                "operation": u,
                "phase": t,
                "width": w,
                "narrow": sorted(s),
                "maximal": sorted(S),
            }
        )
    for h in range(1, 121):
        prediction(h, 0)
    runs = {}
    for loss, e in [(0, 0), (0, 1), (1, 0), (1, 1), (2, 0)]:
        record = schedule(loss, e)
        check(record, loss + 1, e)
        runs[f"{loss},{e}"] = record
    return {
        "partition_rules": laws(),
        "periodic_prediction": {h: prediction(h, 0) for h in range(1, 13)},
        "slots": calibrated,
        "physical": {e: {t: options(t, e) for t in range(1, 25)} for e in (0, 1)},
        "runs": runs,
    }


if __name__ == "__main__":
    output(run)
