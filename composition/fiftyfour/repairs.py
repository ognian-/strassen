"""Independent suffix recursion and literal site replay of the nondominated installations."""

from collections import Counter

import numpy as np

from ..fiftythree.relays import oracle, series
from ..fortyseven.common import get
from .laneprices import price

INF = 10000


def layer(w, h, t):
    return sum((w[t - i] == "A") << i for i in range(min(t + 1, h)))


def bank(w, h, mix, rolling):
    a, b, f = mix
    out = []
    z = np.arange(1 << h, dtype=np.int32)
    bc = np.bitwise_count
    for t in reversed(range(len(w))):
        mask = (1 << min(t + 1, h)) - 1
        red = layer(w, h, t)
        K = z[
            (z <= mask)
            & (bc(z & red) <= a)
            & (bc(z & (mask ^ red)) <= b)
            & (bc(mask ^ z) <= f + 1)
        ]
        assert K.size
        if not out:
            score = np.zeros(len(K), np.int32)
            ix = None
        else:
            Z, V, _ = out[-1]
            # Use literal all-pairs distances on the actual survivors.
            H = bc(((K[:, None] << 1) ^ Z) & ((1 << h) - 2)).astype(np.int32)
            if not rolling:
                H[H != 0] = INF
            H += V
            ix = np.argmin(H, axis=1)
            score = H[np.arange(len(K)), ix]
        valid = score < INF
        out.append((K[valid], score[valid], ix[valid] if ix is not None else None))
    return out[::-1]


def layout(mix):
    a, b, f = mix
    # Group order A, B, unprotected flexible, wait.
    labels = "A" * a + "B" * b + "C" * f + "W"
    ordinary = [i for i in range(14) if i not in (4, 7)]
    if len(labels) == 14:
        ordinary = [None, *ordinary]
    return labels, ordinary[: len(labels) - 1] + [-1]


def preschedule(w, h, mix, tags):
    labels, _ = layout(mix)
    pre = []
    for t, (x, z) in enumerate(zip(w, tags, strict=True)):
        role = x if z == "P" else "C" if z == "F" else "W"
        old = pre[max(0, t - h + 1) :]
        slot = next(j for j, r in enumerate(labels) if role == r and j not in old)
        pre.append(slot)
    return pre


def probe(w, t, labels, available, held):
    # Held jobs are already bound to singletons. Test the residual job
    # names of each type and the entire residual union before routing.
    todo = [t - j for j, x in enumerate(held) if x < 0]
    free = available - {x for x in held if x >= 0}
    assert len(set(held) - {-1}) == len(held) - len(todo)
    assert all(
        x < 0 or (x in available and labels[x] in (w[t - j], "C", "W"))
        for j, x in enumerate(held)
    )
    for group in ("A", "B", "AB"):
        T = {i for i in todo if w[i] in group}
        if T:
            U = {
                x
                for x in free
                if labels[x] in group + "CW"
                and (labels[x] in "CW" or any(w[i] == labels[x] for i in T))
            }
            assert len(U) >= len(T)


def physical(w, t, labels, J, axis, removed):
    assert len(set(J)) == len(J)
    pos = set()
    chans = set()
    for i, x in enumerate(J):
        assert labels[x] in (w[t - i], "C", "W")
        if labels[x] == "W":
            continue
        j, p, q = axis[x][w[t - i]]
        assert p not in pos and q not in pos and j not in chans
        chans.add(j)
        pos.update((p, q))
    assert not pos & removed


def support(mix, axes):
    labels, digits = layout(mix)
    H = {(t, j): (j, p, q) for t, j, p, q in axes}
    S = []
    for role, j in zip(labels, digits):
        S.append(
            {
                x: H[t, 11 - t if j is None else j]
                for x, t in [("A", 4), ("B", 7)]
                if role in (x, "C")
            }
        )
    pos = [{y for row in z.values() for y in row[1:]} for z in S]
    ch = {row[0] for z in S for row in z.values()}
    assert len(set.union(*pos)) == sum(map(len, pos))
    assert [len(set.union(*pos)), len(ch)] == price(*mix)
    return labels, S, pos


