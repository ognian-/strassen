"""A 34-step adaptive policy, including all 33 possible losses on its normal run."""

from tempfile import TemporaryDirectory

from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form

from ..fiftysix._signed import setup
from ..fiftysix.highroute import trail
from ..fortyseven.common import get
from ._queries import batch
from .warning import certify

REQUIRES = ("warning",)
# Found by the reverse test in _adapt.cpp, matching the winning early history.
TAIL = (14, 13, 5, 4, 5, 6, 5, 4, 12, 5)


def third(word, rows):
    # Recover a ternary obstruction directly on the original integer rows.
    H = trail(word, rows, 13)[0]
    active = H[:26] + H[27:]
    B = hermite_normal_form(Matrix(active).T).T
    assert B.rows == 30
    index = abs(int(B.det(method="domain-ge")))
    assert index % 3 == 0
    for v in (index * B.inv()).T.tolist():
        w = [int(x) % 3 for x in v]
        if any(w):
            assert all(x % 3 == 0 for x in Matrix(active) * Matrix(w))
            return [word, index, w]
    raise ValueError("no ternary certificate")


def run(times, inputs):
    results = get("warning", inputs)
    advance = results["notification"][0]
    rows = setup(8)[3]
    stem = tuple(advance["prefix"][:23])
    normal = stem + TAIL
    base = certify(rows, [normal])
    assert base and len(normal) == 33 and results["delay_binary"] == 32
    jobs = [(k, 34, 1, 13, 20_000, 8) for k in range(24, 34)]
    forks, stats = advance["lost"][:23], []
    with TemporaryDirectory() as folder:
        for report, options in batch(folder, [(normal, 1 << 15)], jobs):
            k = report[0]
            stats.append(report)
            certificate = certify(rows, [r for _, r in options], k - 1)
            assert certificate
            forks.append(certificate)
        other = results["binary"]["notification"][0]["prefix"]
        [(test, paths)] = batch(folder, [(other, 32768)], [(27, 33, 1, 13, 20000, 100)])
        assert test[-1] == "complete" and len(paths) == 2
        missed = [third(w, rows) for _, w in paths]
    lengths = []
    for i, (w, pivots) in enumerate(forks):
        assert tuple(w[: i + 1]) == normal[: i + 1] and i not in pivots
        lengths.append(len(w))
    assert len(lengths) == 33 and max(lengths) == 34
    return {
        "no_loss": base,
        "forks": forks,
        "jobs": stats,
        "prices": lengths,
        "lost27": [test, missed],
    }
