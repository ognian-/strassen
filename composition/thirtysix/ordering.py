"""Cross-mode tie breaking and continuation prices on physical bank controls."""

from .common import past, get
from ..metasearch_pilot import win
from collections import Counter
from fractions import Fraction as F


def charts():
    q = past(34, "metasearch_pilot")["projection"]
    masks = [int(t, 16) for t in q["masks"]]
    result = []
    digits = range(1, 721)
    for mode in ["palette", "reroot"]:
        train = [(masks[i], slot) for key, box, i, slot, _ in q["rows"] if key != mode]
        freq = Counter(j for mask, slot in train for j in digits if win(mask, j))
        conditional = Counter(
            (slot, j) for mask, slot in train for j in digits if win(mask, j)
        )
        top = [j for j in digits if freq[j] == max(freq.values())]
        for name, rows in [("native", q["rows"]), *q["controls"].items()]:
            # Rank before consulting this mode's success mask.
            out = []
            for key, box, i, s, _ in rows:
                if key != mode:
                    continue
                probe = 0
                rank = min(top)
                if len(top) > 1:
                    probe = s + 1 if s >= 0 else 6
                    rank = min(top, key=lambda j: (-conditional[s, j], j))
                # Transporting the marker with a label permutation preserves
                # its slot. Hiding it uses the unconditional rank.
                mask = masks[i]
                first = (mask & -mask).bit_length()
                out.append(
                    [
                        box,
                        probe,
                        min(top),
                        rank,
                        win(mask, min(top)),
                        win(mask, rank),
                        first,
                        first - 1 if first else 720,
                    ]
                )
            result.append(
                [
                    mode,
                    name,
                    len(top),
                    [sum(r[j] for r in out) for j in (1, 4, 5, 7)],
                    max(r[-1] for r in out),
                    out,
                ]
            )
    return result


def packing(inputs):
    by = {}

    def work(t):
        return 0 if len(t) == 1 else 1 + work(t[1]) + work(t[2])

    for case, i, r in get("packing", inputs):
        _, states, tests = r["rows"][0]
        record = tests[-1][1]
        g = []
        for ids, tree in zip(record["parts"], record["trees"], strict=True):
            clean = spent = 0
            for j in ids:
                a, b, h = states[j]
                clean |= a
                spent |= b
            g.append([(clean.bit_count() + spent.bit_count()), work(tree)])
        by[case, i] = g
    out = []
    for (case, i), g in by.items():
        others = [p for (k, _), t in by.items() if k != case for p in t]
        # Fit a two-bin mean on the other three cases without test labels.
        pivot = sorted(x for x, y in others)[len(others) // 2]
        means = []
        for arm in (False, True):
            v = [y for x, y in others if (x > pivot) == arm]
            means.append(F(sum(v), max(1, len(v))))
        choose = min(range(2), key=lambda j: means[g[j][0] > pivot])
        out.append(
            [
                case,
                i,
                g,
                pivot,
                list(map(str, means)),
                choose,
                g[choose][1],
                max(t[1] for t in g),
            ]
        )
    return out


def run(times, inputs):
    return dict(charts=charts(), packing=packing(inputs))
