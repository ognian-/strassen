"""Independent exact controls for the larger constructions. Run after verify.py."""

from itertools import combinations, product

from verify import (
    F,
    I,
    J,
    Q,
    adj,
    basis,
    dyad,
    extra,
    mm,
    mul,
    plus,
    prodrows,
    rank,
    read,
    rotate,
    targets,
    twist,
    unit,
)


def independent_mod(rows, p):
    b = {}
    keep = []
    for j, row in enumerate(rows):
        v = [int(x) % p for x in row]
        for k, r in b.items():
            f = v[k]
            if f:
                v = [(a - f * c) % p for a, c in zip(v, r)]
        if any(v):
            k = next(k for k, vk in enumerate(v) if vk)
            b[k] = [x * pow(v[k], -1, p) % p for x in v]
            keep.append(j)
    return keep


def six():
    # A primitive 60th root specializes into F_61. Bars are evaluated
    # by inverting the root BEFORE specialization. All denominators survive.
    p = 61
    root = 2
    assert pow(root, 60, p) == 1 and all(pow(root, m, p) != 1 for m in (30, 20, 12))
    samples = [(k, k) for k in range(11)]
    labels = [str(k) for k in range(11)]
    for k, l in product(range(1, 6), range(1, 10)):
        a, b = pow(root, 10 * k, p), pow(root, 6 * l, p)
        if a == b:
            assert 10 * k == 6 * l
            continue

        def zbar(a, b):
            return (1 - b) * pow(a - b, -1, p) % p

        w = zbar(a, b)
        z = a * w % p
        assert z == zbar(pow(a, -1, p), pow(b, -1, p))
        assert pow(z, 6, p) == pow(w, 6, p)
        assert pow(z - 1, 10, p) == pow(w - 1, 10, p)
        samples.append((z, w))
        labels.append(f"{k}/{l}")
    D = [
        [pow(z, i, p) * pow(w, j, p) % p for i, j in product(range(6), repeat=2)]
        for z, w in samples
    ]
    E = [[pow(v, i, p) for v in (z, w) for i in range(11)] for z, w in samples]
    keep = independent_mod(D, p)
    ecoords = independent_mod([E[k] for k in keep], p)
    assert len(keep) == 36 and len(ecoords) == 19
    print(
        "six sites: number of samples, D and stacked E minor sizes, products",
        len(samples),
        len(keep),
        len(ecoords),
        2 * len(keep) + len(ecoords),
    )
    print(
        "selected z (integers or k/l as line indices)",
        ", ".join(labels[i] for i in keep),
    )
    print(
        "give three phases to 1-based positions",
        [i + 1 for i in ecoords],
        "and two phases to the rest",
    )


def quartet():
    # w=(1,z) for four chosen metric rays. Gaussian integer arithmetic
    # is exact here, with every coordinate bounded by 1000.
    zs = [-1j, -2j, 1 - 1j, 2 - 1j]
    metrics = [I, (2, 0, 0, 1), (3, -1, -1, 2), (3, -1, -1, 1)]

    def linear(col):
        return tuple(v for a in col for v in (int(a.real), -int(a.imag)))

    slots = []
    for j, z in enumerate(zs):
        w = (1, z)
        weight = 1
        # common numerator times 1/prod_{l!=j}(z_j-z_l)
        for k, l in combinations([k for k in range(4) if k != j], 2):
            weight *= zs[l] - zs[k]
        weight *= (-1) ** j
        u = (weight, z * weight)
        for phase in [1, 1 + 1j, 1j][: 3 if j < 3 else 2]:
            slots.append((linear(mul(phase, u)), linear(mul(phase.conjugate(), w))))
    assert rank(prodrows(slots)) == 11
    assert extra(slots, targets(2, 2) + targets(2, 2, J)) == 0
    assert [extra(slots, adj(G)) for G in [*metrics, (3, 0, 0, 1)]] == [3, 3, 3, 3, 4]
    # Even selection from this concrete list fails with seven.
    assert not any(extra(list(s), targets(2, 2)) == 0 for s in combinations(slots, 7))
    print(
        "four exceptional metrics: extra 3,3,3,3 and 4 for control. All 330 seven-element subsets fail."
    )
    for V, expected in [(I, 3), (J, 3), ((1, 0, 0, -1), 4)]:
        base = twist(read(), V)
        allrot = base + [rotate(pair, s) for pair in base for s in [-1, 1]]
        assert rank(prodrows(allrot)) == 11
        assert extra(allrot, adj(I)) == expected
    print("after rotation completion: standard, quarter-turn, reflected extra 3,3,4")


