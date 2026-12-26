"""The earlier LII graph. Check all three-term batches and the complete schedules."""

import json
from collections import defaultdict, deque
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftythree._loads import packed, physical
from ..fiftythree.barriers import dominance, large, loads
from ..fiftytwo._torus import graph
from ..fiftytwo.robust import check, indices, parts, three
from ._batchcuts import prices


def floor(E, A, J):
    # Enumerate reachable prefixes at 15. The last five calls are free.
    from ..fiftythree._loads import table

    fee = table(A[0])[0]
    reach = {0: [0] * len(A)}
    front = [0]
    counts = [0] * (len(E) + 1)
    for x in front:
        counts[x.bit_count()] += 1
        P = reach[x]
        charge = sum(fee[p] for p in P)
        for e, (i, j, c) in enumerate(E):
            y = x | 1 << e
            if y in reach:
                continue
            u, v = P[i], P[j]
            if charge - fee[u] - fee[v] + J[u, v, c] > 15:
                continue
            Q = P[:]
            Q[i] |= 1 << c
            Q[j] |= 1 << c
            reach[y] = Q
            front.append(y)
    assert not any(counts[-6:])
    return counts


def stock(sides, E, p):
    return [t for _, q in parts(sides, E) for t in three(len(sides), q)[p][0]]


def expand(T, n, paid, E):
    # Disjoint output halves retain identical inputs. The unique edge
    # product is identified in the uncompressed tensor before splitting.
    slots = defaultdict(deque)
    remaining = {E[i][:2] for i in paid}
    for x, y, z in T:
        I = tuple(sorted({i % (4 * n) // 4 for i in indices(z)}))
        if I in remaining:
            remaining.remove(I)
            for i in I:
                v = sum(1 << j for j in indices(z) if j % (4 * n) // 4 == i)
                slots[packed(v, n)].append((x, y, v))
        else:
            slots[packed(z, n)].append((x, y, z))
    assert not remaining
    return slots


def audit(T, n, paid, E, W, w):
    slots = expand(T, n, paid, E)
    U = tuple(slots[t].popleft() for t in W)
    assert len(U) == len(T) + len(paid) and not any(slots.values())
    check((4 * n, 2, 3), U)
    H = list(loads([t[2] for t in U]))
    assert H == list(loads(W))
    bill = [x + min(w - i % w, len(U) - i) for i, x in enumerate(H)]
    return [
        len(U),
        max(H),
        max(bill),
        [i for i, v in enumerate(bill) if v == max(bill)],
    ]


def build(td):
    c = Path(__file__).with_name("batchcuts.cpp")
    u = Path(td) / "cuts"
    check_output(["g++", "-O3", "-std=c++17", str(c), "-o", str(u)])
    return u


def run(times, inputs):
    seeds = json.loads(Path(__file__).with_name("_triple_orders.json").read_text())
    perms = {(p, d): Q for p, d, Q in seeds}
    assert len(perms) == 6
    R = []
    with TemporaryDirectory() as d:
        exe = build(d)
        big = Path(d) / "big"
        src = Path(__file__).parent.parent / "fiftythree" / "barriers.cpp"
        check_output(["g++", "-O3", "-std=c++20", str(src), "-o", str(big)])
        for p in range(3):
            A = physical(*graph(1), p)
            ties = dominance(p, A)
            J, S, bad, counts = prices(exe, A, 3)
            proof = floor(graph(1)[1], A, J)
            W = physical(*graph(2), p)
            assert W == [A[0]] * 16 + [A[4]] * 16
            log = large(big, W, graph(2)[1], False, 23, batches=J)
            assert log[0][0][:2] == [23, 0] and not any(log[0][0][-5:])
            assert log[0][1][:2] == [24, 1]
            inst = []
            for size in [1, 2]:
                sides, E = graph(size)
                n = len(sides)
                T = stock(sides, E, p)
                q = perms[p, size]
                assert sorted(q) == list(range(len(T)))
                B = sorted(packed(z, n) for x, y, z in T)
                seq = [B[j] for j in q]
                heights = audit(T, n, [], E, seq, 3)
                assert heights[2] == 8 * size + 8
                inst.append(heights)
            R.append(
                {
                    "policy": p,
                    "joint": sorted(J.items()),
                    "half": sorted(S.items()),
                    "exception": bad,
                    "tuples": counts,
                    "prefixes": proof,
                    "large": log,
                    "graphs": inst,
                    "choices": ties,
                }
            )
    return {"results": R}
