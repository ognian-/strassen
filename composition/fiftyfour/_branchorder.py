"""Seven-label support types and literal projective completion."""

from functools import lru_cache
from itertools import combinations, permutations, product


def shapes(n, floor=(1, 0)):
    # A cycle has code 3. A path has its number of extra single
    # omissions at endpoints, 0 through 2, up to mirror symmetry.
    if not n:
        yield ()
    for m in range(floor[0], n + 1):
        for j in range(4 if m >= 3 else 3):
            a = m, j
            if a >= floor:
                for t in shapes(n - m, a):
                    yield (a, *t)


def slots(v):
    start = 0
    edges = []
    ones = []
    for m, j in v:
        edges += [(i, i + 1) for i in range(start, start + m - 1)]
        if j == 3:
            edges.append((start, start + m - 1))
        if j in (1, 2):
            ones.append(start)
        if j == 2:
            ones.append(start + m - 1)
        start += m
    free = start - len(edges) - len(ones)
    return edges, ones, free


def tariff(v):
    _, ones, free = slots(v)
    return len(ones) + 2 * free if free >= 0 else -1


def assignments(n):
    return [(0, 1, *t) for t in permutations(range(2, n))]


@lru_cache(None)
def project(q):
    points = []
    for i in range(3):
        points.extend((0,) * i + (1,) + w for w in product(range(q), repeat=2 - i))

    def form(x):
        return sum(
            1 << j
            for j, p in enumerate(points)
            if not sum(a * b for a, b in zip(x, p)) % q
        )

    zeros = [form([1, a, a * a]) for a in range(q)]
    lines = [form(p) for p in points]
    all_ = (1 << len(points)) - 1
    step = [[all_] * len(points) for _ in points]
    for line in lines:
        for i, j in combinations([r for r in range(len(points)) if line >> r & 1], 2):
            assert step[i][j] == all_
            step[i][j] = step[j][i] = all_ ^ line
    return points, all_, zeros, step


def select(v, a, q=7):
    points, all_, zeros, step = project(q)
    edges, ones, free = slots(v)
    allowed = [zeros[a[i]] & zeros[a[j]] for i, j in edges]
    allowed.extend(zeros[a[i]] for i in ones)
    allowed.extend([all_] * free)
    stack = []

    def visit(live):
        t = len(stack)
        if t == len(allowed):
            return [points[i] for i in stack]
        remaining = allowed[t] & live
        while remaining:
            b = remaining & -remaining
            i = b.bit_length() - 1
            remaining -= b
            nxt = live ^ b
            for j in stack:
                nxt &= step[i][j]
            stack.append(i)
            answer = visit(nxt)
            if answer is not None:
                return answer
            stack.pop()

    return visit(all_)


def coverage(s, q=7):
    assert sum(m for m, j in s) == 7
    return sum(1 << i for i, a in enumerate(assignments(7)) if select(s, a, q))


def norm(a):
    t = pow(a[1] - a[0], -1, 7)
    return tuple((x - a[0]) * t % 7 for x in a)


def orbit(b):
    # Relabel supports and slope assignments by the same permutation.
    # A generating set of adjacent transpositions suffices.
    actions = generators()
    data = {b: tuple(range(7))}
    todo = [b]
    while todo:
        t = todo.pop()
        p = data[t]
        for j, g in enumerate(actions):
            z = sum(x for i, x in enumerate(g) if t >> i & 1)
            if z in data:
                continue
            data[z] = tuple(2 * j + 1 - u if u in (j, j + 1) else u for u in p)
            todo.append(z)
    return data


@lru_cache(None)
def generators():
    A = assignments(7)
    index = {a: i for i, a in enumerate(A)}

    def act(a, j):
        return 1 << index[norm((*a[:j], a[j + 1], a[j], *a[j + 2 :]))]

    return [[act(a, j) for a in A] for j in range(6)]


def solve_menu(profiles, k):
    full = (1 << 120) - 1
    cap = max(z.bit_count() for z in profiles)
    if k * cap < 120:
        return None, []
    threshold = 120 - cap * (k - 1)
    data = {}
    for b, s in profiles.items():
        if b and b.bit_count() >= threshold:
            for z, p in orbit(b).items():
                data.setdefault(z, (s, p))
    which = sorted(data, key=lambda b: -b.bit_count())
    blocks = [
        sum(1 << j for j, z in enumerate(which) if z >> i & 1) for i in range(120)
    ]
    all_ = (1 << len(which)) - 1
    visits = [0] * (k + 1)

    def visit(todo, left, opts):
        visits[left] += 1
        if not todo:
            return []
        bound = todo.bit_count() - (left - 1) * cap
        if bound > cap:
            return
        need = todo
        live = opts
        n = len(which) + 1
        best = None
        while need:
            t = need & -need
            v = blocks[t.bit_length() - 1] & opts
            if left == 1:
                live &= v
                if not live:
                    return
            elif v.bit_count() < n:
                n = v.bit_count()
                best = v
                if not n:
                    return
            need -= t
        if left == 1:
            return [which[(live & -live).bit_length() - 1]]
        while best:
            t = best & -best
            z = which[t.bit_length() - 1]
            opts -= t
            if (todo & z).bit_count() >= bound:
                ans = visit(todo & ~z, left - 1, opts)
                if ans is not None:
                    return [z, *ans]
            best -= t

    for b in sorted(profiles, key=lambda b: -b.bit_count()):
        if b.bit_count() * k >= 120:
            ans = visit(full ^ b, k - 1, all_)
            if ans is not None:
                return [data[x] for x in [b, *ans]], [len(which), visits]
    return None, [len(which), visits]