def check(w, h, mix, tags, axes, rolling, cache):
    labels, H, sites = support(mix, axes)
    pre = preschedule(w, h, mix, tags)
    stat = Counter()
    witness = None
    changes = []
    for loss, positions in enumerate(sites[:-1]):
        d = {}
        for pos in sorted(positions):
            residual = "".join(x for x, arm in H[loss].items() if pos not in arm[1:])
            d.setdefault(residual, set()).add(pos)
        for live, dead in d.items():
            post = list(mix)
            post["ABC".index(labels[loss])] -= 1
            adjusted = list(labels)
            free = set(range(len(labels)))
            if live:
                assert len(live) == 1 and labels[loss] == "C"
                post["AB".index(live)] += 1
                adjusted[loss] = live
            else:
                free.remove(loss)
            key = tuple(post), rolling
            if key not in cache:
                cache[key] = bank(w, h, post, rolling)
            changes.append((loss, adjusted, dead, free, cache[key], live))
    arm = Counter()
    comparisons = Counter()
    for t in range(len(w)):
        P = pre[max(0, t + 1 - h) : t + 1][::-1]
        physical(w, t, labels, P, H, set())
        init = sum((labels[x] in "AB") << i for i, x in enumerate(P))
        full = {}
        for loss, roles, dead, free, R, live in sorted(
            changes, key=lambda row: bool(row[-1])
        ):
            K, V, _ = R[t]
            d = 1 << P.index(loss) if loss in P else 0
            kept = bool(d and live == w[t - P.index(loss)])
            diff = K ^ init
            start = V + np.bitwise_count((diff ^ d) if kept else (diff | d))
            p = int(np.argmin(start))
            fare = int(start[p])
            assert fare < INF
            stat[fare] += len(dead)
            if live:
                arm[fare] += 1
                assert full[loss] >= fare
                comparisons[full[loss] - fare] += 1
            else:
                full[loss] = fare
            cur = P
            moves = 0
            trail = []
            for j in range(t, len(w)):
                A, _, I = R[j]
                raw = int(A[p])
                if j != t:
                    cur = [-1] + cur[: h - 1]
                target = [w[j - i] if raw >> i & 1 else "C" for i in range(len(cur))]
                to = [
                    x if x in free and roles[x] in (s, "W" if s == "C" else s) else -1
                    for s, x in zip(target, cur)
                ]
                probe(w, j, roles, free, to)
                left = free - set(to)
                for i, y in enumerate(to):
                    if y < 0:
                        s = target[i]
                        x = min(
                            r for r in left if roles[r] in (s, "W" if s == "C" else s)
                        )
                        to[i] = x
                        left.remove(x)
                delta = sum(v >= 0 and v != r for v, r in zip(cur, to))
                assert rolling or j == t or not delta
                moves += delta
                physical(w, j, roles, to, H, dead)
                trail.append([delta, to])
                cur = to
                if I is not None:
                    p = int(I[p])
            assert moves == fare
            if witness is None or fare > witness[0]:
                witness = [fare, t, loss, sorted(dead), P, trail]
    if witness is None:
        witness = [0]
    return [
        pre,
        sorted(arm.items()),
        sorted(comparisons.items()),
        sorted(stat.items()),
        witness,
    ]


def run(times, inputs):
    result = get("laneprices", inputs)
    w = result["word"]
    runs = []
    for h, _, once, rolling in result["front"]:
        cache = {}
        for i, L in enumerate((once, rolling)):
            for price3, mix, tags in L:
                proof = check(w, h, mix, tags, result["axes"], i, cache)
                assert proof[-1][0] == price3[-1]
                runs.append([h, i, mix, *proof])
    # Whole schedules after every class loss independently determine the
    # one-reset answer. They also bound installation under any moving rule.
    checks = []
    for h in range(1, 14):
        _, solve = oracle(series(w, h))
        counts = Counter()
        for u, mix, _, (fee, _), (other, _) in result["all"]:
            if u != h:
                continue
            tests = [
                solve(*(r - int(i == j) for j, r in enumerate(mix))) is not None
                for i, q in enumerate(mix)
                if q
            ]
            assert fee == (-1 if not all(tests) else int(h > 1))
            assert (other >= 0) == (solve(*mix) is not None)
            counts[fee, other >= 0] += 1
        checks.append([h, sorted(counts.items())])
    return {"runs": runs, "oracle": checks}
