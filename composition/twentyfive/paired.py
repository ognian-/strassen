"""Minimum common corrections on eight vertices of each retained cut."""

from .common import get, XXIII
from ..twentyfour.paired import inverse, lift, rank3


def solve(projection, frames, strict):
    source = [[[(x & y).bit_count() for y in B] for x in projection] for B in frames]
    ranks = list(map(rank3, source))
    candidates = []
    for j in range(17):
        for i in range(64):
            mask = sum(((B[j] >> i) & 1) << h for h, B in enumerate(frames))
            if mask != 255 if strict else not mask:
                continue
            v = tuple((x >> i) & 1 for x in projection)
            if any(v):
                candidates.append((j, i, mask, v))

    def change(a, z, e):
        j, _, _, v = candidates[z]
        return [r[:j] + [r[j] + 256 * e * t] + r[j + 1 :] for r, t in zip(a, v)]

    # For any column set S, all attainable matrices have rank <=
    # 17-|S| + dim span(A_S and every allowed correction on S).
    if max(ranks) > 17:
        raise AssertionError
    for h, (a, r) in enumerate(zip(source, ranks)):
        if r == 17:
            continue
        movable = sorted({j for j, i, mask, v in candidates if mask >> h & 1})
        fixed = sorted(set(range(17)) - set(movable))
        for sub in [(), tuple(movable), *((j,) for j in movable)]:
            cols = fixed + list(sub)
            pool = [tuple(row[j] for row in a) for j in cols]
            pool.extend(v for j, i, m, v in candidates if j in sub and m >> h & 1)
            t = rank3(pool)
            if t < len(cols):
                return dict(blocked=[h, cols, t], ranks=ranks)
    # Check the most deficient vertex first. A change has rank at most one.
    order = sorted(range(8), key=ranks.__getitem__)
    visits = []

    def seek(depth, k, chosen, matrices, ranks):
        if not depth:
            return chosen, matrices
        for z in range(k, len(candidates)):
            mask = candidates[z][2]
            if any(ranks[h] + depth == 17 and not mask >> h & 1 for h in order):
                continue
            for e in (1, -1):
                visits[-1] += 1
                arr = matrices.copy()
                rr = ranks.copy()
                for h in order:
                    if mask >> h & 1:
                        arr[h] = change(arr[h], z, e)
                        rr[h] = rank3(arr[h])
                    if rr[h] + depth - 1 < 17:
                        break
                else:
                    answer = seek(
                        depth - 1, z + 1, chosen + [[*candidates[z][:3], e]], arr, rr
                    )
                    if answer:
                        return answer

    for depth in range(17 - min(ranks), 4):
        visits.append(0)
        res = seek(depth, 0, [], source, ranks)
        if res:
            chosen, after = res
            det = []
            for a, x in zip(source, after):
                t, g = inverse(x, 256 * 81)
                assert [[v % 256 for v in row] for row in g] == lift(a)[0]
                det.append(t)
            return dict(ranks=ranks, edits=chosen, visits=visits, det=det)
    for h, (a, r) in enumerate(zip(source, ranks)):
        if r == 17:
            continue
        movable = sorted({j for j, i, mask, v in candidates if mask >> h & 1})
        fixed = sorted(set(range(17)) - set(movable))
        for b in range(1 << len(movable)):
            sub = [j for p, j in enumerate(movable) if b >> p & 1]
            cols = fixed + sub
            pool = [tuple(row[j] for row in a) for j in cols]
            pool.extend(v for j, i, m, v in candidates if j in sub and m >> h & 1)
            t = rank3(pool)
            if t < len(cols):
                return dict(blocked=[h, cols, t], ranks=ranks)
    raise ValueError([ranks, visits, len(candidates)])


def run(times, inputs):
    result = {}
    old = get("paired")
    for k, rows in get("lifts", XXIII)["cuts"].items():
        out = []
        for t in rows:
            d = t["best"]
            if d:
                strict = solve(d["projection"], d["frames"], True)
                assert strict["ranks"] == [x[0] for x in old[k][len(out)]]
                relaxed = (
                    solve(d["projection"], d["frames"], False)
                    if "blocked" in strict
                    or len(strict["edits"]) > 17 - min(strict["ranks"])
                    else strict
                )
                out.append([strict, relaxed])
        result[k] = out
    return result
