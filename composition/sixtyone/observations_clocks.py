"""Partial first-retirement disclosure and two finite boundaries on the repair walk."""

from itertools import combinations, product

from ..fiftyseven.choicesbase import past
from ..sixty.observations_clocks import covers
from .observations import emit


def trial(H):
    masks = H["maximal"]
    public = H["late"]
    base = {s for b, j, v, k, w in public for G in [v, w] for s in G}

    def separate(g):
        return [
            sorted(
                {
                    ((x >> (1 + j)) & 1) | (((x >> (3 + 4 * j)) & 15) << 1)
                    for i, x in enumerate(masks)
                    if g >> i & 1
                }
            )
            for j in [0, 1]
        ]

    C = {
        g: separate(g)
        for g in range(1, 1 << len(masks))
        if any(g & z == g for z in base)
    }
    p = [0] + [max(map(len, C[g])) if g in C else 99 for g in range(1, 1 << len(masks))]
    out = []
    for b, j, v, k, w in public:
        if j == k:
            continue
        sizes, who = covers(p, b)
        assert sizes[-1] == j
        out.append(
            [b, j, k, [[g, min(z for z in base if g & z == g), C[g]] for g in who[-1]]]
        )
    return out


def remove(n, h):
    # First h deletions, then delete XX on any further omitted pair.
    pairs = [tuple(sorted({i, i ^ 1})) for i in range(0, n - 1, 2)]
    if n % 2:
        pairs.append((0, n - 1))
    omit = [q for q in combinations(range(n), 2) if q not in pairs][: max(0, h - n - 1)]
    single = set(range(min(h - 1, n)))

    def slot(w, i, c):
        return w[:i] + c + w[i + 1 :]

    def routes(t):
        R = tuple(i for i in range(n) if t[i] != "*")
        if not R:
            if len(single) < n:
                v = len(single)
                return [slot(t, v, c) for c in "uv"]
            return [
                slot(t, 0, "v"),
                slot(slot(t, 0, "u"), 1, "u"),
                slot(slot(t, 0, "u"), 1, "v"),
            ]
        if len(R) == 1 and R[0] in single and t[R[0]] in "ab":
            z = next(
                j for j in range(n) if j not in R and tuple(sorted((*R, j))) not in omit
            )
            return [slot(t, z, c) for c in "uv"]
        if R in omit and all(t[i] in "ab" for i in R):
            z = next(i for i in range(n) if i not in R)
            return [slot(t, z, c) for c in "uv"]
        return [t]

    def seat(q):
        R = tuple(i for i, c in enumerate(q) if c != "*")
        return tuple(
            "W"
            if c == "*"
            else "X"
            if c in "abu"
            else "Z"
            if c in "defv"
            else "Z"
            if R in omit or (len(R) == 1 and R[0] in single)
            else "X"
            for c in q
        )

    for t in product("abcdef*", repeat=n):
        for q in routes("".join(t)):
            yield [x + c for x, c in zip(seat(q), q, strict=True)]


def add(n):
    a = ["W"] + ["Z"] * (n - 1)
    b = ["Y", "W"] + ["Y"] * (n - 2)
    hit = set()
    for P in [a, b]:
        ranges = [("cdefv" if p == "Z" else "bcdeu" if p == "Y" else "*") for p in P]
        for x in product(*ranges):
            names = [x[: P.index("W")] + (c,) + x[P.index("W") + 1 :] for c in "uv"]
            if any(k in hit for k in names):
                continue
            yield [p + c for p, c in zip(P, x, strict=True)]
            hit.update(names)
    for t in product("abcdefuv", repeat=n):
        if t not in hit:
            yield [("X" if c in "abcu" else "Z") + c for c in t]


def replay(n, walk, T):
    seen = set()
    first = set()
    second = set()
    leaves = 0
    for q in walk:
        for t in product(*[name[1] if name != "W*" else "uv" for name in q]):
            assert t not in seen
            seen.add(t)
        path = [T[s][0] for s in q]
        assert all(x[0] in (4, 11) for x in path)
        first.add(tuple(x[0] for x in path))
        second.add(tuple(tuple(x[:2]) for x in path))
        leaves += 1
    assert len(seen) == 8**n and len(first) == 2**n
    return [len(first), len(second), leaves]


def run():
    data = past(60, "observations_clocks")["records"]
    saving = []
    count = 0
    for g, _, R in data:
        for i, H in enumerate(R):
            count += 1
            X = trial(H)
            if X:
                saving.append([g, i, X])
    assert count == 148
    info = past(59, "calendar")["menus"]["3"]
    T = info["words"]
    assert len(info["forward"]) == 31
    for i, c in info["forward"]:
        for key, (path, served) in T.items():
            if key[1] == c or c in "uv" and key == "W*":
                assert served >> (i + 1) & 1
    data = []
    for n in range(2, 5):
        row = replay(n, add(n), T)
        assert row[1:] == [2**n + 2, 8**n - 2 * 5 ** (n - 1) + 3 ** (n - 2)]
        cases = []
        for h in range(1, 2 + n + n * (n - 1) // 2 - (n + 1) // 2):
            x = replay(n, remove(n, h), T)
            assert x[1:] == [
                3**n - h,
                7**n + (2 * h - 1 if h <= n else 2 * n + 2 + 4 * (h - n - 1)),
            ]
            cases.append([h, x])
        data.append([n, row, cases])
    return {"games": count, "strict": saving, "repairs": data}


if __name__ == "__main__":
    emit(run)
