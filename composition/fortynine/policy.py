"""One exact ready-bit experiment on the two masks of the first collision."""

from random import Random

from ..fortysix.compiler import c, graph, plan
from .common import past


def run(times, inputs):
    P = plan(past(45, "third")["cases"][1874][1:])
    full, L, E, V = graph(P)
    p = list(range(1, 67))
    Random(2).shuffle(p)
    order = sorted(p, key=lambda j: p[j - 1])

    def label(m):
        z = L(m)
        return tuple(min(3, z[i]) for i in order if i in z), sum(
            i for i in z if z[i] == 1
        ) % 2

    def charge(m):
        return sum(max(0, len(L(m)) - k) for k in (14, 15))

    def good(m):
        return {i: y for i, y in E(m) if V(y)[2] + charge(m) == V(m)[2]}

    targets = (139481604498626969600, 139481604498634309632)
    paths = {full: (0, ())}
    while targets[0] not in paths:
        new = {}
        for m, (v, path) in paths.items():
            for i, y in E(m):
                if not any(t & y == t for t in targets):
                    continue
                step = (v + charge(m), path + (i,))
                if y not in new or step < new[y]:
                    new[y] = step
        assert new
        paths = new
    a, b = targets
    assert label(a) == label(b)
    rows = []
    for move in sorted(good(a).keys() & good(b).keys()):
        x, y = good(a)[move], good(b)[move]
        bits = sorted(dict(E(x)).keys() ^ dict(E(y)).keys())
        suffix = []
        for m in targets:
            v, path = paths[m]
            rest = [move]
            u = good(m)[move]
            while u:
                i = min(good(u))
                rest.append(i)
                u = good(u)[i]
            c.replay(P, list(path) + rest)
            suffix.append([v, V(m)[2], path, rest])
        rows.append([move, label(x) == label(y), bits, suffix])
    return rows
