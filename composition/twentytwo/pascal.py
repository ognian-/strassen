"""Transverse jets in a fixed content and signed graft descent."""

from collections import Counter, defaultdict
from itertools import combinations, permutations, product

from ..geometry import basis
from ..grafts import Operation, cycle_graft, derivative
from ..lift import coefficients
from ..recovery import SHAPE, TARGET


def transverse(word, marked):
    """Coefficient of independent first variations at the named slots."""
    return tuple(word[i] for i in marked), tuple(sorted(v for i, v in enumerate(word) if i not in marked))


def alternating(content):
    columns = [tuple(i for i, n in enumerate(content) if n > j) for j in range(max(content))]
    out = {}
    for terms in product(*(permutations(c) for c in columns)):
        inversions = sum(a > b for term in terms for a, b in combinations(term, 2))
        out[sum(terms, ())] = (-1) ** inversions
    return out


def check_content(mu):
    d = sum(mu)
    words = sorted(set(permutations(tuple(i for i, n in enumerate(mu) for _ in range(n)))))
    order = d - max(mu)
    witness = alternating(mu)
    ranks = []
    for r in range(order+1):
        rows = []
        singletons = set()
        for slots in combinations(range(d), r):
            fibres = defaultdict(list)
            for i, w in enumerate(words):
                fibres[transverse(w, slots)].append(i)
            for ids in fibres.values():
                rows.append(sum(1 << i for i in ids))
                if len(ids) == 1:
                    singletons.add(ids[0])
                if r < order:
                    assert sum(witness.get(words[i], 0) for i in ids) == 0
        ranks.append(len(basis(rows)))
        if r == order:
            assert len(singletons) == ranks[-1] == len(words)
    assert all(0 < n < len(words) for n in ranks[:-1])
    return [mu, len(words), order, len(witness), ranks]


def merged_folds(op, inners):
    out = Counter()
    for i, b in enumerate(inners):
        out.update(op.graft(i, b).fold())
    return {k: v for k, v in out.items() if v}


def signed_grafts(d):
    k = 3
    # Uniform control, signed coordinate powers, common radial maps and a repeated signed pattern.
    square = Operation(k, 2, {((i, i), i): 1 for i in range(k)})
    radial = Operation(k, 2, {((i, j), i): (-1)**j for i in range(k) for j in range(k)})
    empty = Operation(k, 2, {})

    def combine(a, b, sign):
        out = Counter(a.entries)
        out.update({w: sign*v for w, v in b.entries.items()})
        return Operation(k, 2, {w: v for w, v in out.items() if v})

    menus = [
        [square]*d, [square] + [empty]*(d-1),
        [combine(square, radial, (-1)**i) for i in range(d)],
        [combine(empty, square, (-1)**i) for i in range(d)],
        [radial] + [empty]*(d-1),
    ]
    data = []
    for inner in menus:
        by_fold = {}
        unseen, parity = [], []
        for word in product(range(k), repeat=d):
            op = Operation(k, d, {(word, 0): 1})
            ordered = merged_folds(op, inner)
            if inner == menus[0]:
                assert ordered == derivative(op.fold(), square.fold())
            code = tuple(sorted(word))
            ref, fold = by_fold.setdefault(code, (word, ordered))
            if fold != ordered:
                unseen.append([ref, word])
            if any((fold.get(j, 0)-ordered.get(j, 0)) % 2 for j in set(fold) | set(ordered)):
                parity.append([ref, word])
        data.append([len(unseen), len(parity), unseen[:1]])
    assert [not r[0] for r in data] == [True, False, True, False, True]
    assert [not r[1] for r in data] == [True, False, True, True, True]
    return data


def triangle():
    """Rebuild the two signed hosts before extracting their difference tensor."""
    unit = [tuple(int(i == j) for j in range(9)) for i in range(9)]
    host = []
    for i, j, k in product(range(3), repeat=3):
        a, b, c = unit[3*i+j], unit[3*j+k], unit[3*i+k]
        if i == k == 0:
            delta = tuple(int(l == (j+1) % 3) - int(l == (j+2) % 3) for l in range(9))
            host.extend([(a, tuple(x-y for x, y in zip(b, delta)), c), (a, delta, c)])
        else:
            host.append((a, b, c))
    assert len(host) == 30 and coefficients(SHAPE, host) == TARGET
    altered = [(a, b, tuple(-x for x in c) if h in (1, 5, 9) else c)
               for h, (a, b, c) in enumerate(host)]
    diff = [x-y for x, y in zip(coefficients(SHAPE, altered), TARGET)]
    error = Operation(9, 2, {(divmod(h//9, 9), h % 9): z for h, z in enumerate(diff) if z})
    square = Operation(9, 2, {((i, i), i): 1 for i in range(9)})
    assert not error.fold() and not error.boundary()
    assert not merged_folds(error, [square]*2)
    separated = error.graft(0, square).fold()
    assert len(separated) == 6 and sum(z*z for z in diff) == 24
    return dict(nonzero=sorted(error.entries.items()), first=sorted(separated.items()))


def run(times, inputs):
    return dict(triangle=triangle(), cycle=cycle_graft(),
                jets=[check_content(mu) for d in range(2, 6)
                      for mu in product(range(d+1), repeat=3) if sum(mu) == d],
                grafts=[signed_grafts(d) for d in range(2, 6)])
