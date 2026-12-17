"""Exact angular observables and candidate rankings, with the labels held out of scoring."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product

from .cycles import generators, graphs, transport
from .frames import frame
from .geometry import evaluate, multiply, profile
from .higher import tables
from .lift import lift, support
from .obstruction import representatives
from .optimize import _install, checked_scheme
from .panels import bits
from .pascal_routes import gamma_pairing
from .recovery import SHAPE, TARGET, sources
from .search import minimum_recipes
from .shared import compile_host, interval
from .shared_edits import panels


@lru_cache(maxsize=16384)
def cosine2(x, y, gamma=False):
    """Projective angle of forms. Optional independent shape-one-half Gamma inputs."""
    if len(x) != len(y) or not any(x) or not any(y):
        raise ValueError("two nonzero forms of the same width required")

    def dot(u, v):
        value = sum(a*b for a, b in zip(u, v))
        return 2*value + sum(u)*sum(v) if gamma else value

    return Fraction(dot(x, y)**2, dot(x, x)*dot(y, y))


@lru_cache(maxsize=65536)
def angles(x, y):
    p, q, r = (cosine2(a, b) for a, b in zip(x, y))
    # Trace of the product of the two rank-one tangent-space projectors.
    planes = (2*(p+q+r)+4*p*q*r + (len(x[0])-4)*q*r +
              (len(x[1])-4)*p*r + (len(x[2])-4)*p*q)
    return (p+q+r, p*p+q*q+r*r, p*q*r, p*q+q*r+r*p-2*p*q*r,
            sum(cosine2(a, b, True) for a, b in zip(x, y)), planes)


def _oriented(v):
    sign = next(x for x in v if x)
    return tuple(sign*x for x in v)


def scores(host):
    """Lower costs and higher alignments score better. No optimization or lift here."""
    weight = sum(sum(map(abs, f)) for term in host for f in term)
    required = sum(len({_oriented(v) for v in group if sum(map(abs, v)) > 1})
                   for group in zip(*host))
    cols = zip(*(angles(x, y) for x, y in combinations(host, 2)))
    return dict(light=-weight, reuse=-required, **dict(zip(
        ("align", "sharp", "tensor", "tangent", "gamma", "planes"), map(sum, cols))))


def ranking(examples):
    """AUC with half-credit ties. Report the full top tie, never a lucky tie-break."""
    n = len(examples)
    pos = sum(label for label, _ in examples)
    result = dict(total=n, positives=pos, scores={})
    if not 0 < pos < n:
        return result
    for name in examples[0][1]:
        groups = defaultdict(Counter)
        for label, values in examples:
            groups[values[name]][bool(label)] += 1
        wins, negatives = 0, 0
        for key in sorted(groups):
            c = groups[key]
            wins += c[True]*(2*negatives+c[False])
            negatives += c[False]
        top = groups[max(groups)]
        result["scores"][name] = dict(auc=Fraction(wins, 2*pos*(n-pos)),
                                     top=(top[True], top.total()))
    return result


def completion():
    """Only atoms that individually occur in a minimum. Exclude self-pairings."""
    shape = (4,)*3
    target = multiply(2)
    recipes = tuple(minimum_recipes(shape, target, 7))
    atoms = sorted(set().union(*recipes))
    terms = dict(zip(atoms, representatives(shape, atoms)))
    keys = {atom: frame(atom) for atom in atoms}
    rows, root = [], []
    for a, b in combinations(atoms, 2):
        residual = target ^ evaluate(shape, (a, b))
        p = profile(shape, residual)
        features = scores((terms[a], terms[b]))
        features.update(mass=-sum(p.moment()), moment2=-sum(p.moment(2)),
                        frame=int(keys[a] is not None and keys[a] == keys[b]))
        label = any(a in r and b in r for r in recipes)
        rows.append((label, features))
        if a == (1, 1, 1):
            root.append(rows[-1])
    return dict(recipes=len(recipes), atoms=len(atoms), pairs=ranking(rows), root=ranking(root))


def lift_panel(sample=None):
    """Separate presentations of two fixed targets and a five-output sample."""
    out = {}
    shape = (3, 4, 3)
    for t in (10001720585, 10001978130):
        target = bits(shape, t)
        rows = []
        for recipe in minimum_recipes(shape, t, 6):
            score = scores(representatives(shape, recipe))
            rows.append((lift(shape, recipe, target) is not None, score))
        out[str(t)] = ranking(rows)
    sample = tables() if sample is None else sample
    shape = (4, 4, 5)
    groups = defaultdict(list)
    for record in sample["records"]:
        recipe = record["recipe"]
        score = scores(representatives(shape, recipe))
        label = lift(shape, recipe, bits(shape, record["tensor"])) is not None
        groups[len(recipe)].append((label, score))
    for k, examples in groups.items():
        out["size_"+str(k)] = ranking(examples)
    out["sample"] = ranking(sum(groups.values(), []))
    return out


def _canonical(term):
    a, b, c = term
    t = next(x for x in a if x)*next(x for x in b if x)
    return _oriented(a), _oriented(b), tuple(t*x for x in c)


def flips(host):
    """All two-term unit shears on a shared factor. Quotient signs and product order."""
    seen = set()
    supports = set(map(support, host))
    for i, j in combinations(range(len(host)), 2):
        for m in range(3):
            u, v = (list(g[m:]+g[:m]) for g in (host[i], host[j]))
            if _oriented(u[0]) != _oriented(v[0]):
                continue
            if u[0] != v[0]:
                v[0] = u[0]
                v[1] = tuple(-x for x in v[1])
            for (p, q), sign in product(((u, v), (v, u)), (1, -1)):
                a = tuple(x-sign*y for x, y in zip(p[1], q[1]))
                b = tuple(y+sign*x for x, y in zip(p[2], q[2]))
                if not any(a) or not any(b) or max(map(abs, a+b)) > 1:
                    continue
                new = ((p[0], a, p[2]), (p[0], q[1], b))
                pair = tuple(sorted(_canonical(t[-m:]+t[:-m]) for t in new))
                old = {support(host[i]), support(host[j])}
                fresh = set(map(support, pair))
                if len(fresh) < 2 or fresh == old or fresh & (supports-old):
                    continue
                key = (i, j, pair)
                if key not in seen:
                    seen.add(key)
                    yield (i, j), _install(host, (i, j), pair)


def _price(host):
    lo, hi = interval(compile_host(host))
    if lo != hi:
        raise ArithmeticError("unresolved shared cost")
    return hi


def _delta(base, trial):
    return {k: trial[k]-v for k, v in base.items()}


def flip_panel(cache=None):
    out = {}
    for name, scheme in sources(cache):
        host = tuple(g.factors for g in scheme.terms)
        old, cost = scores(host), _price(host)
        records, examples = [], []
        for pair, trial in flips(host):
            features = _delta(old, scores(trial))
            after = _price(trial)
            checked_scheme(scheme, trial)
            examples.append((after < cost, features))
            records.append(dict(pair=pair, replacement=[trial[i] for i in pair],
                                changes=features, saving=cost-after))
        out[name] = dict(cost=cost, ranking=ranking(examples), records=records)
    return out


def _gram(arcs):
    result = []
    for graph in arcs:
        cycles = [{e: v for e, v in g.items() if e[0] < e[1] and v}
                  for g in generators(graph)]
        for z, w in product(cycles, repeat=2):
            for h, a, normal in product((2, 3, 4, 8), (Fraction(1, 2), 1, 2), (True, False)):
                result.append(gamma_pairing(z, w, 9, a, h, normalized=normal))
    return result


def window_panel(cache=None, saved=None):
    """Descriptive check on selected winners. Rebuild maps and prices even on cached data."""
    saved = panels(cache) if saved is None else saved
    out = {}
    for name, scheme in sources(cache):
        host = tuple(g.factors for g in scheme.terms)
        base = graphs(SHAPE, map(support, host), TARGET)
        before, cost, gram = scores(host), _price(host), _gram(base)
        rows, counts = [], Counter()
        for key in ("cyclic", "six", "selected"):
            for edit in saved[name][key]["edits"]:
                terms = tuple(tuple(tuple(v) for v in g) for g in edit["replacement"])
                trial = _install(host, edit["slots"], terms)
                after = graphs(SHAPE, map(support, trial), TARGET)
                maps = transport(base, after)
                counts["identical_maps"] += all(m["before"] == m["after"] for m in maps)
                counts["cyclic"] += bool(maps)
                counts["gram_entries"] += len(gram)
                if _gram(after) != gram:
                    counts["different_grams"] += 1
                score = _delta(before, scores(trial))
                price = _price(trial)
                if price != edit["optimum"]["upper"] or price != edit["optimum"]["lower"]:
                    raise ArithmeticError("campaign IV cost mismatch")
                rows.append((price < cost, score))
        out[name] = dict(counts=counts, ranking=ranking(rows))
    return out


def second_panel(cache):
    """Test fixed scores at distance exactly two on all four 23-product hosts."""
    def key(host):
        return tuple(sorted(map(_canonical, host)))

    results = {}
    for name, scheme in sources(cache):
        host = tuple(g.factors for g in scheme.terms)
        if len(host) != 23:
            continue
        first = list(flips(host))
        seen = {key(host)} | {key(t) for _, t in first}
        base = scores(host)
        fresh = []
        for pair, trial in first:
            for other, final in flips(trial):
                flag = key(final)
                if flag in seen:
                    continue
                seen.add(flag)
                changes = _delta(base, scores(final))
                fresh.append((pair, trial, other, final, changes))
        # Prices are evaluated only after constructing the panel and its features.
        cost = _price(host)
        records, examples = [], []
        for pair, trial, other, final, changes in fresh:
            price = _price(final)
            checked_scheme(scheme, final)
            examples.append((price < cost, changes))
            records.append(dict(path=[(p, [x[i] for i in p]) for p, x in
                                      ((pair, trial), (other, final))],
                                intermediate=_price(trial), changes=changes, saving=cost-price))
        results[name] = dict(cost=cost, ranking=ranking(examples), records=records)
    return results
