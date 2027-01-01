"""First-order conflicts when the triality residues run the common Pascal clock."""

import argparse
import json
from functools import cache
from itertools import combinations
from pathlib import Path

from composition.fiftynine.detune import DY, LOG, ORD, PI, S
from composition.fiftysix.sixthjet import DX, pair

from .waves_dwell import decision, status
from .waves_exact import BITS, LONG, STATES, alphas, bitkeys, frames

WORDS = pair(0)
N = 12
ALL = (1 << N) - 1
I = 1 << 28
K0 = 8 * S * S + 4 * PI.lo**2
K1 = 8 * S * S + 4 * PI.hi**2
C0 = 6 * K0 * (2 * S + PI.lo) - PI.hi**3
C1 = 6 * K1 * (2 * S + PI.hi) - PI.lo**3
K0 *= 12 * S
K1 *= 12 * S


def record(w, h, r):
    U = V = A = B = s = t = 0
    for j in range(N):
        i = (r + j) % N
        a = h[i % 6]
        p = (-1) ** a * DX[w[i]]
        q = -((-1) ** a) * a * DY[w[i]]
        u, v = 1 << (28 + 2 * s - p), 1 << (28 + 2 * s)
        U += u
        V += v
        A += u * (2 * t - q)
        B -= v * 2 * t
        s += p
        t += q
    return (U, V), (A, B)


@cache
def bounds(s):
    a, b = s
    lo = min(C0 * a, C1 * a) + min(K0 * b, K1 * b)
    hi = max(C0 * a, C1 * a) + max(K0 * b, K1 * b)
    assert lo * hi > 0
    return min(abs(lo), abs(hi)), max(abs(lo), abs(hi))


def overlap(u, v):
    a, b = bounds(u)
    c, d = bounds(v)
    upper = max(b, d) * (PI.hi - 2 * LOG.lo)
    lower = 8 * min(a, c) * (PI.lo + 2 * LOG.lo)
    if upper < lower:
        return True
    assert max(a, c) * (PI.lo - 2 * LOG.hi) > 8 * min(b, d) * (PI.hi + 2 * LOG.hi)
    return False


def same(p, q):
    (a, b), (c, d) = p
    (e, f), (g, h) = q
    return a * g == c * e and b * h == d * f and a * h + b * g == c * f + d * e


def faces(R, S0):
    nominal = known = free = zero = 0
    lines = []
    for j, ((r, u), (s, v)) in enumerate(zip(R, S0, strict=True)):
        if r != s:
            continue
        bit = 1 << j
        nominal |= bit
        if u == v:
            known |= bit
        if not any(u) or not any(v):
            if u == v:
                zero |= bit
                free |= bit
            continue
        if not overlap(u, v):
            continue
        free |= bit
        for line in lines:
            if same((u, v), line[0]):
                line[1] |= bit
                break
        else:
            lines.append([(u, v), bit])
    return {
        "resonance": [nominal],
        "published": [known],
        "reset": [free],
        "common": [t | zero for _, t in lines] or [zero],
    }


def codebook():
    results = []
    for g in frames():
        rows = {b: alphas(b, g)[0] for b in BITS}
        labels = {p: status(p, LONG[0]) for p in set(rows.values())}
        table = []
        for h in STATES:
            w = "".join(labels[rows[b]] for b in bitkeys(h))
            c = "".join(str(int(v != "T")) for v in w)
            table.append((c, decision(w, 0), max(c)))
        results.append(table)
    return list(zip(*results, strict=True))


def tasks(v):
    a, b, c = zip(*v, strict=True)
    return {
        "all_separate": a,
        "joined": b,
        "corrected": c,
        "joined_actual": (b[1], b[5]),
        "difference": tuple(int(x) - int(y) for x, y in zip(a[-1], a[0], strict=True)),
    }


