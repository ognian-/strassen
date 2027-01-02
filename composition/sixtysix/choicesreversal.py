"""One inverted edge of the old retained schedule, including call contacts."""

from collections import Counter

from ..sixtyone.choicesrepair import inputs, s
from ..sixtytwo.choicesredate import AnyDate
from ._write import emit


def run():
    P, _, paid, _V, old, proof = inputs()
    _I, _, T = P
    records = []
    failed = Counter()
    for i in range(1, len(paid)):
        live = set(paid[i][2:])
        excluded = set()
        forced = []
        for j in range(i + 1, len(paid)):
            u = set(paid[j][2:])
            if not u & live:
                continue
            if len(set(paid[i][2:]) & u) == 1 and not u & excluded:
                fixed = forced
                early = [z for z in range(i + 1, j) if z not in fixed]
                order = [*range(i), *early, j, i, *fixed, *range(j + 1, len(paid))]
                assert sorted(order) == list(range(130))

                def seq(a, order=order):
                    return [k for k in order if a in paid[k][2:]]

                count = sum(
                    sum(x > y for q, y in enumerate(seq(t)) for x in seq(t)[:q])
                    for t in old
                )
                assert count == 1
                term = next(iter(set(paid[i][2:]) & u))
                calls = [k for k, m in enumerate(T) if term in m[1:]]
                ok = True
                try:
                    H = s.history(*P, [[AnyDate(), *paid[k][1:]] for k in order])
                except AssertionError:
                    ok = False
                if ok:
                    assert H["terminal"] == proof["terminal"]
                failed[bool(calls), ok] += 1
                records.append([i, j, calls, ok])
            excluded.update(u)
            forced.append(j)
            live.update(u)
    print(failed, flush=True)
    return {"records": records}


if __name__ == "__main__":
    emit(run)
