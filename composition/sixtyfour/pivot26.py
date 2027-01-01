"""The odd response on board 26. Inspect the residual rank of every parity triple."""

from collections import Counter, defaultdict
from itertools import combinations

from ._write import emit
from .pivotodd import inputs, np, past


def triples(tags, b):
    positions = defaultdict(list)
    for i, x in enumerate(tags):
        positions[x].append(i)
    for i, j in combinations(range(len(tags)), 2):
        for k in positions[b ^ tags[i] ^ tags[j]]:
            if k > j:
                yield i, j, k


def four(A, I, y, avail):
    for rows in combinations(range(len(y)), 4):
        S = A[list(rows)][:, I]
        if abs(round(np.linalg.det(S))) == 16:
            break
    else:
        raise AssertionError
    X = S.T @ A[list(rows)]
    old = S.T @ y[list(rows)]
    assert np.array_equal(old, 2 * np.array([1, -1, 1, 1]))
    R = 4 * A - A[:, I] @ X
    assert np.array_equal(A[:, I] @ old, 4 * y)

    # Pack the residual vector with room for four signed sums per coordinate.
    def pack(v):
        return sum(int(x) << (10 * j) for j, x in enumerate(v))

    lookup = defaultdict(list)
    for i in avail:
        p = pack(R[:, i])
        for z in (1, -1):
            t = tuple((z * X[:, i] % 4).tolist())
            lookup[p * z, t].append((i, z))
    pairs = defaultdict(list)
    for a, b in combinations(lookup, 2):
        q = a[0] + b[0], tuple((s + t) % 4 for s, t in zip(a[1], b[1]))
        pairs[q].append((a, b))
    answers = {}
    for (p, t), choices in pairs.items():
        m = (-p, tuple((2 - x) % 4 for x in t))
        if m not in pairs:
            continue
        for a, b in choices:
            for c, d in pairs[m]:
                if len({a, b, c, d}) < 4:
                    continue
                V = dict(lookup[x][0] for x in (a, b, c, d))
                if len(V) != 4:
                    continue
                prev = old - X[:, list(V)] @ list(V.values())
                assert all(x % 4 == 0 for x in prev)
                V.update((i, int(x // 4)) for i, x in zip(I, prev) if x)
                assert np.array_equal(A[:, list(V)] @ list(V.values()), y)
                key = tuple(sorted(V.items()))
                if key in answers:
                    continue
                for other in answers:
                    if not set(dict(other)) & V.keys():
                        return [other, key]
                answers[key] = True
    return len(answers)


def run():
    n, H, rows, _cols, C, I, y, avail = next(q for q in inputs() if q[0] == 26)
    _, (_, d, w, tags), _ = past(64, "pivotodd")[n]
    assert d == 3
    T = list(triples(tags, w))
    report = []
    for S in T:
        J = I + [avail[i] for i in S]
        # An independent minor modulo 101 certifies rational independence.
        B = C[:, J + avail] % 101
        k = 0
        for r in range(7):
            i = next((x for x in range(k, len(B)) if B[x, r]), None)
            if i is None:
                continue
            B[[i, k]] = B[[k, i]]
            B[k] = (B[k] * pow(int(B[k, r]), -1, 101)) % 101
            v = B[:, r].copy()
            v[k] = 0
            B = (B - v[:, None] * B[k]) % 101
            k += 1
        D = B[k:, 7:]
        groups = Counter()
        for i in range(len(avail)):
            if i in S:
                continue
            z = D[:, i]
            a = next((v for v in z if v), None)
            groups[tuple(z * pow(int(a), -1, 101) % 101) if a is not None else ()] += 1
        zeros = groups.pop((), 0)
        report.append(
            [
                S,
                k,
                zeros,
                max(groups.values()),
                sorted(Counter(groups.values()).items()),
            ]
        )
    print(Counter((k, z, x) for S, k, z, x, Q in report), flush=True)
    ans = []
    for J, a, b in rows:
        K = np.asarray(list(map(int, b))) @ H[J]
        Y = np.asarray(list(map(int, a))) @ H[J]
        goal = Y[I] @ np.array([1, -1, 1, 1]) // 2
        q = four(np.vstack([C, K]), I, np.r_[y, goal], avail)
        ans.append(q)
        print(q, flush=True)
    return {"ranks": report, "cuts": ans}


if __name__ == "__main__":
    emit(run)
