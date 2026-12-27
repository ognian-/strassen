"""Every public tuple context under the three partial geometric observations."""

from collections import Counter, defaultdict

from ._compass import BOARDS
from ._tuplereads import (
    census,
    policy_map,
    shared,
    signature,
    totals,
    unpack,
    width,
)


def entry(m, t, F, q):
    fixed, tree, d, total = q
    return {
        "remaining": m,
        "context": t,
        "names": [unpack(x, m) for x in F],
        "masks": fixed,
        "tree": tree,
        "depth": d,
        "sum": total,
    }


def run(times, inputs):
    laws, frames, keys = census()
    policies, summary = policy_map(keys)
    depth = Counter()
    report = {}
    for (m, F), (_, _, d, _) in policies.items():
        depth[m, d - width(len(F))] += 1
    summary["adaptive_excess"] = sorted(depth.items())
    summary["cases"] = [[len(legal), spec] for legal, spec in laws]
    summary["columns"] = (
        "board observation legality remaining contexts longest rank fixed adaptive sums"
    )
    summary["sums"] = (
        "tuples rank truncated fixed worst_adaptive replay_adaptive private_addresses check_with_flag check_collisions worst_check pairs preorder_table"
    )
    choices = []
    minimum = {}
    controls = defaultdict(list)
    digest = []
    for g, L in sorted(frames.items()):
        kind, o, case, m = g
        if not case:
            controls[kind, o, m] = L
        n = len(L)
        tallies = [0] * 12
        W = K = D = 0
        C = 0
        for t, F in L:
            a = totals(m, F, policies)
            l = len(F)
            assert a[0] == l
            for i, z in enumerate(a):
                if i == 9:
                    tallies[i] = max(tallies[i], z)
                else:
                    tallies[i] += z
            C = max(C, l)
            if l >= 2:
                p = policies[m, F]
                k = p[0][0].bit_count()
                d = p[2]
                gaps = (
                    ("fixed", k - width(l)),
                    ("adaptive", d - width(l)),
                    ("saving", k - d),
                )
                for label, z in gaps:
                    rank = (-z, l, g, t)
                    if label not in minimum or rank < minimum[label]:
                        minimum[label] = rank
                        report[label] = [z, g, entry(m, t, F, p)]
                W = max(W, width(l))
                K = max(K, k)
                D = max(D, d)
            digest.append((g, t, F))
        choices.append([*g, n, C, W, K, D, tallies])
    # Incompatible minima even when all other public fields are held fixed.
    first = None
    for (kind, o, m), L in sorted(controls.items()):
        by = defaultdict(dict)
        for t, F in sorted(L, key=lambda row: (len(row[1]), row)):
            if len(F) < 2:
                continue
            p = policies[m, F]
            price = p[0][0].bit_count()
            # Hold the dictionary length, prefix and measurement type fixed.
            sub = by[len(F), t[0], t[1], price]
            for masks, (s, A) in sub.items():
                if not set(masks).intersection(p[0]):
                    key = (len(F), m, BOARDS.index(kind), o, t, s)
                    if first is None or key < first[0]:
                        first = (
                            key,
                            [
                                kind,
                                o,
                                entry(m, s, A, policies[m, A]),
                                entry(m, t, F, p),
                            ],
                        )
                    break
            sub.setdefault(p[0], (t, F))
    assert first
    installs = []
    for g, L in sorted(controls.items()):
        m = g[-1]
        one = shared(m, L)
        assert all(len({x & one["ties"][0] for x in F}) == len(F) for _, F in L)
        installs.append([*g, one])
    return {
        "summary": summary,
        "instances": len(digest),
        "ordered_digest": signature(digest),
        "witnesses": report,
        "disjoint": first[1],
        "shared": installs,
        "public": choices,
    }
