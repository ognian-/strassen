"""A maturity counts paid validations, including failures and quiet resumes."""

from collections import Counter

from ..fiftyeight._rightsets_service import latch
from ..fiftyseven.rightsets import read
from ..fiftysix.swapsafe import BLOCKS, buy, rates, serve
from .rightsets_common import emit


def checks(data, tape, changing):
    # Balance excluding any still-unrepaid advance. Buy the next physical certificate.
    net = 5
    seq = []
    pair = None
    for k, i in enumerate(tape):
        w, V = data[i]
        p, q = rates(k, changing)
        if pair and not seq:
            assert k == 1 and w and net == 4
            net -= 1
        saved, scan = serve(V, pair if w < 2 else None)
        assert scan == BLOCKS or saved
        option = buy(V, scan, "ack")
        if pair:
            assert bool(saved) == (w < 2)
            price = q + 2 * min(w, 2)
            seq.append((k, w, saved, q, net, net + saved - price, p if option else 0))
            net += saved - price
        pair = option
        if pair:
            net -= p
    return seq


def lock(net, p, face):
    return p + 4 if p and net + face >= p + 4 else 0


def flexible(T, quote):
    """Choose the first locally safe release at or after the third validation."""
    events = []
    gross = set()
    for tape in T:
        need = 0
        L = []
        for d, (_, _, _, q, b, e, p) in enumerate(tape, 1):
            need = max(need, 4 + (quote or q) - b)
            if d >= 3:
                gross.add(need)
                L.append((need, e, p))
        events.append(L)
    frontier = []
    for x in sorted(gross):
        grants = [
            [max(0, lock(e, p, x) - e) for n, e, p in L if n <= x] for L in events
        ]
        if not all(grants):
            continue
        g = max(map(min, grants))
        assert g <= x
        if not frontier or frontier[-1][1] > g:
            dates = [next(i for i, v in enumerate(R, 3) if v <= g) for R in grants]
            frontier.append([x, g, dates])
    return frontier


def price(rows, quote):
    face = 0
    table = []
    for d, T in enumerate(zip(*rows), 1):
        need = [4 + (quote or q) - b for _, _, _, q, b, _, _ in T]
        face = max(face, max(need))
        early = [e for *_, e, p in T]
        late = [e - lock(e, p, face) for *_, e, p in T]
        # Both worst-case minima and an actual worst case.
        g = max(0, -min(early))
        f = max(0, -min(late))
        assert g <= f <= face
        j = late.index(min(late))
        table.append([d, face, g, f, j, T[j], sum(not s for _, _, s, *_ in T)])
    return table


def play(data, tape, T, d, x, g, after, changing, quote):
    balance = 5
    pair = None
    paid = success = fail = due = 0
    low = balance
    for k, i in enumerate(tape):
        p, q = rates(k, changing)
        w, V = data[i]
        if pair and not paid:
            balance += x - 1
            due = x - g
        asking = bool(pair) and balance >= 4 + q
        if paid < d and pair:
            assert asking and balance >= 4 + (quote or q)
            assert T[paid][:5] == (k, w, T[paid][2], q, balance - x)
        saved, scan = serve(V, pair if asking and w < 2 else None)
        if asking and paid < d:
            assert saved == T[paid][2]
        if asking:
            success += bool(saved)
            fail += not saved
            paid += 1
            balance += saved - q
        if pair:
            balance -= 2 * min(w, 2)
        if paid == d and not after:
            balance -= due
            due = 0
        pair = buy(V, scan, "ack") if balance >= p + 4 else None
        if pair:
            balance -= p
        if paid == d and after:
            balance -= due
            due = 0
        assert balance >= 4 * bool(pair)
        low = min(low, balance)
    assert paid >= d and not due
    return success, fail, low, 5 + g - balance


def schedule(name, entry, changing, control):
    _, _, raw, tapes, ids = entry
    data = [(len(w), bytes.fromhex(v)) for w, v in raw]
    T = [checks(data, v, changing) for v in tapes]
    groups = Counter(ids)
    assert sum(groups.values()) == 144
    records = []
    for j, quote in enumerate((4 if changing else 1, None)):
        P = price(T, quote)
        assert [P[1][1], P[1][2], P[1][3]] == [
            control[2 + j * 2],
            control[3 + j * 2][0][1],
            control[3 + j * 2][1][1],
        ]
        choices = {2, len(P)}
        first = next((d for d, x, g, f, *_ in P if d >= 3 and not f), None)
        if first:
            choices.add(first)
        examples = []
        for d in sorted(choices):
            _, x, g, f, *_ = P[d - 1]
            for a, b in enumerate((g, f)):
                scores = [
                    play(data, tape, T[i], d, x, b, a, changing, quote)
                    for i, tape in enumerate(tapes)
                ]
                total = [
                    sum(groups[i] * s[k] for i, s in enumerate(scores))
                    for k in (0, 1, 3)
                ]
                examples.append([d, a, b, *total, min(s[2] for s in scores)])
        online = []
        if name in ("burst", [[120, 1]]):
            online = flexible(T, quote)
            for x, g, dates in online:
                for i, d in enumerate(dates):
                    for a in (0, 1):
                        play(data, tapes[i], T[i], d, x, g, a, changing, quote)
        records.append(
            {
                "quote": quote,
                "first": first,
                "front": P,
                "plays": examples,
                "adapt": online,
            }
        )
    out = {
        "name": name,
        "changing": int(changing),
        "schedules": len(tapes),
        "attainable": list(map(len, T)),
        "prices": records,
    }
    if changing and name == "burst":
        out["tail"] = [
            [
                groups[i],
                seq[:4],
                max(e for *_, e, p in seq[3:]),
                max(e - lock(e, p, 8) for *_, e, p in seq[2:]),
            ]
            for i, seq in enumerate(T)
        ]
    return out


def run():
    z, o, t = latch()
    assert not set(o + z) & set(t)
    old = read("rightsets_service", 60)["steering"]
    assert old["latch"] == [[list(q) for q in row] for row in (z, o, t)]
    streams = read("swapstreams")
    return [
        schedule(v[0], v, b, old["accounts"][i + len(streams) * b])
        for b in (False, True)
        for i, v in enumerate(streams)
    ]


if __name__ == "__main__":
    emit(run)
