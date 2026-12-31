"""When does the three-terminal clade argument explain the lost fourth label?"""

from collections import Counter
from unittest.mock import patch

from ..fiftysix.angleseries import cohort, lv
from .choicesbase import emit


def run():
    t = Counter()
    bad = []
    with patch.object(lv._angles, "choices", return_value=cohort()):
        for j in (*range(242, 306), *range(354, 418)):
            for i, (z, items) in enumerate(lv.sectors.read(j)):
                for h in [2, 32]:
                    a, b, c = z[h : h + 3]
                    assert (
                        not a & b
                        and a.bit_count() == b.bit_count()
                        and c.bit_count() == 1
                    )
                    m = any(v & q not in (0, q) for v in z[:2] for q in (a, b))
                    t[a.bit_count(), m] += 1
                    if j in (276, 277):
                        assert m
                    if not m:
                        extra = [
                            q[0][3][-1]
                            for q in items
                            if any(
                                v & q[0][3][-1] not in (0, q[0][3][-1]) for v in z[:2]
                            )
                        ]
                        bad.append([j, i, h, *z[:2], a, b, c, extra])
    return {"mixed": sorted(t.items()), "exceptions": bad}


if __name__ == "__main__":
    emit(run)
