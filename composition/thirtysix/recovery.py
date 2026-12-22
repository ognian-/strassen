"""Public sender after an initial omission. After a later flag complement the answer."""

from ..thirtythree.recovery import earlier, r
from .common import past, get
from itertools import product
from functools import cache


def run(times, inputs):
    panel = earlier("recovery")
    out = []

    @cache
    def bill(m, d):
        return r.bill(m, d)[0][0]

    for (z, b, plans), (_, _, base) in zip(
        past(34, "recovery"), get("recovery"), strict=True
    ):
        targets = [v["cases"][z - 1]["target"] for v in panel["panels"]]
        for sep in (0, 1):
            for d, plan in enumerate(plans[2 * sep : 2 * sep + 2]):
                if plan is None:
                    continue
                work, a, P = plan
                assert base[sep][1][0] <= work + 1
                for flag in [0, 1, 2]:
                    remote = {}
                    home = {}
                    histories = 0
                    for t in range(6):
                        if not z >> t & 1:
                            continue
                        for dx, dy in product([0, 1], repeat=2):
                            if dx + dy > 1:
                                continue
                            x = (a >> t & 1) ^ dx
                            batch, asks, returning = P[x]
                            assert len(batch) + 3 == work
                            for lost in range(-1, len(batch)):
                                if not sep and dx + dy + int(lost >= 0) > 1:
                                    continue
                                w = sum(
                                    ((u >> t & 1) ^ (lost == i)) << i
                                    for i, u in enumerate(batch)
                                )
                                sym = dict(returning)[w]
                                # If the last outward bit was omitted, send the
                                # complement. A physical flip commutes with relabelling.
                                y = (asks[sym] >> t & 1) ^ dy ^ (flag == 2)
                                home[x, sym, y] = home.get((x, sym, y), 0) | 1 << t
                                remote[x, w, y] = remote.get((x, w, y), 0) | 1 << t
                                histories += 1
                    for site, masks in [(d, home), (1 - d, remote)]:
                        assert all(
                            bill(m, site) <= targets[site] for m in masks.values()
                        )
                    # On the first omission either public sender can
                    # initiate the branch, independent of the replacement.
                    starts = [0, 1] if flag == 1 else [d]
                    out.append(
                        [
                            z,
                            sep,
                            starts,
                            d,
                            flag,
                            work + int(bool(flag)),
                            histories,
                            len(home),
                            len(remote),
                        ]
                    )
    return out
