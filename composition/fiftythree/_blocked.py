"""The index-one schedules. Exact endpoint versus valid terminal stock."""

import json
from collections import Counter
from pathlib import Path
from subprocess import check_output

from ._inventory import target


def audit(work, cases, lang, bank, selector):
    from plan29_input import hydrate_bridge_node

    raw = json.loads(Path(__file__).with_name("_loans.json").read_text())

    def vec(x):
        return tuple(int(i in x) - int(-i in x) for i in range(1, 10))

    V = [lang.code(tuple(map(vec, r))) for r in raw["values"]]
    records = []
    suffix = {}
    common = set()
    early = set()
    goals = set()
    terminals = {}
    expected = Counter()
    standard = cases[0][1]
    # The first ordering has the two designated reads first.
    plus, minus = standard[6:8]
    starts = Counter()
    for idx, T, k, j, pair, v, h in cases:
        a, b = T.index(plus), T.index(minus)
        assert k == 1 and j == 2 and 6 <= a < b <= 15
        assert (
            T[:6] + tuple(op for op in T[6:] if op not in (plus, minus))
            == standard[:6] + standard[8:]
        )
        common.add((T[:6], pair, v, h))
        starts[a, b] += 1
        goal = target(lang.live, T)
        goals.add(goal)
        D = lang.dump(T, k, pair, v)
        w = [[i, n, V[x], V[y], V[z]] for i, n, x, y, z in raw["words"][str(idx)]]
        expanded, out, peak, perm, _ = lang.replay(T, k, lang.decodeorder(w))
        assert not perm and len(expanded) == len(w) + 16 and peak == 31
        assert (out == goal) == (b <= 12)
        early.add(tuple(map(tuple, w[:21])))
        number = terminals.setdefault(out, len(terminals))
        proof = bank.hydrate(list(expanded))
        assert max(proof["heights"]) == peak and selector(
            [hydrate_bridge_node(v) for v in proof["steps"]]
        )
        records.append([idx, a, b, len(w) // 2, peak, number])
        expected[b <= 12, peak] += 1
        if b not in suffix:
            payload = (
                D
                + f"{b}\n"
                + str(len(goal))
                + " "
                + " ".join(map(str, sorted(map(lang.code, goal))))
                + "\n"
            )
            got = check_output([work], input=payload, text=True).splitlines()
            assert got[0].startswith("closed") == (b >= 13)
            suffix[b] = [T[b:], got]
        assert suffix[b][0] == T[b:]
    assert starts == Counter(
        {(a, b): 1 for a in range(6, 15) for b in range(a + 1, 16)}
    )
    assert len(goals) == len(common) == len(early) == 1
    assert len(records) == len(raw["words"])
    forward = check_output([work], input=D + "0\n", text=True).splitlines()
    return {
        "front": forward,
        "back": [[b, suffix[b][1]] for b in sorted(suffix)],
        "repairs": records,
        "histogram": sorted(expected.items()),
        "endpoints": len(terminals),
    }
