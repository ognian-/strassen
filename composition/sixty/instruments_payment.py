"""Charged interventions at three distinct stations under arbitrary reported erasures."""

import argparse
import json
from collections import Counter
from functools import cache
from pathlib import Path

from composition.sixty.instruments_return import CLASSES, P, U, direct, mark


def run():
    base = tuple((q, m, 0) for m, q in direct(P).items())
    short = tuple((q, m, 1) for m, q in direct([6, 10]).items())
    far = tuple(sorted((q, m, 2) for m, q in direct([30]).items()))
    K = 1 << len(far)
    options = {
        q: sum(1 << j for j in range(K) if j >> i & 1)
        for i, (q, _, _) in enumerate(far)
    }
    full = (1 << K) - 1

    def moves(a, b, h, times):
        n = a.bit_count()
        weight = (h + 1) * n + b.bit_count()
        for q, m, k in base + (short + far if times >> (h - 1) & 1 else ()):
            split = (h - 1) * (a & m).bit_count() + (b & m).bit_count() + n
            if max(split, weight - split) > 1 << (h - 1):
                continue
            if not (a | b) & m or not (a | b) & ~m:
                continue
            rem = 0 if k else (times & ((1 << (h - 1)) - 1))
            yield (
                k,
                q,
                (a & m, (b & m) | (a & ~m), h - 1, rem),
                (a & ~m, (b & ~m) | (a & m), h - 1, rem),
            )

    @cache
    def win(a, b, h, times):
        if (a | b).bit_count() <= 1:
            return full
        if (h + 1) * a.bit_count() + b.bit_count() > 1 << h:
            return 0
        if times and win(a, b, h, 0):
            return full
        out = [0, 0, 0]
        for k, q, l, r in moves(a, b, h, times):
            if out[k] == full:
                continue
            u = win(*l)
            if u:
                out[k] |= u & win(*r) & options.get(q, full)
            if out[0] == full:
                return full
        return out[0] | (out[1] & out[2])

    def build(a, b, h, times, menu):
        if (a | b).bit_count() <= 1:
            return (a | b).bit_length() - 1
        found = {}
        for k, q, l, r in moves(a, b, h, times):
            if (
                k not in found
                and (win(*l) & win(*r) & options.get(q, full)) >> menu & 1
            ):
                found[k] = [q, build(*l, menu), build(*r, menu)]
                if not k:
                    return found[0]
                if len(found) == 2:
                    return [found[1], found[2]]
        raise ValueError("uncovered node")

    @cache
    def general(a, b, h, stock, e):
        if (a | b).bit_count() <= 1:
            return full
        if (h + 1) * a.bit_count() + b.bit_count() > 1 << h:
            return 0
        if win(a, b, h, 0):
            return full
        if not stock:
            return 0
        result = 0
        if e:
            already = general(a, b, h, stock, False)
        for k, q, l, r in moves(a, b, h, (1 << h) - 1):
            nxt = stock
            if k:
                z = 1 << (6, 10, 30).index(q[0])
                if not stock & z:
                    continue
                nxt ^= z
            need = options.get(q, full) & ~result
            if not need:
                continue
            if e:
                need &= already if not k else general(a, b, h, nxt, False)
            if not need:
                continue
            u = need & general(*l[:3], nxt, e)
            if u:
                result |= u & general(*r[:3], nxt, e)
            if result == full:
                break
        return result

    amount = general(U, 0, 9, 7, True)
    good = [v for v in range(K) if amount >> v & 1]
    k = min(map(int.bit_count, good))
    sols = [v for v in good if v.bit_count() == k]
    assert sols == [8] and far[3][0] == (30, -4)
    one = sols[0]

    def make(a, b, h, stock, e):
        if (a | b).bit_count() <= 1:
            return (a | b).bit_length() - 1
        for k, q, l, r in moves(a, b, h, (1 << h) - 1):
            nxt = stock
            if k:
                z = 1 << (6, 10, 30).index(q[0])
                if not stock & z:
                    continue
                nxt ^= z
            if not (options.get(q, full) >> one) & 1:
                continue
            kids = [(*l[:3], nxt, e), (*r[:3], nxt, e)]
            if e:
                kids.append((a, b, h, nxt, False))
            if all(general(*v) >> one & 1 for v in kids):
                return [q, *(make(*v) for v in kids)]
        raise ValueError("uncovered")

    play = make(U, 0, 9, 7, True)
    repeated = sum(1 << (1 << i) for i in range(len(far)))

    @cache
    def unrestricted(a, b, h):
        if (a | b).bit_count() <= 1:
            return repeated
        if not h or (h + 1) * a.bit_count() + b.bit_count() > 1 << h:
            return 0
        if win(a, b, h, 0):
            return repeated
        ans = 0
        for k, q, l, r in moves(a, b, h, (1 << h) - 1):
            if k == 1:
                continue
            need = options.get(q, full) & repeated & ~ans
            if not need:
                continue
            u = need & unrestricted(*l[:3])
            if u:
                ans |= u & unrestricted(*r[:3])
            if ans == repeated:
                break
        return ans

    misses = unrestricted(U, 0, 9)
    assert misses == 0
    menu_counts = sorted(Counter(map(int.bit_count, good)).items())
    records = []
    for times in (list(range(1, 10)), [5, 6], [6, 7, 8]):
        mask = sum(1 << (9 - t) for t in times)
        amount = win(U, 0, 9, mask)
        good = [v for v in range(K) if amount >> v & 1]
        k = min(map(int.bit_count, good), default=None)
        sols = [v for v in good if v.bit_count() == k]
        tree = build(U, 0, 9, mask, sols[0]) if sols else None
        records.append(
            {
                "dates": times,
                "counts": sorted(Counter(map(int.bit_count, good)).items()),
                "minimal": sols,
                "tree": tree,
            }
        )
    assert records[0]["tree"]
    return {
        "tree": play,
        "sufficient": menu_counts,
        "single": [one],
        "unlimited": misses,
        "prices": records,
        "levels": [q[1] for q, _, _ in far],
        "states": win.cache_info().currsize,
    }


def verify(tree):
    paths = Counter()
    for i, x in enumerate(CLASSES):
        for loss in range(11):
            for wrong in range(10):
                h = tree
                stations = []
                delivered = 0
                for t in range(1, 11):
                    if isinstance(h, int):
                        break
                    j, r = h[0]
                    if j not in P:
                        assert j in (6, 10, 30) and j not in stations
                        if j == 30:
                            assert r == -4
                        stations.append(j)
                    if t == loss:
                        h = h[3]
                    else:
                        delivered += 1
                        h = h[1 if (mark(x, j) == r) != (delivered == wrong) else 2]
                assert h == i and delivered <= 9
                paths[tuple(stations)] += 1
    return sorted(paths.items())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    opt = parser.parse_args()
    data = run()
    data["paths"] = verify(data["tree"])
    opt.out.write_text(json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n")
