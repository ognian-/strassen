"""One authoritative dependency before a second reader buys names at distance three."""

import json
from collections import Counter
from functools import cache
from itertools import combinations
from pathlib import Path

from ..sixtyone.renewal_clients import inventory, sep
from ._write import emit

ROOT = Path(__file__).resolve().parents[2] / "artifacts"


def read(name):
    return json.loads((ROOT / (name + ".json")).read_text())


def run():
    data = read("campaign60/clients")
    old = read("campaign59_verification/gln/supports")
    direct = old["direct"]
    target = "SolubleTowers.M.assembled_auxiliary_statement"
    mid = "SolubleTowers.M.tpt"
    endpoint = "SolubleTowers.M.tpu"
    assert (
        mid in direct[endpoint] and target in direct[endpoint] and target in direct[mid]
    )
    assert data["special"][target] == data["special"][endpoint] == 48
    assert old["edit_added"] == ["SolubleTowers.step1_reduced"]
    assert "SolubleTowers.step1" in old["edit_removed"]
    names = [s for k, s in old["prices"]["all"]["joint"][2]["labels"]]
    avail, examples = inventory(data, False)
    table = {s: k for k, v in examples.items() for s in v}
    opening = [(s, table[s]) for s in names]
    assert [m for name, m in opening] == read("campaign60/cuts")["paid"]["all"][
        "joint"
    ][2][0]
    second = read("campaign61/renewal_clients")["all"]["prices"][2]["adaptive_names"][
        :-1
    ]
    out = []
    for panel in [opening, second]:
        used = {name for name, k in panel}
        unused = {k: [s for s in v if s not in used] for k, v in examples.items()}
        cap = avail - Counter(k for name, k in panel)
        gaps = []
        for i, j in combinations(range(8), 2):
            h = sum(sep(k, i, j) for n, k in panel)
            if h < 3:
                gaps.append((i, j, 3 - h))

        # One prescribed typed observation, or a fresh clean membership,
        # requested separately from the paid suffix.
        def solve(z, paid, kcap=cap, unused=unused, gaps=gaps):
            a = kcap.copy()
            chosen = None
            if paid:
                a[z] -= 1
                chosen = unused[z][0]
            options = [k for k in sorted(a) if a[k] > 0]
            hit = [tuple(sep(k, i, j) for i, j, r in gaps) for k in options]

            @cache
            def take(i, d):
                if not any(d):
                    return ()
                if i == len(options):
                    return None
                k = options[i]
                limit = min(
                    a[k],
                    max((r for r, h in zip(d, hit[i], strict=True) if h), default=0),
                )
                choices = []
                for b in range(limit + 1):
                    v = take(
                        i + 1,
                        tuple(
                            max(0, r - b * h) for r, h in zip(d, hit[i], strict=True)
                        ),
                    )
                    if v is not None:
                        choices.append((k,) * b + v)
                return min(choices, key=lambda t: (len(t), t), default=None)

            def witness(side):
                d = tuple(
                    r * int(not sep(z, i, j) and (side < 0 or (z >> i) & 1 == side))
                    for i, j, r in gaps
                )
                seq = take(0, d)
                h = []
                for k, v in Counter(seq).items():
                    xs = [s for s in unused[k] if s != chosen]
                    assert len(xs) >= v
                    h.extend((s, k) for s in xs[:v])
                return h

            ext = [witness(s) for s in (-1, 0, 1)]
            return [z, chosen, ext]

        out.append(
            {
                "opening": panel,
                "gaps": gaps,
                "typed": [solve(z, False) for z in [0, 48, 16, 32]],
                "memberships": [
                    solve(z, True) for z in sorted(cap) if cap[z] and unused[z]
                ],
            }
        )
    return out


if __name__ == "__main__":
    emit(run)
