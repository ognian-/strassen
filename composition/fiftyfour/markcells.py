"""Every simultaneous optimum set. Independently audit the elimination census."""

from collections import Counter
from hashlib import sha256

from ..fiftythree.marksprice import menus
from ..fortyseven.common import get
from ._markcells import cells, dot
from ._marks import classes, reach, tariff
from .markcones import summarize


def run(times, inputs):
    result = []
    proofs = get("markcones", inputs)
    for (P, R), U in zip(menus(), proofs):
        zeros = Counter()
        gain = Counter()
        sets = Counter()
        groups = Counter()
        census = Counter()
        special = {}
        hist = Counter()
        digest = sha256()
        for B, (*count, T) in classes(P, R).items():
            how = sum(count)
            H, c, r = cells(B)
            census.update(
                {"coordinates": r, "subcones": c, "classes": len(H), "requests": how}
            )
            data = tuple(tuple(tariff(a, m) for a in B) for m in range(3))
            padded = sum(1 << j for j, t in enumerate(B) if t[-1] + t[-2])
            masks = [0, 0, 0]
            pad = [False] * 3
            options = set()
            disjoint = False
            can_switch = False
            for key, point in H.items():
                a, b, z, k = key
                x = []
                for j, F in enumerate(data):
                    q = key[j]
                    masks[j] |= q
                    pad[j] |= not bool(q & ~padded)
                    C = [dot(g, point) for g in F]
                    fee = min(C)
                    assert q == sum(1 << e for e, v in enumerate(C) if v == fee)
                    x.append(fee)
                assert point[0] > 0 and bool(point[3]) == bool(k)
                assert x[0] >= x[1] >= x[2]
                options.add((x[0] > x[1], x[1] > x[2]))
                disjoint |= not (a & b)
                switch = not (a & b or b & z or a & z)
                can_switch |= switch
                tags = []
                if switch:
                    tags.append("separated")
                if switch and max(a.bit_count(), b.bit_count(), z.bit_count()) == 1:
                    tags.append("three")
                if x[0] == x[1] and a != b:
                    tags.append("tie_only")
                if (
                    min(a.bit_count(), b.bit_count(), z.bit_count()) > 1
                    and len({a, b, z}) == 3
                ):
                    tags.append("three_ties")
                for tag in tags:
                    special.setdefault(tag, [T, key, point, x])
                if k == 0:
                    assert a == b == z
                for m, y in enumerate((a, b, z)):
                    groups[m, y.bit_count()] += how
            live, forced, gains, diff = summarize(B)
            assert tuple(masks) == live and tuple(pad) == forced and disjoint == diff
            assert gains == tuple(map(any, zip(*options))) + (len(options) > 1,)
            digest.update(repr((B, sorted(H))).encode())
            sets[len(H)] += how
            gain[sum(1 << (2 * int(a) + int(b)) for a, b in options)] += how
            for j, n in enumerate(count):
                if n:
                    hist[j, int((1, 1) in options), int(can_switch)] += n
            if int((1, 1) in options):
                zeros[int(can_switch)] += how
        assert U["N"] == census["requests"]
        result.append(
            {
                "P": P,
                "audit": census,
                "tie_sizes": sorted(groups.items()),
                "classes": sorted(sets.items()),
                "bill_patterns": sorted(gain.items()),
                "by_edit": sorted(hist.items()),
                "both": sorted(zeros.items()),
                "examples": special,
                "digest": digest.hexdigest(),
            }
        )
        reach.cache_clear()
    return result
