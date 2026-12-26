"""Global one-bit protection under all choices of splits and all legal live presets."""

from collections import Counter

from ._armdamage import spectrum
from ._dispatch import Station


def run(times, inputs):
    p = Station()
    C, Z, groups = spectrum(p)
    assert sum(m for n, w, m in C if n == 1010) == 2**20
    front = []
    for b in range(1010, p.base + 1):

        def harmed(row, b=b):
            n, H, _, _ = row
            return sum(n + u > b for u in H)

        d = min(harmed(r) for r in Z if r[0] <= b)
        count = sum(r[2] for r in Z if r[0] <= b and harmed(r) == d)
        n, H, _m, K = min(r for r in Z if r[0] <= b and harmed(r) == d)
        J = frozenset(K)
        Y = p.active(J)
        assert p.audit(J, Y) == n
        harms = p.harm(J, Y)
        assert tuple(u for u, r in harms if u) == H
        watch = []
        for u, r in harms:
            assert p.audit(J, Y - {r}) == n + u
            if n + u > b:
                watch.append(r)
        assert len(watch) == d
        front.append([b, d, count, n, K, watch])
    robust = Counter()
    for n, w, c in C:
        robust[n + w] += c
    return {
        "components": groups,
        "settings": C,
        "groups": Z,
        "robust": sorted(robust.items()),
        "protected": front,
        "checks": p.audit.cache_info().currsize,
    }
