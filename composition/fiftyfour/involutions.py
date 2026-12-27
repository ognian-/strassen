"""Independent projective constructions, four-point tests and total counts."""

from collections import Counter
from math import comb

from ..fortyseven.common import get
from ._fourpoints import counts, generate
from .framepairs import conjugacy


def total(q):
    """Prime power q. Keep the two invertible labels normalized as in framepairs."""
    e = 1 if q % 4 == 1 else (-1 if q % 2 else 0)
    d = q * (q - 1) ** 2 * (q + 1)
    n = comb(q + 1, 3)
    split = q * (q * q - 1) * n * n + n * (n - 1) * (comb(q + 1, 2) - 1)
    types = {
        "axis2": d * (q - 2) * (2 * q - 5),
        "axis1": d * (q - 4) * (q - 3) * (q - 2) // 2,
        "mixed2": d * ((q - 4) * (q - 3) ** 2 - (1 + e) // 2) // 4,
        "mixed1": d * (q - 5) * (q - 3) * (q * q - 8 * q + 13) // 24,
    }
    coupled = d * (q**4 + 2 * q**3 - 28 * q * q + 70 * q - 72 - 3 * e) // 24
    if q % 2 == 0:
        e = 0  # quadratic character is used only in odd characteristic
        types["mixed2"] = d * (q - 4) ** 2 * (q - 2) // 4
        types["mixed1"] = d * (q - 6) * (q - 4) ** 2 * (q - 2) // 24
        coupled = d * (q - 2) * (q**3 + 4 * q * q - 20 * q + 24) // 24
    assert sum(types.values()) == coupled
    return {
        "field": q,
        "minus_one": e,
        "split": split,
        "coupled": coupled,
        "types": types,
    }


def check(q, census):
    out = []
    totals = Counter()
    for R, k in conjugacy(q):
        stat = counts(q, R)
        if census is not None:
            c = next(r for r in census["classes"] if r["relative"] == list(R))
            assert c["histogram"] == stat and c["conjugates"] == k
        for key, v in stat.items():
            totals[key] += v * k
        data = {"relative": R, "conjugates": k, "histogram": stat}
        if R != (1, 0, 0, 1):
            pairs, w = generate(q, R)
            if census is not None:
                saved = {
                    tuple(tuple(map(int, part)) for part in t.split())
                    for t in c["coupled"]
                }
                assert set(pairs) == saved
                data["symmetric_difference"] = 0
            data["normalized"] = len(pairs)
            if w:
                data["four_points"] = w
        out.append(data)
    aggregate = total(q)
    assert totals.pop("coordinate") + totals.pop("basis", 0) == aggregate["split"]
    assert totals == Counter(aggregate["types"])
    return {**aggregate, "by_class": out}


def run(times, inputs):
    census = {r["field"]: r for r in get("framepairs", inputs)}
    return [check(q, census.get(q)) for q in (3, 5, 7, 11, 13, 17, 19)]
