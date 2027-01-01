"""Small unmarked phase rectangles on the 81-point projective group."""

import json
from collections import Counter
from itertools import combinations, product
from pathlib import Path

from ..lxii_hodge.verify import chi, parts
from ._write import emit

ROOT = Path(__file__).parents[2]


def dot(x, y):
    return sum(i * j for i, j in zip(x, y, strict=True)) % 3


def rectangles(points):
    """Choose affine phases, including possible global scalar normalizations."""
    lines = []
    for u in product(range(3), repeat=4):
        for r in range(3):
            values = tuple((dot(x, u) - r) % 3 for x in points)
            if set(values) == {0, 1, 2}:
                lines.append((u, r, values))
    cap = min(
        (sum(bool(a and b) for a, b in zip(s, t, strict=True)), p, q)
        for p, q in combinations(lines, 2)
        for s, t in [(p[2], q[2])]
        if len(set(zip(s, t, strict=True))) > 3
    )
    return cap


def run():
    data = json.loads((ROOT / "artifacts/campaign62/product.json").read_text())
    groups = Counter()
    q = sorted(chi(u)[:4] for u in parts(2))
    example = {}
    for case in data["charts"]:
        if case["dimension"] != 3 or not case["possible"]:
            continue
        v, r = case["m"], case["r"]
        qs = [x for x in q if dot(v, x) == 2 * r % 3]
        normal = (*v, 0, -sum(v) % 3)
        labels = sorted(Counter(normal).values())
        if len(labels) == 3:
            assert labels == [2, 2, 2] and len(qs) == 7
        else:
            assert labels == [3, 3] and len(qs) == 9
        groups[len(qs)] += 1
        if str(len(qs)) not in example:
            minimum, h, k = rectangles(qs)
            example[str(len(qs))] = {
                "normal": normal,
                "offset": r,
                "chars": qs,
                "h": h,
                "k": k,
                "mixed": minimum,
            }
    assert groups == {7: 45, 9: 5}
    assert example["7"]["mixed"] == 0 and example["9"]["mixed"] > 0
    return {"charts": sorted(groups.items()), "examples": example}


if __name__ == "__main__":
    emit(run)
