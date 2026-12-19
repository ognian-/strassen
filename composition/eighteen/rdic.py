"""Find new lift obstructions away from the original base-58 centre."""

from collections import Counter
from ..seventeen.rdic import u, prev, basis, indices


def verify(c, obs):
    p = 1 << (c["arrival"] - 1)
    for j in range(len(obs[2][0])):
        x = sum(obs[k][i][j] * y for (k, i), y in zip(c["rows"], c["dual"], strict=True))
        if (x - p * (c["functional"] >> j & 1)) % (2 * p):
            raise ArithmeticError("dual")


def study(chart):
    loops = chart["loops"]
    obs = {b: u.observe(loops, b) for b in range(2, 100)}
    single = {b: u.flags(u.reduce_flags(rows)) for b, rows in obs.items()}
    states = [u.reduce_flags([])]
    for b in u.BASES:
        states.extend([u.reduce_flags(obs[b], v) for v in states])
    # Fit all gap directions on the six original axes, then with one extra
    # through base 32. Freeze this span before testing bases 33 through 99.
    reports = []
    for level in [2, 3]:
        fitted = []
        for m, v in enumerate(states):
            sep = basis(w for j in indices(m) for w in single[u.BASES[j]][level - 1])
            joint = u.flags(v)[level - 1]
            for w in joint:
                if prev.outside(basis(sep + fitted), w):
                    fitted.append(w)
        reports.append(
            dict(
                centre=chart["centre"],
                level=level,
                fitted=fitted,
                counts=Counter(),
                bases=Counter(),
                proofs=[],
                first=Counter(),
            )
        )
    for b in obs:
        if b in u.BASES:
            continue
        for m, state in enumerate(states[1:], 1):
            js = u.flags(u.reduce_flags(obs[b], state))
            axes = [u.BASES[j] for j in indices(m)] + [b]
            for answer in reports:
                level = answer["level"]
                joint = js[level - 1]
                sep = basis(w for x in axes for w in single[x][level - 1])
                if b <= 32:
                    lib = answer["fitted"]
                    for w in joint:
                        if prev.outside(basis(sep + lib), w):
                            lib.append(w)
                    continue
                gap = len(joint) - len(sep)
                tally = answer["counts"]
                tally["cases"] += 1
                if not gap:
                    continue
                tally["positive"] += 1
                lib = answer["fitted"]
                if len(basis(joint + lib)) - len(basis(sep + lib)) != gap:
                    continue
                tally["outside"] += 1
                answer["bases"][b] += 1
                rows = {(x, i): v for x in axes for i, v in enumerate(obs[x])}
                present = set(rows.values())
                proofs = answer["proofs"]
                for i, c in enumerate(proofs):
                    if prev.outside(sep, c["functional"]) and all(
                        obs[x][j] in present for x, j in c["rows"]
                    ):
                        tally["reused"] += 1
                        answer["first"][i] += 1
                        if c["base"] != b:
                            tally["cross_base"] += 1
                        break
                else:
                    c = prev.small(rows, len(loops), level, sep)
                    verify(c, obs)
                    proofs.append(dict(base=b, mask=m, gap=gap, **c))
    return reports


def run(times, inputs):
    return [r for c in u.charts() if c["centre"] != 3070663 for r in study(c)]
