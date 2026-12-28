"""Independent physical boards and a common deadline."""

from functools import cache
from tempfile import TemporaryDirectory

from ..fiftysix import highroute as hr
from ..fortyseven.common import get, past
from ._queries import batch
from .crossing import COMBINED, inputs_for_five
from .warning import certify, robust

REQUIRES = ("crossing", "insured", "erased")

# A lower point is a successful test, with integer replay. At an
# upper point the suffix enumeration must finish with zero hits.
PAID = ((18, 37), (19, 37), (22, 38), (23, 38), (11, 36))


def trace(w):
    # Occurrence counters plus the latest earlier dependent occurrences
    # determine the full order on every pair of dependent letters.
    count = {}
    adj = []
    for a in w:
        j = count.get(a, 0) + 1
        count[a] = j
        for b, k in count.items():
            if (a - b) % 16 in (1, 8, 15):
                adj.append(((b, k), (a, j)))
    return tuple(sorted(count.items())), tuple(sorted(adj))


def representatives(words, k):
    orbit = set()
    out = []
    for w in words:
        cut = 65535 - sum(1 << j for j in set(w))
        if (trace(w[:k]), cut) in orbit:
            continue
        out.append((w, cut))
        for s in (-1, 1):
            for i in range(16):
                q = sum(1 << ((i + s * b) % 16) for b in range(16) if cut >> b & 1)
                orbit.add((trace([(i + s * a) % 16 for a in w[:k]]), q))
    return out


def correct(rows, w):
    # A Q-optimal board can serve Z in two more swaps at every endpoint.
    assert hr.trial_record(w, rows)[0] == 2
    _, p, h = hr.trail(w, rows, 13)
    parity = past(56, "highroute")["census"]["missing"][0][0]
    for i in range(15):
        u, d = hr.next_step(p, i, h[-1])
        if d > 13:
            continue
        for j in range(15):
            v, z = hr.next_step(u, j, d)
            if z <= 13:
                a = hr.observe(v, j, rows)
                if hr.hit(a, parity):
                    return (*w, i, j)
    raise AssertionError


def example(rows, w, r, k, fee):
    w, r = tuple(w), tuple(r)
    assert len(w) == 32 and len(r) == fee and w[:k] == r[:k]
    z = correct(rows, tuple(w)) if k > 4 else COMBINED[:33]
    assert tuple(z[:k]) == tuple(w[:k]) and certify(rows, [z])
    assert robust(rows, [r])
    return {"k": k, "Q": w, "Z": z, "robust": r}


@cache
def gain(available, budget, alpha):
    # Allocate the excess of the most expensive client among the
    # boards that are still optimal for Q.
    if not available or not budget:
        return available * alpha[0]
    return max(
        a + gain(available - 1, budget - j, alpha)
        for j, a in enumerate(alpha)
        if j <= budget
    )


def latest(n, e, alpha):
    assert 0 <= e <= n
    return 33 * e + gain(n - e, e, tuple(alpha))


def last(n, alpha):
    return next(e for e in range(n + 1) if latest(n, e, alpha) >= 32 * n)


def product(alpha):
    return [
        [n, [latest(n, e, alpha) for e in range(n + 1)], last(n, alpha)]
        for n in range(1, 37)
    ]


def detail(rows, inputs, reports):
    old = get("crossing", inputs)
    q = old["Q"]
    cases = get("insured", inputs)["cases"]
    ends = get("erased", inputs)["ends"]
    data = [example(rows, q, list(COMBINED), 4, 35)]
    j, r = min(((j, e[1]) for j, e in enumerate(cases) if e[0] == 2 and len(e[1]) == 7))
    w = ends[j // 2]["word"]
    data.append(example(rows, w, w + r, 32, 39))
    profiles = []
    for (k, fee), (meta, hits) in zip(PAID, reports, strict=True):
        assert meta[:2] == [k, fee] and meta[6] in ("complete", "hit")
        profiles.append(meta)
        if hits:
            data.append(example(rows, *hits[0], k, fee))
        else:
            assert meta[6] == "complete"
    data.sort(key=lambda d: d["k"])
    assert [a["k"] for a in data] == [4, 18, 22, 32]
    d0 = product((28, 32))
    lower = product((4, 4, 18, 22, 32))
    upper = product((4, 10, 18, 22, 32))
    for (n, _, first), (_, _, a), (_, _, b) in zip(d0, lower, upper, strict=True):
        assert first == (4 * n + 8) // 9
        assert a == b == (7 * n + 8) // 9 + int(n % 18 == 9)
    return {
        "trials": profiles,
        "attained": data,
        "two": d0,
        "three_lower": lower,
        "three_upper": upper,
    }


def run(times, inputs):
    rows, words, _ = inputs_for_five()
    with TemporaryDirectory() as d:
        reports = [
            next(batch(d, representatives(words, k), [(k, b, 2, 13, 800_000_000, 4)]))
            for k, b in PAID
        ]
    return detail(rows, inputs, reports)
