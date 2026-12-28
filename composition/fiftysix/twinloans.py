"""Price legal path exchanges on all ten labelled contests with two added loans."""

import json
from collections import Counter
from itertools import combinations, pairwise, permutations

from ..fiftyfour import _signed as s
from ..fiftyfour._legalorders import transition
from ..fortyseven.common import past


def schedules():
    # Path 0 through the sentinel. 1,2 via B. 3,4 from 0 to A. 5,6 return.
    found = Counter()
    accepted = []
    for noise in permutations((0, 1, 2, 3, 4)):
        for opposite in ((5, 6), (6, 5)):
            links = dict(zip((0, 1, 2, 5, 6, 3, 4), noise + opposite, strict=True))
            path = [0]
            while links[path[-1]]:
                path.append(links[path[-1]])
            if len(path) < 7:
                continue
            bits = tuple(int(x in (1, 2)) for x in path if x in (1, 2, 3, 4))
            found[bits] += 1
            if (
                opposite == (5, 6)
                and path.index(1) < path.index(2)
                and path.index(3) < path.index(4)
            ):
                accepted.append(bits)
    assert (
        found.total() == 48
        and len(accepted) == len(found) == 6
        and set(found.values()) == {8}
    )
    return sorted(accepted)


def operations(A, B):
    chains = []
    for v, w in (A, B):
        k, sign, x, y, z = v
        assert sign == 2
        chains.append(((v, (k, 1, z, x, y)), (v, w)))
    return chains


def layout(steps, chains):
    count = Counter()
    jobs = []
    for x in steps:
        jobs.extend(chains[x][count[x]])
        count[x] += 1
    return jobs


def probe(T, slot, window):
    k, H, D = slot
    want, give = s.sides(T[k])
    endpoints = []
    for pattern in (
        (0, 1, 2, 3),
        (0, 2, 1, 3),
        (2, 0, 1, 3),
        (2, 0, 3, 1),
        (2, 3, 0, 1),
    ):
        h, d = set(H), Counter(D)
        hits = []
        for j, i in enumerate(pattern):
            q = window[i][1:]
            if set(want) <= h and not set(map(s.column, give)).intersection(
                map(s.column, h)
            ):
                hits.append(j)
                assert q[0] == 1
            if q[0] == 2:
                assert not set(want) <= h
            h, d = transition(h, d, *q)
        assert hits == ([] if pattern in ((0, 1, 2, 3), (2, 3, 0, 1)) else [2])
        endpoints.append((h, d))
    assert endpoints.count(endpoints[0]) == 5


def compare(P, base, offset, chains):
    slots = {}
    orders = {}
    for steps in schedules():
        window = layout(steps, chains)
        W = base[:offset] + window + base[offset + 4 :]
        assert not s.ledger(W)
        result = s.history(*P, W)
        assert result["peak"] == 31
        if not slots:
            final = result["terminal"]
        assert final == result["terminal"]
        slots[steps] = result["slots"][offset : offset + 9]
        orders[steps] = window
    prev = None
    for v in slots:
        shape = tuple(i for x in v for i in (0, x + 1)) + (0,)
        key = Counter(pairwise(shape))
        if prev is not None:
            assert key == prev
        prev = key
    events = []
    for v, w in combinations(slots, 2):
        bad = [i for i in range(4) if v[i] != w[i]]
        if len(bad) != 2 or bad[0] + 1 != bad[1]:
            continue
        pos = 2 * bad[0]
        x = slots[v]
        y = slots[w]
        assert x[pos] == y[pos] and x[pos + 4] == y[pos + 4]
        probe(P[2], x[pos], orders[v][pos : pos + 4])
        change = [
            [int(x[i][j] != y[i][j]) for i in range(pos + 1, pos + 4)] for j in (2, 1)
        ]
        assert change[0] == [1, 0, 1]
        events.append([list(v), list(w), pos, change[1]])
    assert len(events) == 6
    return events


def run(times, inputs):
    S = past(54, "stock")
    previous = past(54, "signedorder")["words"]
    words = s.source()
    p = json.loads(s.FILE.read_text())
    out = []
    for name in ("508", "509", "539", "565"):
        k = int(name)
        P = s.from_inputs(S["inputs"], k)
        W, _ = s.insert(words[k], p["circuits"][name], p["pairs"])
        for g in previous[name]["groups"]:
            if not g.get("flips"):
                continue
            start = g["start"]
            U = [W[start + i] for i in g["common"]]
            base = W[:start] + U + W[start + len(U) :]
            for off, group, _ in g["flips"]:
                assert g["common"][off : off + 4] == group
                chains = operations(U[off : off + 2], U[off + 2 : off + 4])
                out.append(
                    [k, start, off, group, compare(P, base, start + off, chains)]
                )
    assert len(out) == 10
    return {"orders": schedules(), "updates": out}
