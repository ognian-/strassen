"""LXI. Names bought before and after the fourth graft selection."""

import json
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations
from math import comb
from pathlib import Path

from ..sixty.drift import emit

PAIRS = tuple(combinations(range(8), 2))


def sep(k, i, j):
    return (k >> i ^ k >> j) & 1


def mask(variants):
    return sum(all(sep(k, *p) for k in variants) << j for j, p in enumerate(PAIRS))


def solutions(cols, n, d, maxq, sup):
    """Choose one unpaid pair, branch on the first remaining cut that covers it."""
    allbits = sum(1 << l for l, p in enumerate(PAIRS) if max(p) < n)
    use = sorted((k, z & allbits) for k, z in cols.items() if z & allbits)
    edges = list(range(len(use)))
    groups = [tuple(u for u in edges if use[u][1] >> j & 1) for j in range(len(PAIRS))]
    current = [0] * len(use)

    def search(need, cap, active):
        if not need[0]:
            yield tuple(
                k for c, (k, _) in zip(current, use, strict=True) for _ in range(c)
            )
            return
        if not cap or cap < len(need) and need[cap]:
            return
        required = next(z for z in reversed(need) if z)
        j = min(
            (j for j in range(len(PAIRS)) if required >> j & 1),
            key=lambda j: len(groups[j]),
        )
        for u in groups[j]:
            if active >> u & 1:
                k, z = use[u]
                current[u] += 1
                nxt = tuple(
                    a & ~z | b for a, b in zip(need, (*need[1:], 0), strict=True)
                )
                yield from search(
                    nxt, cap - 1, active ^ (1 << u) if current[u] == sup[k] else active
                )
                current[u] -= 1
                active ^= 1 << u

    return search((allbits,) * d, maxq, (1 << len(use)) - 1)


def inventory(raw, hide):
    avail = Counter({int(k): v[0] for k, v in raw["columns"].items()})
    examples = defaultdict(list)
    for k, (_, names) in raw["columns"].items():
        examples[int(k)].extend(names)
    if not hide:
        avail.update(raw["special"].values())
        for name, k in raw["special"].items():
            examples[k].append(name)
    return avail, examples


def paid(panel, old, examples):
    out = []
    for k, c in sorted(Counter(panel).items()):
        sample = sorted(
            (name, t)
            for t, names in examples.items()
            if (t & 127 if old else t) == k
            for name in names
        )
        assert len(sample) >= c
        out.extend(sample[:c])
    assert len({name for name, _ in out}) == len(out)
    return out


def distance(rows):
    return min(sum(sep(m, i, j) for _, m in rows) for i, j in PAIRS)


def search(raw, hide):
    avail, examples = inventory(raw, hide)
    cuts = defaultdict(list)
    for k in avail:
        if k & 127:
            cuts[k & 127].append(k)
    cap = {k: sum(avail[z] for z in v) for k, v in cuts.items()}
    cols = {k: mask(v) for k, v in cuts.items()}
    split = {i: sorted(v) for i, v in cuts.items() if len(v) > 1}
    assert sorted(split) == [42, 63, 64]
    assert min(avail[m] for v in split.values() for m in v) >= 9
    full = {k: mask([k]) for k in avail}
    table = []
    for d in (1, 2, 3):
        q = (5 * d + 1) // 2
        before = sorted(solutions(cols, 7, d, q, cap))
        assert before and len(set(before)) == len(before)

        def additional(rows, d=d):
            r = min(
                sum(all(sep(t, i, 7) for t in cuts[k]) for k in rows) for i in range(7)
            )
            return max(0, d - r)

        extra = Counter(map(additional, before))
        early = min(before, key=additional)
        late = (128,) * min(extra)
        adaptive = paid(early, True, examples) + paid(late, False, examples)
        assert distance(adaptive) >= d
        for n in range(q, 11):
            blind = sorted(solutions(cols, 8, d, n, cap))
            if blind:
                break
        assert blind and len(set(blind)) == len(blind)
        complete = paid(blind[0], True, examples)
        assert distance(complete) >= d
        # Any eight-label panel of minimum size, even with access to new 128.
        fresh = sorted(solutions(full, 8, d, q, avail))
        assert fresh and all(panel.count(170) == d for panel in fresh)
        assert all(set(panel) <= {51, 60, 170, 240} for panel in fresh)
        known = paid(fresh[0], False, examples)
        assert distance(known) >= d
        probe = list(fresh[0])
        probe.remove(170)
        repair = []
        for k in avail:
            if all(sum(sep(t, i, j) for t in (*probe, k)) >= d for i, j in PAIRS):
                repair.append(k)
        assert repair == [170]
        table.append(
            {
                "d": d,
                "pre_size": q,
                "prescient": fresh,
                "known_names": known,
                "prefix_plans": len(before),
                "additional": sorted(extra.items()),
                "buy_early": early,
                "buy_late": late,
                "adaptive_names": adaptive,
                "all_early": blind[0],
                "blind_plans": len(blind),
                "blind_names": complete,
                "rescues": repair,
                "random_hits": Q(comb(avail[170], d), comb(cap[42], d)),
            }
        )
    return {
        "split": {str(k): [(i, avail[i]) for i in v] for k, v in split.items()},
        "prices": table,
    }


def run():
    data = json.loads(Path("artifacts/campaign60/clients.json").read_text())
    verdict = json.loads(
        Path("artifacts/campaign59_verification/gln/verdicts.json").read_text()
    )
    assert verdict["qb"]["accepted"] == 126655 and "qbalt" not in verdict
    avail, _ = inventory(data, False)
    turnover = []
    for i in range(0, 8, 2):
        c = Counter()
        for k, n in avail.items():
            c[k >> i & 3] += n
        assert [c[3] + c[1], c[3] + c[2]] == data["counts"][i : i + 2]
        turnover.append([c[3], c[1], c[2]])
    return {
        "order": data["files"],
        "shared_left_right": turnover,
        "qb_accepted": verdict["qb"]["accepted"],
        "all": search(data, False),
        "excluding_five": search(data, True),
    }


if __name__ == "__main__":
    emit(run())
