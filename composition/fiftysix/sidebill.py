"""Reissue actual pointer allocations and attach side-verification fees."""

from ..fortyseven.common import get

REQUIRES = ("sidebanks", "tripleclock")


def charge(bank):
    discover, verify, d, scan, nav = bank["charges"]
    table = (bank["bits"] + 23) // 24
    return [d + scan + nav, table + verify, discover]


def run(times, inputs):
    z = get("sidebanks", inputs)
    graphs = get("tripleclock", inputs)
    result = []
    for lane, rev, need, k, addr, mismatch, fixed, signs, side, trials in z["orders"]:
        tariffs = []
        for cap in range(2):
            rows = []
            for (case, r, lanes), hit, s in zip(graphs, signs, side, strict=True):
                _n, _count, _use, low, high, tape = lanes[lane + 2 * int(rev)]
                assert s == case[0]
                allocation = (low, high)[cap]
                installed = sum(a[3] for a in tape[3 + cap])
                reused = sum(a[4] for a in tape[3 + cap])
                margin = reused - installed
                assert (margin > 0) == (margin > allocation) == bool(hit)
                rows.append([margin, margin - allocation])
            prices = []
            for bank in trials:
                online, setup, survey = charge(bank)
                pair = []
                for sample in zip(*rows, strict=True):
                    gain = sum(max(t, 0) for t in sample)
                    common = max(0, sum(sample))
                    advantage = gain - common - len(sample) * online
                    pair.append(
                        [
                            gain,
                            common,
                            advantage,
                            *[
                                cost // advantage + 1 if advantage > 0 else None
                                for cost in (setup, survey + setup)
                            ],
                        ]
                    )
                prices.append([[online, setup, survey], pair])
            tariffs.append([rows, prices])
        result.append([lane, rev, need, tariffs])
    return {"orders": result}
