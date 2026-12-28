"""Word 506. Joint choice of a shorter repair and planar subdivisions."""

import json
from collections import Counter
from itertools import product

from ..fiftyfive import operandcharge as op
from ..fiftyfive.pricecut import advance, take
from ..fiftyfour import _signed as s
from ..fortyseven.common import past


def instance():
    params = s.from_inputs(past(54, "stock")["inputs"], 506)
    words = s.source()
    d = json.loads(s.FILE.read_text())
    w, marks = s.insert(words[506], d["circuits"]["506"], d["pairs"])
    original = set(range(len(w))) - {j for i, u in marks.items() for j in range(i, u)}
    assert [z for j, z in enumerate(w) if j in original] == words[506]
    return params, w, marks, original


def charge(w):
    return sum(t[-1] for t in op.charges(w))


def shortest(params, w, strict, locked):
    """Minimum balanced executable subsequences. Keep every tie as a bit set."""
    L, _, T = params
    end = frozenset(s.history(*params, w)["terminal"])
    root = advance(T, 0, frozenset(L), ())
    remain = Counter(s.normalize(v)[1:] for v in w)
    pool = {(root, ()): (0, [0])}
    total = peak = 1
    for i, q in enumerate(w):
        j, kind, *u = s.normalize(q)
        t = tuple(u)
        remain[kind, *t] -= 1
        new = {}
        for (v, c), (cost, paths) in pool.items():
            for use in (False, True):
                if not use and i in locked or use and strict and j != v[0]:
                    continue
                if use and v[0] == 1 and i != 0:
                    continue
                b = take(T, v, q) if use else v
                if b is None:
                    continue
                r = dict(c)
                r[t] = r.get(t, 0) + (1 if kind == 2 else -1) * use
                if not -remain[2, *t] <= r[t] <= remain[1, *t]:
                    continue
                if r[t] == 0:
                    del r[t]
                key = (b, tuple(sorted(r.items())))
                alt = cost + use
                if key not in new or new[key][0] > alt:
                    new[key] = (alt, [])
                if new[key][0] == alt:
                    new[key][1].extend(path | (int(use) << i) for path in paths)
        pool = new
        total += len(pool)
        peak = max(peak, len(pool))
    count, solutions = pool[(16, end, ()), ()]
    assert count % 2 == 0
    return total, peak, count // 2, solutions


def retime(params, w):
    live, _, T = params
    state = advance(T, 0, frozenset(live), ())
    out = []
    for q in w:
        out.append((state[0], *q[1:]))
        state = take(T, state, q)
        assert state is not None
    s.history(*params, out)
    return out


def planar(params, w, locked=()):
    slots = s.history(*params, w)["slots"]
    best = {0: (0, [])}
    for i in range(len(w)):
        count, path = best[i]
        if i + 1 not in best or best[i + 1][0] > count + 1:
            best[i + 1] = (count + 1, path)
        axes = set()
        for j in range(i + 1, len(w)):
            if j - 1 in locked or slots[i][0] != slots[j][0]:
                break
            axes.add(s.axis(*s.label(*w[j - 1][1:])))
            if len(axes) > 2:
                break
            if slots[i] == slots[j] and (j not in best or best[j][0] > count):
                best[j] = (count, path + [(i, j)])
    n, deletions = best[len(w)]
    hidden = {j for i, k in deletions for j in range(i, k)}
    remain = [r for i, r in enumerate(w) if i not in hidden]
    assert n == len(remain)
    proof = s.history(*params, w, dict(deletions))
    assert all(len(q[-1]) <= 2 for q in proof["records"])
    assert proof["slots"] == s.history(*params, remain)["slots"]
    return {
        "base": n // 2,
        "hide": deletions,
        "charge": charge(remain),
        "defect": s.balances(s.ledger(remain)),
    }


def projected(slot, r):
    k, h, d = slot
    return (
        k,
        *(
            tuple(x for x in v if s.factor(x, r) == s.factor(op.CENTRE, r))
            for v in (h, d)
        ),
    )


def inheritance(params, u, v):
    """A sufficient test using only reversible old slice edges."""
    old = s.history(*params, u)["slots"]
    now = s.history(*params, v)["slots"]
    result = []
    for r in range(3):
        inherited = {projected(q, r) for q in old[1:]}
        steps = [projected(q, r) for q in now]
        extra = set(steps[1:]) - inherited
        for i in range(1, len(steps) - 1):
            k, _, d = now[i]
            if steps[i] not in inherited or k != now[i + 1][0]:
                continue
            _, n, a, b, m = s.normalize(v[i])
            if s.axis(a, b, m) == r:
                continue
            forbidden = set(s.sides(params[-1][k])[0])
            if n == 1 and {a, b} & (forbidden | set(d)):
                continue
            inherited.add(steps[i + 1])
        result.append([len(extra), len(set(steps[1:]) - inherited)])
    return result


def controlled(params, w, marks, original):
    u = [q for j, q in enumerate(w) if j in original]
    cases = []
    for pick in product(range(2), repeat=2):
        keep = set(original)
        for enabled, (a, b) in zip(pick, list(marks.items())[:2], strict=True):
            if enabled:
                keep.update(range(a, b))
        v = [q for j, q in enumerate(w) if j in keep]
        check = inheritance(params, u, v)
        assert charge(v) == 1 and all(q[1] == 0 for q in check)
        cases.append([list(pick), len(v) // 2, charge(v), check])
    return cases


def run(times, inputs):
    par, w, marks, original = instance()
    controls = controlled(par, w, marks, original)
    results = []
    for lock, strict in product((False, True), repeat=2):
        active = original if lock else set()
        total, peak, count, sol = shortest(par, w, strict, active)
        rows = []
        for mask in sol:
            idx = [i for i in range(len(w)) if mask >> i & 1]
            trial = retime(par, [w[i] for i in idx])
            assert len(trial) == 2 * count and not s.ledger(trial)
            locked = {j for j, i in enumerate(idx) if i in active}
            fixed = planar(par, trial, locked)
            rows.append(
                {
                    "deleted": [i for i in range(len(w)) if i not in idx],
                    "holds": len(original & set(idx)),
                    "keep": fixed,
                    "free": planar(par, trial),
                }
            )
        results.append(
            {
                "original_required": lock,
                "strict_dates": strict,
                "states": total,
                "peak": peak,
                "joins": count,
                "rows": rows,
            }
        )
    return {"charges": controls, "minimum": results}
