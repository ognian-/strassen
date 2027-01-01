"""Two literal withdrawals from an 80-address parity installation."""

import json
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from ..sixtyfour.fresh import check_prime, solve
from ..sixtytwo.jones import ADVANCED, WORDS, mask
from ._write import emit


def bits(w):
    while w:
        yield (w & -w).bit_length() - 1
        w &= w - 1


def coefficients(base):
    piv = {}

    def reduce(x):
        v = 0
        while x and x.bit_length() in piv:
            t, w = piv[x.bit_length()]
            x ^= t
            v ^= w
        return x, v

    for j, w in enumerate(base):
        x, v = reduce(mask(w))
        if x:
            piv[x.bit_length()] = x, v ^ (1 << j)
    assert len(piv) == 70
    out = [0] * 80
    for i, w in enumerate(WORDS):
        x, v = reduce(mask(w))
        assert not x
        for j in bits(v):
            out[j] |= 1 << i
    return out


def inspect(extra, targets):
    base = [w[1:] for w in ADVANCED] + ["o0123", "o4567"] + extra
    _, kernel = solve([mask(w) for w in base])
    col = [sum((x >> i & 1) << j for j, x in enumerate(kernel)) for i in range(80)]
    assert len(set(col)) == 80 and 0 not in col
    r = coefficients(base)
    pairs = defaultdict(list)
    for i, j in combinations(range(80), 2):
        pairs[col[i] ^ col[j]].append((i, j))
    both = defaultdict(list)
    single = [[] for _ in base]
    for ps in pairs.values():
        for (i, j), (k, l) in combinations(ps, 2):
            if j >= k:
                continue
            u = r[i] ^ r[j] ^ r[k] ^ r[l]
            for a, b in combinations([i, j, k, l], 2):
                both[a, b].append(u)
            for a in (i, j, k, l):
                single[a].append(u)
    universe = (1 << len(WORDS)) - 1
    allowed = universe ^ sum(1 << WORDS.index(w) for w in set(base))
    counts = Counter()
    for i, j in combinations(range(80), 2):
        take = allowed
        for h in both[i, j]:
            take &= h
            if not take:
                break
        key = str(int(i >= 72) + int(j >= 72))
        counts[key + ".pairs"] += 1
        counts[key + ".first"] += take.bit_count()
        for a in bits(take):
            take ^= 1 << a
            t = take
            for h in single[i] + single[j]:
                if not (h >> a & 1):
                    t &= h
                if not t:
                    break
            for b in bits(t):
                counts[key + ".binary"] += 1
                W = [w for k, w in enumerate(base) if k not in (i, j)] + [
                    WORDS[a],
                    WORDS[b],
                ]
                targets.append(W)
    return {
        "extra": extra,
        "counts": dict(counts),
        "fewest": min(map(len, both.values())),
        "single": min(map(len, single)),
    }


def run():
    roots = json.loads(
        (Path(__file__).parents[2] / "artifacts/campaign64/uneven.json").read_text()
    )["valid"][1]
    targets = []
    data = [inspect(t, targets) for t in roots]
    control = [check_prime(w, 3) for w in targets[:20]]
    return {
        "data": data,
        "winners": len(targets),
        "first": targets[:20],
        "tested": control,
    }


if __name__ == "__main__":
    emit(run)
