"""Run under Sage. Check a genus-two descent for the five-mode kernel."""

import json
from sage.all import AA, GF, QQ, NumberField, PolynomialRing, gcd, pari, prod, set_random_seed

from composition.seventeen.fox import block  # noqa: E402


def check(ok):
    if not ok:
        raise ArithmeticError("descent certificate")


def curve():
    R = PolynomialRing(QQ, names="X")
    X = R.gen()
    F = 4 * X**5 - 27 * X**4 + 84 * X**3 - 162 * X**2 + 156 * X - 27
    a, b, c, t = PolynomialRing(QQ, names="a,b,c,t").gens()
    x, z, y = block(a, b, c, 1)
    q = x + 2 * t * z + t * t * y
    U = t * t - (c + 7) * t / 2 + 3 - b / 2
    check(q.derivative(a) == 8 * U)
    check(q.subs({b: 2 * t * t - (c + 7) * t + 6}) == 4 * F(t))
    f = R(12**4 * 3 * F(X / 12))
    check(f.is_monic() and f.is_irreducible() and f.is_squarefree())
    return f


def orders(f):
    result = []
    for p in (11, 13):
        check(f.discriminant() % p != 0)
        counts = []
        for q in (p, p * p):
            field = GF(q)
            h = f.change_ring(field)
            counts.append(
                1 + sum(1 if not y else 2 * int(y.is_square()) for x in field for y in [h(x)])
            )
        a, b = counts
        result.append([p, a, b, (a * a + b) // 2 - p])
    check(gcd(result[0][-1], result[1][-1]) == 1)
    return result


def run():
    set_random_seed(18)
    f = curve()
    disc = [[int(p), int(e)] for p, e in f.discriminant().factor()]
    check([p for p, e in disc if e > 1] == [2, 3])
    K = NumberField(f, "z")
    z = K.gen()
    check(K.signature() == (3, 1) and K.class_number(proof=True) == 1)
    nf = K.pari_nf()
    primes = {p: K.primes_above(p) for p in (2, 3)}
    types = {
        p: sorted([int(v.ramification_index()), int(v.residue_class_degree())] for v in group)
        for p, group in primes.items()
    }
    for group in types.values():
        check(group == [[1, 1], [4, 1]])
    gens = list(K.unit_group(proof=True).gens_values())
    check(len(gens) == 4)
    for group in primes.values():
        for v in group:
            u = v.gens_reduced()[0]
            check(K.ideal(u) == v)
            gens.append(u)
    real = min(K.embeddings(AA), key=lambda e: e(z))
    all_classes = [prod((u for i, u in enumerate(gens) if h >> i & 1), K(1)) for h in range(256)]
    norm = [a for a in all_classes if a.norm().is_square()]
    candidates = [a for a in norm if real(a) > 0]
    sizes = [len(all_classes), len(norm), len(candidates)]
    local = []
    for p, points in [(3, [-108]), (2, [-118, -110, -100])]:

        def square(u):
            return all(pari.nfislocalpower(nf, v.pari_prime(), pari(u), 2) for v in primes[p])

        span = [K(1)]
        for i in points:
            y = f(i)
            e = int(y.valuation(p))
            check(e % 2 == 0 and (y / p**e) % (8 if p == 2 else 3) == 1)
            check(not any(square((i - z) * s) for s in span))
            span.extend([(i - z) * s for s in span])
        check(len(span) == 2 ** (len(primes[p]) - 1 + 2 * int(p == 2)))
        candidates = [a for a in candidates if any(square(a * s) for s in span)]
        local.append(dict(prime=p, points=points, classes=len(span)))
        sizes.append(len(candidates))
    check(candidates == [1])
    return dict(
        model=list(map(int, f.list())),
        discriminant=disc,
        field_discriminant=int(K.discriminant()),
        class_number=1,
        types=types,
        sizes=sizes,
        local=local,
        orders=orders(f),
    )


if __name__ == "__main__" or __name__.startswith("sage."):
    print(json.dumps(run()))
