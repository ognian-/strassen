"""Fixed tests on complete Ulam rings. Scores concern observations, not the operator rank."""

from itertools import combinations
from math import comb, isqrt, log, pi
from time import perf_counter

import numpy as np

from ._ulamsites import counts, pcg, primes, rounded
from .ulamfreq import BANDS, NAMES, read

REQUIRES = ("ulamfreq",)

TRIPLES = tuple(combinations(range(6), 3))
MASKS = [sum(1 << j for j in t) for t in TRIPLES]
WHEEL = np.array([15 / 4 if j % 2 and j % 3 and j % 5 else 0 for j in range(30)])
PREFIX = np.cumsum(WHEEL - 1) + 1
assert PREFIX[0] == 0 and PREFIX[-1] == 1


def arithmetic(n):
    p = primes(n)
    out = np.zeros(n + 1)
    ids = np.flatnonzero(p)
    out[ids] = np.log(ids)
    for j in map(int, ids[ids <= isqrt(n)]):
        a = j * j
        while a <= n:
            out[a] = out[j]
            a *= j
    return p, out


def blind(data, key):
    """Arrange candidate frequencies in hidden order, then retain only frequency values."""
    panels = data[key]["panels"]
    x = np.array([panels[n] for n in NAMES], dtype=float)
    blind = np.take_along_axis(x[:4].T, np.asarray(data["hidden"]), axis=1).ravel()
    return np.concatenate([blind, x[4]])


def waves(first, n, g, hidden):
    """Sample half-integers on both sides. Include the label for the shifted origin."""
    x = first + np.arange(n + 2) + 0.5
    theta = g[:, None] * np.log(x)[None, :]
    den = g[:, None] ** 2 + 0.25
    pred = -(np.cos(theta) + 2 * g[:, None] * np.sin(theta)) / den
    summed = (
        pred[:32]
        .reshape(8, 4, -1)[np.arange(8)[:, None], np.argsort(hidden, axis=1)]
        .sum(axis=0)
    )
    z = np.vstack((pred[:32], summed, pred[32:].sum(axis=0)))
    return z, np.diff(z * np.sqrt(x), axis=1)


def arc(r, shift=0):
    return ((np.arange(8 * r) - shift) % (2 * r)) // r


def permutation(n, side, rng):
    ix = np.arange(len(n))
    for part in (0, 1):
        for residue in range(30):
            ind = np.arange((residue - int(n[0])) % 30, len(n), 30)
            active = ind[side[ind] == part]
            original = active.copy()
            rng.shuffle(active)
            ix[original] = active
    assert np.array_equal(n % 30, n[ix] % 30) and np.array_equal(side, side[ix])
    return ix


