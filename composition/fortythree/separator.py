"""Round the first counterexamples and reprice the entire shortlist."""

from .fox import reader, F
from .common import get


def run(times, inputs):
    pool, (a, b), sweep = reader()
    insurance = get("insurance", inputs)
    out = []
    for _, _, _, (u, r), _ in insurance:
        a, b, c = u
        rounded = tuple(F(round(10**7 * F(t, a)), 10**7) for t in (b, c))
        if rounded in out:
            continue
        out.append(rounded)
    top = F(get("fox", inputs)["price"])
    ties = [tuple(t) for t in get("fox", inputs)["best"]]
    result = []
    for x, y in out:
        rows, n = sweep(x, y, ties)
        result.append(
            [
                str(x),
                str(y),
                n,
                sum(F(r[0]) < top for r in rows),
                max(rows, key=lambda t: F(t[0])),
            ]
        )
        if result[-1][3] == len(ties):
            break
    assert result[-1][3] == len(ties)
    costs = []
    for u, v in [(0, 0), (a, b), (x, y)]:
        rows, n = sweep(F(u), F(v), pool)
        costs.append([F(t[0]) for t in rows])
    value = list(map(min, zip(*costs)))
    return dict(
        points=result,
        new=str(max(value)),
        ties=[s for s, v in zip(pool, value) if v == max(value)],
    )
