"""When moving one owner later forces two further releases and a detour."""

from collections import defaultdict

from ..fiftyfour._borrow import Routes
from ..fiftythree.owners import sources
from ..fortyseven.common import past
from ._carried import replay


def bits(*names):
    return sum(1 << x for x in names)


def names(mask):
    return [x for x in range(mask.bit_length()) if mask >> x & 1]


def verify(B, g):
    # Every mask usable at the lower price. Preserve physical names for
    # witnesses and prove all forced incidence claims over the whole family.
    positions = defaultdict(list)
    for h, v in enumerate(B.P):
        positions[B.H[v]].append(h)
    allowed = {m for m in set(B.H.values()) if not m & ~B.initial}
    O = bits(149, 164) | (1 << 73 if not g else 0)
    assert B.H[B.P[12]] == O
    assert {m for m in allowed if m & bits(149, 164)} == {
        O,
        bits(149),
        bits(164),
        bits(0, 164),
    }
    assert positions[O] == [12] and O not in B.unused
    assert sorted({h for m, H in positions.items() for h in H if m & 1}) == [31, 32]
    assert len(B.unused[bits(149)]) == 13
    # At the critical cut 0 occurs only at or after date 65.
    # This leaves these three owners needing three separate changed dates.
    critical = bits(89, 157, 184)
    assert {h for m, H in positions.items() for h in H if m & critical} == {31, 32}
    assert all((m & critical).bit_count() <= 1 for m in allowed if not m & 1)
    assert not any(m & critical and m & bits(149, 164) for m in allowed)
    seen = 0
    for v in B.P[:65]:
        seen |= B.H[v]
    early = []
    for h in range(31):
        if h == 12:
            continue
        mandatory = B.own[h]
        assert mandatory and not mandatory & bits(0, 149, 164)
        choices = [v for v in allowed if not mandatory & ~v]
        # All choices lose novelty at 65 with the earlier dates unchanged.
        assert choices and not any(v & ~seen for v in choices)
        early.append([h, names(mandatory), len(choices)])

    def item(h, *content):
        return [h, B.unused[bits(*content)][0]]

    def restore(h):
        return [h, B.P[h]]

    dest = [65, B.P[12]]
    leave = item(12, 149)
    short = [item(65, 164), leave, dest]
    long = [
        item(65, 0, 211),
        item(60, 32, 157, 170),
        item(31, 89),
        item(32, 184),
        item(65, 0, 164),
        leave,
        restore(31),
        restore(32),
        dest,
        restore(60),
    ]
    ordinary = [
        item(60, 62, 114, 208),
        item(19, 0, 164),
        leave,
        dest,
        restore(19),
        restore(60),
    ]
    paths = [short, long] if g else [short, long, ordinary]
    traces = []
    for k, path in enumerate(paths):
        Q = B.P[:]
        for h, v in path:
            Q[h] = v
        assert Q[12] == leave[1] and Q[65] == dest[1]
        Q[12], Q[65] = B.P[12], B.P[65]
        assert Q == B.P
        price, trace = replay(B, path, k != 2)
        assert price == (96 if not k else 95)
        assert [i for i, row in enumerate(trace) if row[3]] == ([3] if k == 2 else [])
        traces.append(trace)
    if not g:
        assert traces[1][7][2:] == traces[2][2][2:] == [95, False, 71]
        assert traces[1][8][:3] == traces[2][3][:3]
        assert traces[1][8][3:] != traces[2][3][3:]
    # Relabel the retained name through the whole physical target class.
    for u in B.unused[bits(149)]:
        for i, path in enumerate(paths):
            price, _ = replay(B, [[h, u if h == 12 else v] for h, v in path], i != 2)
            assert price == (96 if not i else 95)
    return {
        "early": early,
        "slots": len(allowed),
        "opening": names(O),
        "traces": traces,
    }


def controls(B, old):
    head, x, y = old["first"]
    assert head[:2] == [7, 60]
    for v, path in [x, y]:
        q, t = replay(B, [p[:2] for p in path], True)
        assert t == path and q == v
    pair = [19, 65]
    x, y = [B.P[t] for t in pair]
    # The repeated request uses the old 65 only after freeing it.
    price, trace = replay(
        B, [[65, 18141941858304], [19, 40140766445568], [65, x], [19, y]], True
    )
    assert price == 95
    return [head, [x, y], trace]


def run(times, inputs):
    P, L = sources()
    result = []
    for g, F in enumerate(L):
        B = Routes(P, F)
        result.append(
            {"old": controls(B, past(55, "peakdates")[g]), "gate": verify(B, g)}
        )
    return result
