"""Fresh blind comparisons on all registered spiral and line addresses."""

from time import perf_counter

import numpy as np

from ..fiftyfive import ulamfields as lv
from ..fiftyfive._ulamsites import counts, pcg, rounded
from .wavekeys import BANDS, read

REQUIRES = ("wavekeys",)
NAMES = (*lv.NAMES, "translated")
K = len(NAMES)


def waves(first, n, g, hidden):
    x = first + np.arange(n + 2) + 0.5
    theta = g[:, None] * np.log(x)[None, :]
    den = g[:, None] ** 2 + 0.25
    pred = -(np.cos(theta) + 2 * g[:, None] * np.sin(theta)) / den
    masked = pred[:32]
    panels = masked.reshape(8, 4, -1)[
        np.arange(8)[:, None], np.argsort(hidden, axis=1)
    ].sum(axis=0)
    z = np.vstack((masked, panels, pred[32:40].sum(axis=0), pred[40:].sum(axis=0)))
    return z, np.diff(z * np.sqrt(x), axis=1)


def sites(dest, obs, z, step):
    n, a, shift, perm, b, logged, smooth, residue = obs
    for field, centre in (("cumulative", False), ("within", True)):
        lv.sliced(dest, (field, "primary"), z, residue, a, centre)
        lv.sliced(dest, (field, "permuted"), z[-K:], residue[perm], a, centre)
        lv.sliced(dest, (field, "other"), z[-K:], residue, shift, centre)
        lv.sliced(dest, (field, "smooth"), z[-K:], smooth, a, centre)
    prediction = step * b
    diff = logged - b
    for field, centre in (("prime", False), ("odd", True)):
        take = np.where(n & 1, a, 2) if centre else a
        alt = np.where(n & 1, shift, 2) if centre else shift
        lv.sliced(dest, (field, "primary"), prediction, diff, take, centre)
        lv.sliced(dest, (field, "permuted"), prediction[-K:], diff[perm], take, centre)
        lv.sliced(dest, (field, "other"), prediction[-K:], diff, alt, centre)
        w = 1 + int(centre)
        lv.sliced(dest, (field, "smooth"), w * step[-K:], logged - w, take, centre)


def populations(dest, r, c, p, n, b, step):
    h = r * 4 // 3
    labels = n.reshape(6, h)
    rng = pcg(650000 + 10 * r + c)
    ids = np.arange(h) // (h // 2)
    perms = np.stack([lv.permutation(v, ids, rng) for v in labels])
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
        estimates = lv.triples(probabilities)
        keep = [0, *range(-K, 0)]
        moved = probabilities[keep]
        moved[:, -1] = moved[:, -1, ::-1]
        for kind, bits, f in (
            ("primary", marks, estimates),
            ("permuted", shuffled[:, half], estimates[keep]),
            ("other", changed, lv.triples(moved)),
            (
                "smooth",
                marks,
                lv.triples(np.concatenate((one, w[-K:]), axis=0) * intensity),
            ),
        ):
            x = counts(bits)[lv.MASKS] - f[0]
            z = f[1:] - f[0]
            lv.record(dest, ("triple", kind, j), x @ x, z @ x, (z * z).sum(axis=1))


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
            *[list(map(rounded, x[-K:])) for x in (cross, energy, gain)],
        ]
        if kind == "primary":
            single = gain[:32].reshape(8, 4)
            test = lv.rank_blind(single, hidden)
            test["blind_scores"] = [list(map(rounded, r)) for r in single]
            test["strict_panel_win"] = bool(gain[-K] > max(0, *gain[1 - K :]))
            test["clears"] = test["strict_panel_win"] and test["corrected_tail"] < 0.05
            row["reverse"] = test
    return result


def band(a, b, p, weights, data):
    results = {(c, key): {} for c in (1, 2) for key in ("fixed", str(a))}
    base = weights[: (2 * a - 1) ** 2 + 1].sum(dtype=np.longdouble)
    freq = {
        key: np.concatenate(
            (
                lv.blind(data, key),
                np.asarray(data[key]["panels"]["translated"], dtype=float),
            )
        )
        for key in ("fixed", str(a))
    }
    for r in range(a, b + 1):
        block = (2 * r - 1) ** 2
        n = 8 * r
        obs = {c: lv.geometry(r, c, p, weights, base) for c in (1, 2)}
        # The line reassigns only the drawing. No downstream term uses ambient coordinates.
        for c in obs:
            line = np.arange(block + c, block + c + n)
            assert np.array_equal(obs[c][0], line)
            assert np.array_equal(obs[c][1], (line - block - c) % (2 * r) // r)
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
    p, weights = lv.arithmetic((2 * BANDS[-1][1] + 1) ** 2 + 1)
    times["arithmetic"] = perf_counter() - stamp
    data = read(inputs)
    for a, b in BANDS:
        stamp = perf_counter()
        result[a] = band(a, b, p, weights, data)
        times[f"band{a}"] = perf_counter() - stamp
    scores = [
        r["reverse"] for v in result.values() for g in v.values() for r in g.values()
    ]
    first = next(iter(result.values()))
    replicated = [
        [k, f]
        for k, g in first.items()
        for f in g
        if all(v[k][f]["reverse"]["clears"] for v in result.values())
    ]
    assert len(scores) == 80
    return {
        "panel_order": NAMES,
        "results": result,
        "replicated": replicated,
        "best_single": max(r["wins"] for r in scores),
        "pass_count": sum(r["clears"] for r in scores),
        "panel_wins": sum(r["strict_panel_win"] for r in scores),
    }
