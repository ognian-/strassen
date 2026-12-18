"""Small integer certificates for lower bounds on connected legal changes."""

from itertools import combinations


def one_tree(m, root, other, g):
    """Minimum reweighted spanning tree off root, plus two edges, one prescribed."""
    p = [i for i in range(len(m)) if i != root]
    freq = [0] * len(m)
    cost = -2 * sum(g)
    second = min((j for j in p if j != other), key=lambda j: m[root][j] + g[j])
    for x in (other, second):
        cost += m[root][x] + g[x] + g[root]
        freq[root] += 1
        freq[x] += 1
    r = p.pop()
    best = {x: (m[r][x] + g[r] + g[x], r) for x in p}
    while best:
        i = min(best, key=best.get)
        v, j = best.pop(i)
        freq[i] += 1
        freq[j] += 1
        cost += v
        for a in best:
            if (q := m[i][a] + g[i] + g[a]) < best[a][0]:
                best[a] = (q, i)
    return cost, freq


def closes(d, targets, budget=37):
    """Try to exclude the budget by a forced tour or three tight pairs.
    The integer metric uses eighths for the potentials. A depth first walk
    may start with any specified path, retaining intermediate terminals on
    their later visits. Hence each forced tour bounds twice the edge count.
    """
    terminals = list(dict.fromkeys([0, *targets]))
    pts = range(len(terminals))
    m = [[d(i, j) * 8 for j in terminals] for i in terminals]
    tight = {}
    for i in pts:
        for j in sorted((j for j in pts if j != i), key=lambda j: -m[i][j]):
            g = [0] * len(pts)
            for step in range(16):
                cost, freq = one_tree(m, i, j, g)
                record = dict(pair=(i, j), potentials=g.copy(), eighths=cost)
                if cost > 16 * budget:
                    return dict(method="tour", edges=[record])
                if cost > 16 * budget - 8:
                    tight.setdefault(tuple(sorted((i, j))), record)
                if set(freq) == {2}:
                    break
                for a, n in enumerate(freq):
                    g[a] += (n - 2) * (1 + int(step < 6))
    # For three forced geodesics, the tree median must simultaneously
    # lie in three graph intervals. Test all possible vertices.
    for i, j, k in combinations(pts, 3):
        pairs = ((i, j), (i, k), (j, k))
        if not all(e in tight for e in pairs):
            continue
        s = sum(m[a][b] for a, b in pairs)
        a, b, c = (terminals[h] for h in (i, j, k))
        if s % 16 or not any(
            d(x, a) == s // 16 - m[j][k] // 8
            and d(x, b) == s // 16 - m[i][k] // 8
            and d(x, c) == s // 16 - m[i][j] // 8
            for x in range(32768)
        ):
            return dict(method="median", edges=[tight[e] for e in pairs], vertices=(a, b, c))
    raise ArithmeticError(("unresolved centre", targets))
