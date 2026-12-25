"""Change the root of a parity word and of its permutation of marked positions."""

from collections import Counter
from itertools import product

from ..fiftytwo.histories import offset
from ._rings import diff, forget, material, template


def cycle(w):
    z = [i for i, b in enumerate(w) if b]
    p = list(range(len(w)))
    for i, j in zip(z, z[1:] + z[:1], strict=True):
        p[i] = j
    return tuple(p)


def frame(w):
    p = cycle(w)
    return sum((i - j) ** 2 for i, j in enumerate(p)), p[0] + p.index(0)


def recover(profile, s):
    n = len(profile)
    if not s:
        assert not any(profile)
        return [(0,) * n]
    change = []
    for i, v in enumerate(profile):
        t = profile[i - 1] - v
        assert t % (2 * n) == 0
        if t:
            change.append(((i - 1) % n, t // (2 * n)))
    if not change:
        assert n % s == 0
        return [tuple(int(i % (n // s) == a) for i in range(n)) for a in range(n // s)]
    change.sort()
    result = []
    for a in range(1, n + 1):
        gap = a
        U = []
        for (i, x), (j, _) in zip(change, change[1:] + change[:1], strict=True):
            gap += x
            length = (j - i) % n
            if gap <= 0 or length % gap:
                break
            U.extend((i + u) % n for u in range(0, length, gap))
        else:
            if len(U) == s:
                assert a == gap
                H = set(U)
                result.append(tuple(int(i in H) for i in range(n)))
    assert len(result) == 1
    return result


def spot(w):
    p = cycle(w)
    n = len(w)
    a, b, c = template(True)
    H = forget(diff(*material(p, [()] * n, True), 8))

    def ratio(V, D):
        j = min(D)
        assert not V.get(j, 0) % D[j]
        return V.get(j, 0) // D[j]

    rho = ratio(H, c) + 2 * ratio(H, b)
    F = forget(diff(*material(p, [(n + 2,)] + [()] * (n - 1), True), 7))
    assert ratio(F, a) % 2 == 0
    return (rho, ratio(F, a) // 2)


def run(times, inputs):
    hist = []
    counter = {}
    spotchecks = []
    for n in range(1, 17):
        profile = {}
        counts = Counter()
        worst = {}
        failures = Counter()
        nextval = {}
        for w in product((0, 1), repeat=n):
            s = sum(w)
            h = 3**s
            B = offset(w) % h
            W = w[1:] + w[:1]
            D = offset(W) % h
            rho, gamma = frame(w)
            t = tuple(
                sum((i - j) ** 2 for i, j in enumerate(cycle(w[k:] + w[:k])))
                for k in range(n)
            )
            assert t[0] == rho
            assert t[1 % n] - t[0] == (2 * n * (n - gamma) if gamma else 0)
            if n <= 5:
                assert spot(w) == (rho, gamma)
                if n == 5 and gamma:
                    spotchecks.append([w, rho, gamma])
            # Reconstruct a legal positive incoming integer for this word.
            u = (-offset(w)) * pow(h, -1, 1 << n) % (1 << n)
            x = u or 1 << n
            for b in w:
                assert x % 2 == b
                x = (3 * x + 1) // 2 if b else x // 2
            assert x % h == B * pow(2, -n, h) % h
            out = recover(t, s)
            assert w in out
            if len(out) == 1:
                counts["unique"] += 1
            else:
                counts["uniform"] += 1
                assert len(out) == n // s
            key = (s, t)
            profile[key] = profile.get(key, 0) + 1
            size = sum(offset(v) % h == B for v in out)
            worst[s] = max(worst.get(s, 0), size)
            # Add one designated extra occupied position only in the singleton case.
            sensor = frame(w + (1,))[1] if s == 1 else gamma
            assert bool(sensor) == bool(w[0])
            for name, key, value in (
                ("gamma", (s, B, gamma), D),
                ("sensor", (s, B, bool(sensor)), D),
                ("forward_rho", (s, B, rho), D),
                ("full", (s, B, t), D),
                ("back", (s, D, w[0], rho, gamma), B),
            ):
                old = nextval.setdefault((name, key), (w, value))
                if old[1] != value:
                    failures[name] += 1
                    counter.setdefault(name, [key, old, (w, value)])
        assert not failures["sensor"]
        assert all(
            number == 1 or (s and number == n // s and len(set(t)) == 1)
            for (s, t), number in profile.items()
        )
        for s, k in worst.items():
            size = 1
            if s and n % s == 0:
                period = 2 * 3 ** (s - 1)
                size = (n // s + period - 1) // period
            assert k == size
        hist.append(
            [
                n,
                len(profile),
                sorted(counts.items()),
                sorted(worst.items()),
                sorted(failures.items()),
            ]
        )
    return {"rows": hist, "first": counter, "spot": spotchecks}
