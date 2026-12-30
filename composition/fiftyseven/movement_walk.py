"""Directed physical cost on the only raw leaf at the high tariff."""

from pathlib import Path
from random import Random
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from .movement import read


def runner(menu, start, ids):
    import numpy as np

    # Retain exactly the walk up to the repair decision. The prefix of
    # stopwalk.cpp enforces all physical checks on the complete path.
    folder = Path(__file__).parents[1] / "fiftysix"
    code = (folder / "stopwalk.cpp").read_text().split("      auto [it, add]")[0]
    code += """
      array<int32_t, 4> r{id,v.work,v.charge[1],v.charge[2]};
      cout.write(reinterpret_cast<char *>(r.data()), sizeof(r));
    }
  }
}
"""
    stream = (
        start
        + str(len(menu))
        + "\n"
        + "".join(" ".join(map(str, row)) + "\n" for row in menu)
    )
    with TemporaryDirectory() as d:
        path = Path(d) / "raw"
        h = path.with_suffix(".cpp")
        h.write_text(code)
        check_call(["g++", "-std=c++20", "-O2", "-I", folder, h, "-o", path])
        raw = check_output(
            [path], input=(stream + "".join(f"{i}\n" for i in ids)).encode()
        )
        m = np.frombuffer(raw, dtype="=i4").reshape(len(ids), len(menu), 4)
        assert np.all(m[:, :, 0] == ids[:, None])
        return m[:, :, 1:]


def run(times, inputs):
    import numpy as np

    from ..fiftyfive._paidnames import MOVABLE, full
    from ..fiftyfour.namepolicies import axes, subsets, unrank
    from ..fiftyfour.smoothcuts import keys
    from ..fiftythree.walks import source

    old = read("stopwork")
    A, B = old["prices"][1][2][-2:]
    assert A[0] - B[0] == 306 and A[2:5] == B[2:5] == [41, 16, 34]
    assert A[5][1:] == B[5][1:] and A[6] == B[6] and not A[6][0][1]
    requirements = []
    for j in (41, 16):
        t, S = old["readings"][j]
        requirements.append(
            (t, {k for k, u in enumerate(axes()[t]) if tuple(S) in subsets(u)})
        )

    def select(i):
        angles = unrank(int(i))
        return all(angles[t] in G for t, G in requirements)

    ids = np.asarray([i for i in keys() if select(i)])
    assert len(ids) == 3807
    menu = [old["names"][c[5][0]] for c in (A, B)]
    for seed in range(56188, 56192):
        v = MOVABLE.copy()
        Random(seed).shuffle(v)
        z = full(v)
        assert z not in old["names"]
        menu.append(z)
    m = runner(menu, source(), ids)
    total = m.sum(0)
    assert (total[0] - total[1]).tolist() == [306, 0, 0]
    assert int(np.min(m[:, :, 0])) >= 394
    bills = [int(i + 1000 * (j + k)) for i, j, k in total]
    proxy = m[::2].sum(0)
    # First by service then directed work on the even-index nominations.
    chosen = min(
        range(2, len(menu)), key=lambda i: (int(sum(proxy[i, 1:])), int(proxy[i, 0]), i)
    )
    test = m[1::2].sum(0)
    return {
        "control": A[:2] + B[:2],
        "attempts": len(ids),
        "names": menu,
        "total": total.tolist(),
        "charged": bills,
        "prices": [int(B[0] + c - bills[1]) for c in bills],
        "train": proxy.tolist(),
        "held": test.tolist(),
        "varying": int((np.ptp(m[:, :, 0], axis=1) > 0).sum()),
        "winner": chosen,
        "lower": 394 * 116820,
    }
