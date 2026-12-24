"""Two cohorts after A27. Keep XLVII's thresholds and address order."""

from hashlib import sha256

from ..fortyseven.founders import R, bound, replay
from ..thirtytwo.larch import read
from .common import past


def score(rows, thresholds):
    result = []
    for reward, h, k, *_ in thresholds:
        records = []
        for name, *_, data in rows:
            x = data[0]
            assert max(x[-1]) <= x[3]
            second = int(x[-1][k] <= h)
            keep = int(max(x[-1]) <= h)
            plain = reward * x[1] - x[3] - x[5]
            a = second * plain - 1
            b = keep * plain - 1 - second
            records.append(
                [name, plain, second, keep, a, b, max(0, plain) - a, max(0, plain) - b]
            )
        result.append(
            [reward, h, k, [sum(t) for t in zip(*(r[1:] for r in records))], records]
        )
    return result


def run(times, inputs):
    z = past(47, "founders")
    threshold = z["prices"]
    assert [r[:3] for r in threshold] == [[6, 11, 1], [10, 17, 1], [12, 96, 1]]
    cohort = R / "larch3-A28-B28.6yV6R34x/temporal"
    repeat = R / "larch3-A29-B29.mhdFDpuN/temporal"
    pins = {}

    def rows(root):
        out = []
        for path in sorted(root.glob("prefix-*/native.tsv")):
            pins[str(path.relative_to(R))] = sha256(path.read_bytes()).hexdigest()
            out.extend(read(path))
        assert out
        return out

    old = rows(R / "larch3-A27-B27.vrbzyRru/temporal")
    new = rows(cohort)
    keys = {r["key"] for r in old}
    starts = [r for r in new if int(r["step"]) == 0]
    assert len({r["key"] for r in starts}) == len(starts) and not any(
        r["key"] in keys for r in starts
    )
    assert not {r["seed"] for r in new} & {r["seed"] for r in old}
    data = replay(times, inputs, cohort, bound)
    for key in ("a15_founder", "t18_founder_addresses", "t18_founder_predict"):
        assert data["pins"][key] == z["pins"][key]
    fresh = data["result"]["history"]["rows"]
    assert len(fresh) == len(starts)
    held = rows(repeat)
    earlier = old + new
    assert len({r["key"] for r in earlier + held}) == len(earlier + held)
    assert not {r["seed"] for r in held} & {r["seed"] for r in earlier}
    more = replay(times, inputs, repeat, bound)
    for key in ("a15_founder", "t18_founder_addresses", "t18_founder_predict"):
        assert more["pins"][key] == z["pins"][key]
    later = more["result"]["history"]["rows"]
    assert len(later) == sum(int(r["step"]) == 0 for r in held) == 40
    return {
        "pins": pins | data["pins"] | more["pins"],
        "starts": len(starts),
        "shared_later": sum(r["key"] in keys for r in new),
        "control": score(z["rows"], threshold),
        "fresh": score(fresh, threshold),
        "rows": fresh,
        "repeat": score(later, threshold),
        "repeat_rows": later,
        "keys_per_cohort": [len(old), len(new), len(held)],
    }
