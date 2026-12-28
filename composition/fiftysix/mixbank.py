"""Joint service by paid ancestor pages, indexed fork prefixes and literals."""

from collections import Counter, defaultdict
from functools import cache
from math import comb

from ..fiftyfive.inbank import tree
from ..fiftyfour._pages import children

OVERHEAD = 512 + 112 + 8
CAPS = (1024, 1424, 1488)


def groups():
    tables = [Counter() for _ in range(3)]
    first = {}
    missed = [0] * 3
    for start in range(1, 12289):
        r = (start - 1) // 4096
        x = start
        s = B = 0
        for n in range(1, 15):
            if x % 2:
                B = 3 * B + 2 ** (n - 1)
                s += 1
                x = 3 * x + 1
            x //= 2
            key = n, s, B % 3**s
            low = first.setdefault((x, n, s), start)
            if x > 4096 * r:
                tables[r][key] += 1
                missed[r] += low <= 4096 * r
                assert tree(key)[2] == B + (start - low) * 3**s
    return tables, missed


@cache
def kids(k):
    return tuple(children(*k))


def build(W, B):
    pages = [
        (n, s)
        for n in range(1, 15)
        for s in range(1, n + 1)
        if (3**n).bit_length() * 3**s <= B
    ]
    width = [(3**n).bit_length() * 3**s for n, s in pages]
    cost = [comb(*p) for p in pages]
    idx = {p: 1 << i for i, p in enumerate(pages)}
    masks = Counter()
    records = defaultdict(list)
    for k, q in sorted(W.items()):
        v, _, _, forks = tree(k)
        bits = forks[-1][0] if forks else ""
        loss = Counter()

        def visit(t, m, taken, excluded, bits=bits, k=k, q=q, loss=loss):
            masks[m] += q
            if q > 1 and t != k:
                loss[m, excluded] += q
            m |= idx.get(t[:2], 0)
            K = kids(t)
            if len(K) == 2 and not excluded:
                for i, u in enumerate(K):
                    visit(u, m, taken + 1, 0 if i == int(bits[taken]) else taken + 1)
            else:
                for u in K:
                    visit(u, m, taken, excluded)

        visit(k, 0, 0, 0)
        if q <= 1:
            continue
        sizes = {5: 5, 6: 13, 7: 21}
        for d, L in sizes.items():
            n = min(L, len(bits))
            if n > max(L - 8, 0):
                saved = [(m, v) for (m, f), v in loss.items() if f and f <= n]
                g = sum(c for _, c in saved) - v
                assert g == q * (v - forks[n - 1][1]) - v
                if g > 0:
                    records[d].append((g, k, int("1" + bits[:n], 2), saved))
        d = (35 + (3 ** k[0]).bit_length() + 7) // 8
        g = q * (v - 1) - v
        if g > 0:
            records[d].append((g, k, 0, [(m, z) for (m, _), z in loss.items()]))
    for z in records.values():
        z.sort(reverse=True)
    by = []
    for i in range(len(pages)):
        bits = [0] * sum(masks.values()).bit_length()
        cover = 0
        for j, (mask, q) in enumerate(masks.items()):
            if mask >> i & 1:
                cover |= 1 << j
                for b in range(q.bit_length()):
                    if q >> b & 1:
                        bits[b] |= 1 << j
        by.append((cover, [(b, j) for b, j in enumerate(bits) if j]))
    return pages, width, cost, by, records


def bank(records, chosen, bytes_, literal):
    # At most floor(bytes_/5) distinct roots at each width need be considered.
    roots = defaultdict(list)
    for d, items in records.items():
        limit = bytes_ // 5
        if not limit:
            continue
        best = {}
        cut = 0
        for upper, k, j, saved in items:
            if upper <= cut:
                break
            if not j and not literal:
                continue
            val = upper - sum(g for m, g in saved if m & chosen)
            if val > cut and (k not in best or val > best[k][0]):
                best[k] = (val, j)
                if len(best) > limit:
                    weak = min(best, key=best.get)
                    cut = best.pop(weak)[0]
        for k, (g, j) in best.items():
            roots[k].append((d, g, j))
    dp = [(0, ())] * (bytes_ + 1)
    for k, options in roots.items():
        fresh = dp.copy()
        for d, g, j in options:
            for i in range(d, bytes_ + 1):
                old, rec = dp[i - d]
                if old + g > fresh[i][0]:
                    fresh[i] = (old + g, rec + ((*k, j, d),))
        dp = fresh
    return dp