def geometry(r, c, p, weights, base):
    first = (2 * r - 1) ** 2 + c
    side = np.arange(4)
    t = np.arange(1 - r, r + 1)
    n = (c + 4 * r * r + (2 * side[:, None] - 3) * r + t).ravel()
    assert np.array_equal(n, np.arange(first, first + 8 * r))
    x = n + 0.5
    # Carry the prefix in extended precision, adding one ring locally.
    psi = np.cumsum(weights[n], dtype=np.longdouble) + (
        base + np.longdouble(weights[first - 1]) * (c == 2)
    )
    y = np.asarray(
        (psi - x + log(2 * pi) + np.log1p(-1 / x**2) / 2) / np.sqrt(x), dtype=float
    )
    a = arc(r)
    perm = permutation(n, a, pcg(550000 + 10 * r + c))
    b = WHEEL[n % 30]
    sites = p[n] * np.log(n)
    cumul = y - PREFIX[n % 30] / np.sqrt(x)
    return n, a, arc(r, r // 2), perm, b, sites, y, cumul


def record(dest, name, y, zy, zz):
    values = dest.get(name)
    if values is None:
        values = dest[name] = np.zeros((2, len(zz) + 1))
    values[0, 0] += y
    values[0, 1:] += zy
    values[1, 1:] += zz


def sliced(dest, keys, z, y, a, centred):
    # Expanding the residual norm after centring avoids forming a different
    # dense prediction matrix for every arc and every control.
    for j in (0, 1):
        mask = (a == j).astype(float)
        x = y * mask
        zz = np.einsum("ij,ij,j->i", z, z, mask)
        if centred:
            x -= mask * (x.sum() / mask.sum())
            zz -= (z @ mask) ** 2 / mask.sum()
        record(dest, (*keys, j), x @ x, z @ x, zz)


def sites(dest, obs, z, step):
    n, a, shift, perm, b, logged, smooth, residue = obs
    for field, centre in (("cumulative", False), ("within", True)):
        sliced(dest, (field, "primary"), z, residue, a, centre)
        sliced(dest, (field, "permuted"), z[-5:], residue[perm], a, centre)
        sliced(dest, (field, "other"), z[-5:], residue, shift, centre)
        sliced(dest, (field, "smooth"), z[-5:], smooth, a, centre)
    prediction = step * b
    diff = logged - b
    for field, centre in (("prime", False), ("odd", True)):
        mask = np.ones(len(n), dtype=bool) if not centre else (n & 1).astype(bool)
        # Excluded entries receive a third arc ID and cannot enter either sum.
        take = np.where(mask, a, 2)
        alt = np.where(mask, shift, 2)
        sliced(dest, (field, "primary"), prediction, diff, take, centre)
        sliced(dest, (field, "permuted"), prediction[-5:], diff[perm], take, centre)
        sliced(dest, (field, "other"), prediction[-5:], diff, alt, centre)
        w = 1 + int(centre)
        sliced(dest, (field, "smooth"), w * step[-5:], logged - w, take, centre)


def triples(prob):
    """Expected counts, excluding groups with further marks outside each triple."""
    assert prob.min() >= 0 and prob.max() < 1
    prob = np.ascontiguousarray(prob[:, :, (prob > 0).sum(axis=1).max(axis=0) >= 3])
    empty = (1 - prob).prod(axis=1)
    odds = prob / (1 - prob)
    return np.array(
        [
            np.einsum("ij,ij,ij,ij->i", empty, odds[:, i], odds[:, j], odds[:, k])
            for i, j, k in TRIPLES
        ]
    ).T


def populations(dest, r, c, p, n, b, step):
    h = r * 4 // 3
    labels = n.reshape(6, h)
    rng = pcg(650000 + 10 * r + c)
    ids = np.arange(h) // (h // 2)
    perms = np.stack([permutation(v, ids, rng) for v in labels])
    actual = p[labels]
    shuffled = np.take_along_axis(actual, perms, axis=1)
    for j in (0, 1):
        half = slice(j * h // 2, (j + 1) * h // 2)
        marks = actual[:, half]
        changed = marks.copy()
        changed[-1] = changed[-1, ::-1]
        one = np.ones((1, 6, h // 2))
        w = 1 + step.reshape(-1, 6, h)[:, :, half]
        intensity = 1 / np.log(labels[:, half])
        baseline = b.reshape(6, h)[:, half] * intensity
        probabilities = np.concatenate((one, w), axis=0) * baseline
        estimates = triples(probabilities)
        moved = probabilities[[0, -5, -4, -3, -2, -1]]
        moved[:, -1] = moved[:, -1, ::-1]
        for kind, bits, f in (
            ("primary", marks, estimates),
            ("permuted", shuffled[:, half], estimates[[0, -5, -4, -3, -2, -1]]),
            ("other", changed, triples(moved)),
            (
                "smooth",
                marks,
                triples(np.concatenate((one, w[-5:]), axis=0) * intensity),
            ),
        ):
            x = counts(bits)[MASKS] - f[0]
            z = f[1:] - f[0]
            record(dest, ("triple", kind, j), x @ x, z @ x, (z * z).sum(axis=1))


def rank_blind(single, hidden):
    hits = 0
    ranking = []
    for row, order in zip(single, hidden, strict=True):
        true = order.index(0)
        q = sum(x >= row[true] for x in row) - 1
        hits += int(q == 0)
        ranking.append(int(q + 1))
    numerator = sum(comb(8, k) * 3 ** (8 - k) for k in range(hits, 9))
    return {
        "ranks": ranking,
        "wins": hits,
        "corrected_tail": min(1, 80 * numerator / 4**8),
    }


def summarize(scores, hidden):
    result = {}
    for (field, kind, j), parts in sorted(scores.items()):
        y = parts[0, 0]
        cross, energy = parts[:, 1:]
        gain = (2 * cross - energy) / y
        assert y > 0 and energy.min() >= 0 and gain.max() <= 1
        row = result.setdefault(f"{field}/{'AB'[j]}", {})
        row[kind] = [
            rounded(y),
            *[list(map(rounded, x[-5:])) for x in (cross, energy, gain)],
        ]
        if kind == "primary":
            single = gain[:32].reshape(8, 4)
            test = rank_blind(single, hidden)
            test["blind_scores"] = [list(map(rounded, r)) for r in single]
            test["clears"] = bool(
                gain[-5] > max(0, *gain[-4:]) and test["corrected_tail"] < 0.05
            )
            row["reverse"] = test
    return result


def band(a, b, p, weights, data):
    results = {(c, key): {} for c in (1, 2) for key in ("fixed", str(a))}
    base = weights[: (2 * a - 1) ** 2 + 1].sum(dtype=np.longdouble)
    freq = {key: blind(data, key) for key in ("fixed", str(a))}
    for r in range(a, b + 1):
        block = (2 * r - 1) ** 2
        n = 8 * r
        obs = {c: geometry(r, c, p, weights, base) for c in (1, 2)}
        for key, g in freq.items():
            z, steps = waves(block, n, g, data["hidden"])
            for c in (1, 2):
                out = results[c, key]
                step = steps[:, c - 1 : c - 1 + n]
                sites(out, obs[c], z[:, c : c + n], step)
                if r % 3 == 0:
                    populations(out, r, c, p, obs[c][0], obs[c][4], step)
        base += weights[block + 1 : block + 1 + n].sum(dtype=np.longdouble)
    return {
        f"{c}/{'fixed' if key == 'fixed' else 'scaled'}": summarize(
            rows, data["hidden"]
        )
        for (c, key), rows in results.items()
    }


def run(times, inputs):
    result = {}
    stamp = perf_counter()
    p, weights = arithmetic((2 * BANDS[-1][1] + 1) ** 2 + 1)
    times["arithmetic"] = perf_counter() - stamp
    data = read(inputs)
    for a, b in BANDS:
        stamp = perf_counter()
        result[a] = band(a, b, p, weights, data)
        times[f"band{a}"] = perf_counter() - stamp
    return {
        "panel_order": NAMES,
        "energy_key": "baseline squared norm, cross, predicted squared norm, relative squared error reduction",
        "results": result,
    }