def recursive():
    old = read()
    Z = prodrows(old)
    ins = targets(2, 2, J)
    assert rank(Z + ins) == 11
    _, extract = basis(Z + ins)
    for idx in [1, 3, 4, 6]:
        extract(dyad(*rotate(old[idx - 1])))
    # B is stored by columns. E12 is B coordinate 2.
    for ai, bi in [(1, 0), (1, 2), (1, 2), (3, 2)]:
        assert all(z[4 * ai + bi] == 0 for z in Z)
    assert [r[4:8] for r in ins[:2]] == [unit(4, 0), unit(4, 2)]
    assert [tuple(r[4 * i + 2] for i in range(4)) for r in ins[1::2]] == [
        unit(4, 1),
        unit(4, 3),
    ]

    def kron(p, q):
        return (dyad(p[0], q[0]), dyad(p[1], q[1]))

    def outer_target(p, q):
        return tuple(
            p[4 * i + j] * q[4 * k + l] for i, k, j, l in product(range(4), repeat=4)
        )

    slots = [kron(p, q) for p in old for q in old]
    extra_slots = [kron(p, rotate(old[idx - 1])) for p in old for idx in [1, 2, 3, 6]]
    rows = prodrows(slots)
    allrows = rows + prodrows(extra_slots)
    angle = [outer_target(p, q) for p in targets(2, 2) for q in ins]
    raw = [outer_target(p, q) for p in targets(2, 2) for q in targets(2, 2)]
    assert rank(rows + raw) == 49 and rank(rows + angle) == 65
    assert rank(allrows + raw + angle) == 77 == rank(allrows)
    print(
        "recursive: 49 independent, quotient dimension 16, explicit 77-product completion"
    )


def loops():
    swap = (0, 1, 1, 0)

    def bracket(u, v):
        return plus(mm(u, v), mul(-1, mm(v, u)))

    assert bracket(mul(-1, F), swap) == mul(2, J)
    assert bracket(mul(-1, F), mul(2, J)) == mul(4, swap)
    assert bracket(swap, mul(2, J)) == mul(4, F)
    # e^h=2, s=eps*h, t=eta*h. Sum the four sign readings.
    c = Q(5, 4)
    d = Q(3, 4)

    def exp_h(X, sign):
        return plus(mul(c, I), mul(sign * d, X))

    cells = {}
    for e, n in product([1, -1], repeat=2):
        X = mul(-1, F)
        H = mm(mm(exp_h(X, e), exp_h(swap, n)), mm(exp_h(X, -e), exp_h(swap, -n)))
        cells[e, n] = H
    assert rank(list(cells.values())) == 4
    rows = [
        plus(*(mul(Q(e**i * n**j, 4), H) for (e, n), H in cells.items()))
        for i, j in [(0, 0), (1, 1), (0, 1), (1, 0)]
    ]
    coeffs = (
        c * c - d * d * (c * c + d * d),
        2 * c * c * d * d,
        c * d * 2 * d * d,
        d * d * 2 * c * d,
    )
    assert rows == [mul(g, M) for g, M in zip(coeffs, [I, J, swap, F])]
    assert rank([r for H in cells.values() for r in targets(2, 2, H)]) == 16
    print(
        "four signed rectangles: I,J,S,F coefficients",
        *[str(g) for g in coeffs],
        "rank 16",
    )


if __name__ == "__main__":
    assert __debug__
    loops()
    six()
    quartet()
    recursive()