def optimize(data, B, menu):
    pages, sizes, costs, sums, records = data
    literal = menu == "mixed"
    if menu == "pages":
        root = [(0, ())] * (B // 8 + 1)
    else:
        root = bank(records, 0, B // 8, literal)
    score, selected, marked = root[-1][0], 0, root[-1][1]
    nodes = queries = 0
    front = [
        (8 * i, v)
        for i, (v, _) in reversed(list(enumerate(root)))
        if not i or v > root[i - 1][0]
    ]

    def visit(active, open_, avail, gain, taken, priced=None):
        nonlocal nodes, score, selected, marked, queries
        nodes += 1
        if gain > score:
            score, selected, marked = gain, taken, ()
        if priced is None:
            good = []
            for i in active:
                if sizes[i] > avail:
                    continue
                g = sum((j & open_).bit_count() << b for b, j in sums[i][1]) - costs[i]
                if g > 0:
                    good.append(((g << 30) // sizes[i], i, g))
            good.sort(reverse=True)
        else:
            good = priced
        if good:
            # Marginals are a modular upper bound on the gain of any descendants.
            spent = j = 0
            t = gain
            for h, v in front:
                if h > avail:
                    continue
                b = avail - h
                while j < len(good) and spent + sizes[good[j][1]] <= b:
                    _, i, g = good[j]
                    spent += sizes[i]
                    t += g
                    j += 1
                last = (
                    0
                    if j == len(good)
                    else good[j][2] * (b - spent) // sizes[good[j][1]]
                )
                if t + last + v > score:
                    break
            else:
                return
            _, i, g = good[0]
            remain = [x[1] for x in good[1:]]
            visit(
                remain,
                open_ & ~sums[i][0],
                avail - sizes[i],
                gain + g,
                taken | (1 << i),
            )
            visit(remain, open_, avail, gain, taken, good[1:])
        elif gain + root[avail // 8][0] > score:
            queries += 1
            more, r = bank(records, taken, avail // 8, literal)[-1]
            if gain + more > score:
                score, selected, marked = gain + more, taken, r

    bits = max((cover.bit_length() for cover, _ in sums), default=0)
    visit(list(range(len(pages))), (1 << bits) - 1, B, 0, 0)
    return (
        score,
        [p for i, p in enumerate(pages) if selected >> i & 1],
        marked,
        nodes,
        queries,
    )


def price(W, installed, records):
    selected = set(installed)
    rec = {k[:3]: k[3] for k in records}
    build = sum(comb(*p) for p in selected) + sum(tree(k)[0] for k in rec)

    @cache
    def trace(k, w):
        n, s, _r = k
        if not s or k[:2] in selected:
            return 1, tree(k)[2]
        opts = []
        v = 1
        for idx, u in enumerate(kids(k)):
            if w and len(kids(k)) == 2:
                if idx != int(w[0]):
                    continue
                q = w[1:]
            else:
                q = w
            t, b = trace(u, q)
            v += t
            if b >= 0:
                opts.append(b if s == u[1] else 3 * b + 2 ** (n - 1))
        return v, max(opts, default=-1)

    visits = hits = routed = 0
    for k, q in W.items():
        code = rec.get(k, -1)
        if code >= 0:
            hits += q
            if code:
                routed += q
        v, b = trace(k, bin(code)[3:] if code > 0 else "") if code else (1, tree(k)[2])
        assert b == tree(k)[2]
        visits += q * v
    return [build, visits, hits, routed, build + visits]


def run(times, inputs):
    tables, missed = groups()
    base = [sum(q * tree(k)[0] for k, q in W.items()) for W in tables]
    result = []
    for j, W in enumerate(tables):
        data = build(W, max(CAPS) - OVERHEAD)
        for cap in CAPS:
            r = ()
            for menu in ("mixed", "fork", "pages"):
                if menu != "mixed" and (
                    not r or (menu == "fork" and all(c[3] for c in r))
                ):
                    result.append(
                        dict(result[-1], menu=menu, nodes=0, root_optimizations=0)
                    )
                    continue
                score, p, r, nodes, candidates = optimize(data, cap - OVERHEAD, menu)
                bits = OVERHEAD + 8 * (
                    (sum((3**n).bit_length() * 3**s for n, s in p) + 7) // 8
                    + sum(t[-1] for t in r)
                )
                bills = [price(t, p, r) for t in tables] if j == 0 else [price(W, p, r)]
                assert bits <= cap and score == base[j] - bills[0][-1]
                result.append(
                    {
                        "train": j,
                        "cap": cap,
                        "menu": menu,
                        "pages": p,
                        "marked": r,
                        "nodes": nodes,
                        "root_optimizations": candidates,
                        "bits": bits,
                        "bills": bills,
                    }
                )
    return {
        "base": base,
        "counts": [[sum(W.values()), len(W), m] for W, m in zip(tables, missed)],
        "policies": result,
    }
