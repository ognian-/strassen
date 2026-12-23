"""Price, replay and common optimal moves on the same live-mask graph."""

from collections import Counter, defaultdict
from random import Random

from ..fortyeight.compiler import programs
from ..fortysix.compiler import graph, plan
from .common import past


def audit(program, seed):
    full, L, E, V = graph(program)
    p = list(range(1, 67))
    Random(seed).shuffle(p)
    order = sorted(p, key=lambda i: p[i - 1])
    layers = [{full}]
    labels = {}
    moves = {}
    good = {}
    for t in range(49):
        following = set()
        for m in layers[t]:
            live_counts = L(m)
            edges = dict(E(m))
            moves[m] = edges
            following.update(edges.values())
            charge = sum(max(0, len(live_counts) - k) for k in (14, 15))
            good[m] = frozenset(
                i
                for i, y in edges.items()
                if V(m)[2] < 999 and V(m)[2] == charge + V(y)[2]
            )
            labels[m] = (
                tuple(min(3, live_counts[i]) for i in order if i in live_counts),
                sum(i for i in live_counts if live_counts[i] == 1) % 2,
            )
        layers.append(following)

    log = Counter()
    examples = {}
    for layer in layers:
        groups = defaultdict(list)
        for m in sorted(layer):
            if V(m)[2] < 999:
                groups[labels[m]].append(m)
        for g in groups.values():
            if len(g) < 2:
                continue
            log["classes"] += 1
            from functools import cache

            @cache
            def distinguish(G):
                if len(G) < 2:
                    return (0, G)
                if len({frozenset(moves[m]) for m in G}) < len(G):
                    return (99, ())
                result = (99, ())
                for j in sorted(set.union(*(set(moves[m]) for m in G))):
                    A = [m for m in G if j in moves[m]]
                    B = [m for m in G if j not in moves[m]]
                    if A and B:
                        p, q = distinguish(tuple(A)), distinguish(tuple(B))
                        if 1 + max(p[0], q[0]) < result[0]:
                            result = (1 + max(p[0], q[0]), (j, p, q))
                            if result[0] == (len(G) - 1).bit_length():
                                break
                return result

            common = sorted(frozenset.intersection(*(good[m] for m in g)))
            if not common:
                continue
            log["common"] += 1
            for free in (False, True):
                choices = []
                for j in common:
                    subs = defaultdict(list)
                    for m in g:
                        v = moves[m][j]
                        subs[labels[v] if free else ()].append(v)
                    splits = [distinguish(tuple(G)) for G in subs.values()]
                    choices.append((max(t[0] for t in splits), j, splits))
                depth, j, tree = min(choices)
                key = ("observe" if free else "blind") + str(depth)
                log[key] += 1
                if key not in examples or g == [
                    139481604498626969600,
                    139481604498634309632,
                ]:
                    paths = []
                    for m in g:
                        u = moves[m][j]
                        path = [j]
                        while u:
                            i = min(good[u])
                            path.append(i)
                            u = moves[u][i]
                        paths.append([m, V(m)[2], path])
                    examples[key] = [paths, tree]
    return [seed, V(full)[2], dict(log), examples]


def solve(row):
    j, p, _ = row
    return [j, [audit(p, s) for s in (2, 3)]]


def run(times, inputs):
    from multiprocessing import Pool

    ref = plan(past(45, "third")["cases"][1874][1:])
    with Pool(3) as pool:
        return pool.map(solve, [("1874", ref, None), *programs()])