def bills(faces):
    # All legal fixed lists, including those not containing the initial address.
    blocked = set(faces)
    for j in range(N):
        blocked.update(x ^ (1 << j) for x in list(blocked) if (x >> j) & 1)
    if ALL in blocked:
        return None
    m = min(x.bit_count() for x in range(ALL + 1) if x not in blocked)
    best = [x for x in range(ALL + 1) if x.bit_count() == m and x not in blocked]
    prefix = next(k for k in range(N + 1) if (1 << k) - 1 not in blocked)
    return m, len(best), best[0], prefix


def supplements(anchors):
    out = {}
    for task in ("joined_actual", "all_separate", "history"):
        for mode in ("common", "reset", "resonance"):
            for count in (1, 2, 12):
                P = (1 << count) - 1
                edges = set()
                for i, j, eq, diff in anchors:
                    if task in diff and any(m & P == P for m in eq[mode]):
                        x, y = STATES[i % 243], STATES[j % 243]
                        edges.add(sum(1 << t for t in range(6) if x[t] != y[t]))
                if not edges:
                    out[task + "/" + mode + str(count)] = [[], []]
                    continue
                choices = []
                for e in (0, 1):
                    good = [
                        T
                        for T in range(64)
                        if all((T & F).bit_count() > e for F in edges)
                    ]
                    low = min((x.bit_count() for x in good), default=7)
                    choices.append([t for t in good if t.bit_count() == low] or None)
                out[task + "/" + mode + str(count)] = choices
    return out


def read(marked):
    # Two test cases receive no free disclosure of W versus V.
    profiles = [[record(w, h, r) for r in range(N)] for w in WORDS for h in STATES]
    tags = [dict(tasks(x), history=j) for j, x in enumerate(marked * 2)]
    keys = list(tags[0])
    banks = {}
    witnesses = {}
    anchors = []
    for i, j in combinations(range(len(profiles)), 2):
        equal = faces(profiles[i], profiles[j])
        if not equal["resonance"][0]:
            continue
        diff = [k for k in keys if tags[i][k] != tags[j][k]]
        if equal["resonance"][0] & 1:
            anchors.append((i, j, equal, diff))
        for mode, sets in equal.items():
            for k in diff:
                banks.setdefault((k, mode), set()).update(sets)
                if ALL in sets:
                    witnesses.setdefault(k + "/" + mode, (i, j))
    summary = {}
    for (k, name), F in banks.items():
        summary[k + "/" + name] = bills(F)
    first = []
    for i, j in combinations(range(len(STATES)), 2):
        if (
            tags[i]["difference"] == tags[j]["difference"]
            and tags[i]["joined"] != tags[j]["joined"]
        ):
            first = [i, j, [faces(profiles[i + a], profiles[j + a]) for a in (0, 243)]]
            break
    counts = {}
    for k in keys:
        for mode in ("common", "reset", "published", "resonance"):
            news = {}
            for i, j, equal, diff in anchors:
                if k not in diff:
                    continue
                for m in equal[mode]:
                    if m & 1:
                        news[(i, j)] = max(m, news.get((i, j), 0))
            # Each retained mask includes the anchor. A zero first slope can leave several.
            edges = [
                (i, j, m) for i, j, s, d in anchors if k in d for m in s[mode] if m & 1
            ]
            counts[k + "/" + mode] = [
                len({(i, j) for i, j, m in edges if (1 << l) - 1 & m == (1 << l) - 1})
                for l in (1, 2, 3, 4, 6, 12)
            ]
            assert counts[k + "/" + mode][0] == len(news)
    return {
        "bills": summary,
        "witnesses": witnesses,
        "first": first,
        "conflicts": counts,
        "absolute": supplements(anchors),
    }


def old():
    # Keep every shift in the earlier two-word comparison.
    def side(w):
        return [
            record(w, ORD[i:] + ORD[:i] + ORD[i:] + ORD[:i], r)[0]
            for i in range(3)
            for r in range(N)
        ]

    A, B = [side(w) for w in WORDS]
    assert sum(a == b for a in A for b in B) == 46


def run():
    old()
    return read(codebook())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")
