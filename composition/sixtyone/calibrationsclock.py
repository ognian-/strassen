"""LXI. A sign-law cut, irreversible job prefixes and honest durations."""

from fractions import Fraction

from ..fiftynine.cohort import slab
from ..fiftyseven.calibrations_clock import t, window
from .calibrations import old, save


def best(t0, n, k):
    # For 0<j<k put all j visits as late as possible in the prefix.
    # For j=k include every minimum-span start. All other pairs are dominated.
    p = set()
    for j in range(max(0, k + t0 - n), min(k, t0) + 1):
        m = n + 1 - k
        if not j:
            p.add((m - t0, m))
        elif j < k:
            p.add((m - t0 + j, t0 - j + 1))
        else:
            p.update((m - z, z + 1) for z in range(t0 - j + 1))
    u = max(map(min, p))
    v = Fraction(u)
    for i, (a, b) in enumerate(sorted(p)):
        for c, d in sorted(p)[i + 1 :]:
            if (a - b) * (c - d) >= 0:
                continue
            v = max(v, Fraction(a * d - b * c, a - b - c + d))
    assert u == max(m - t0, (m + 1) // 2)
    assert v == m - Fraction((m - 1) * min(t0, m - 1), m - 1 + min(t0, m - 1))
    return [u, str(v)]


def run():
    b = window()
    slab(b)
    assert b["guards"]()
    V = t.jobs()
    early = [j for j, U in enumerate(V) if U[:20] == V[1][:20]]
    assert sorted(t.EARLY) == early
    n, k = len(V), len(early)
    assert (n, k) == (134, 9)
    capped = old(60, "calibrationsclock")
    size = n + 1
    schedules = [best(t0, n, k) for t0 in range(size)]
    q = {
        "forward": n - max(early),
        "backward": min(early) + 1,
        "booked": n + 1 - k,
        "one": schedules[1][0],
        "blind": schedules[-1][0],
        "blind_lottery": Fraction(schedules[-1][1]),
    }

    def bounds(p):
        a, b = p["duration"][0], p["duration"][-1]
        return {
            name: [
                str((x * (aa - bb) + size * bb) / Fraction(size))
                for aa, bb in zip(a, b, strict=True)
            ]
            for name, x in q.items()
        }

    return {
        "size": n,
        "early": early,
        "schedule": schedules,
        "cuts": {k: str(x) for k, x in q.items()},
        "scale": capped["scale"],
        "prices": {p["cap"]: bounds(p) for p in capped["panels"]},
    }


if __name__ == "__main__":
    save(run())
