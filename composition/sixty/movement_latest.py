"""When initial feedback is postponed, can the entire tail be fixed in one decision?"""

import argparse
import json
from pathlib import Path

from .movement_clashes import ratios, schedules
from .movement_phase import DIRS, RIVALS, area, quartet


def costs(w, y, Q, i):
    # Minimum lies at each final gain, given a cap on changes.
    D = [[0] * 12 for _ in range(4)]
    for p, r in zip(w, y, strict=True):
        B = []
        for s, row in enumerate(D):
            changed = min(D[s - 1]) if s else 99
            B.append(
                [
                    min(x, changed) + int(Q[p][i] * g % 13 != r)
                    for g, x in enumerate(row, 1)
                ]
            )
        D = B
    return D


def witness(w, C, Q):
    # The selected ratio recurs at distance three starting at a.
    j, a = next(
        (k, t) for k in (0, 5) for t in range(7) if C[w[t]][k] == C[w[t + 3]][k]
    )
    i, h = RIVALS[j]
    g = pow(Q[w[0]][i], -1, 13)
    f = pow(Q[w[0]][h], -1, 13)
    y = [1]
    for k in range(1, 14):
        u, v = Q[w[k]][i], Q[w[k]][h]
        if k > 9:
            y.append(v * f % 13)
            continue
        if not a < k <= a + 3:
            if k <= 3:
                g = f * v * pow(u, -1, 13) % 13
            else:
                f = g * u * pow(v, -1, 13) % 13
        y.append(g * u % 13)
    A = costs(w, y, Q, i)
    B = costs(w, y, Q, h)
    permits = []
    for switches, lies in [(0, 2), (1, 1), (2, 0)]:
        available = sorted(
            {
                v * pow(u, -1, 13) % 13
                for s, F in enumerate(A)
                for t, G in enumerate(B)
                if s + t <= 6 - switches
                for u, x in enumerate(F, 1)
                if x <= 4
                for v, z in enumerate(G, 1)
                if z <= 4 and x + z <= 8 - lies
            }
        )
        permits.append(available)
    possible = {row[j] for row in C}
    assert len(possible) == 7
    assert permits[0] == permits[1] == permits[2] == sorted({C[p][j] for p in w[9:]})
    assert len(permits[0]) == 5
    return {
        "word": w,
        "pair": [i, h],
        "start": a,
        "replies": y,
        "ratios": permits[0],
        "credits": [A, B],
    }


def run():
    C = ratios()
    M = quartet()
    Q = [[area(m, p, 13) for m in M] for p in DIRS]
    out = []
    counts = schedules(C, 14, 8, out)["visits"]
    assert len(out) == 8
    return {"visits": counts, "openings": [witness(p, C, Q) for p in sorted(out)]}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), indent=2) + "\n")
