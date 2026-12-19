"""Restoring directions with integral local maps even when copies can mix."""

import json
from functools import lru_cache
from .. import label_pilot as p


def convolution(a, b):
    v = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            v[i + j] += x * y
    return v


def relation(group):
    # A primitive direction contraction kills every normalized row
    # modulo seven. Cancel all polynomials of total degree at most five.
    first, second = sorted({a for a, b in group})[:2]
    h = [b * ((a == first) - (a == second)) for a, b in group]
    if not any(h) or any(
        sum(w * r[j::6][i] for i, w in enumerate(h)) % 7
        for r in p.matrix(group, True)
        for j in range(6)
    ):
        raise ArithmeticError("relation")
    return h


@lru_cache(None)
def checked(group):
    result = p.block(group)
    if not result["separately_saturated"][2]:
        result = p.block(group, True)
    return result


def partition(code):
    labels = sorted({code(a, b) for a, b in p.KEYS})
    groups = [tuple((a, b) for a, b in p.KEYS if code(a, b) == j) for j in labels]
    if len(set(map(len, groups))) != 1:
        raise ArithmeticError("balance")
    rows = []
    for group in groups:
        r = dict(checked(group), keys=group)
        if (
            len(group) in (12, 18)
            and len({b for a, b in group}) == 6
            and len({a for a, b in group}) * 6 == len(group)
        ):
            r["relation"] = relation(group)
        if "decoder" not in r:
            # One bit at Y selects a piece of this retained label at X.
            pieces = [tuple(k for k in group if (sum(k) % 2) == j) for j in range(2)]
            r["split"] = [checked(h)["decoder"] for h in pieces]
        rows.append(r)
    source = list(map(sum, zip(*(r["packet"] for r in rows))))
    target = [36, 180]
    fused = [p.lower(source, target, b) for b in range(3)]
    hard = any("decoder" not in r for r in rows)
    if hard and not all("relation" in r and r["separately_saturated"][2] for r in rows):
        raise ArithmeticError("need a lower bound")
    return dict(
        blocks=rows, source=source, fused=fused, separate=[len(groups[0]), 1 + int(hard), 1]
    )


def run(times, inputs):
    pilot = json.loads((inputs / "label_pilot.json").read_text())
    results = {
        name: partition(code)
        for name, code in (
            ("lines", lambda a, b: a),
            ("parabolas", lambda a, b: b * pow(a, -2, 7) % 7),
            ("checker", lambda a, b: (a + b) % 2),
            ("strips", lambda a, b: (a - 1) // 3),
            ("pairs", lambda a, b: (a - 1) // 2),
        )
    }
    for name in ("lines", "parabolas"):
        if results[name]["source"] != [6 * v for v in pilot["partial"][name]["packet"]]:
            raise ArithmeticError("control")
    target = pilot["marked"][:2]
    copies = []
    # Evaluate the Taylor coefficients of the local log mass after scaling
    # lambda by log 7. The first coefficient is minus the mean.
    for r in results.values():
        a = r["source"]
        if sum(a) != 216:
            raise ArithmeticError("mass")
        r["scaled_slope"] = p.exponent(pilot["joint"]["packet"]) - p.exponent(a)
        r["unit_ratio"] = a[0]
    # One strip instance, then repeated pairs of parallel lines.
    a = results["strips"]["source"]
    b = target
    for n in range(1, 7):
        fused = [p.lower(a, b, i) for i in range(n + 2)]
        if fused[n] != 1 or fused[n + 1] != 1:
            raise ArithmeticError("fused")
        copies.append(
            dict(
                n=n, source=a, target=b, fused=fused, exact={0: 18 * 12 ** (n - 1), n: 2, n + 1: 1}
            )
        )
        a = convolution(a, results["pairs"]["source"])
        b = convolution(b, target)
    a = pilot["joint"]["packet"]
    joint = [p.lower(convolution(a, a), convolution(target, target), b) for b in range(5)]
    return dict(
        partitions=results,
        copies=copies,
        unmarked_square=dict(fused=joint, upper=[1296, 72, 4, 2, 1]),
    )
