"""A literal two-cursor finite controller for multiplying return times.

Construct a table of states. Each row makes exactly one forward translation,
reads only its return flag and chooses its next state. No position is released
to the controller. State 0 rejects and state 1 accepts, both at home.
"""

from collections import Counter
from itertools import product

from ..lvii_pilot.calendar import Clock


class Program:
    def __init__(self):
        self.rows = [None, None]

    def empty(self):
        self.rows.append(None)
        return len(self.rows) - 1

    def step(self, i, t, no, yes, at=None):
        k = at if at is not None else self.empty()
        assert self.rows[k] is None
        self.rows[k] = (i, t, no, yes)
        return k

    def repeat(self, i, t, stop):
        k = self.empty()
        return self.step(i, t, k, stop, k)

    def negate(self, i, stop):
        # The other cursor is at home. Move both through result steps
        # until i returns. The new phase is the negative of the old one.
        k = self.empty()
        return self.step(
            i, 2, self.step(1 - i, 2, k, k), self.step(1 - i, 2, stop, stop), k
        )

    def march(self, i, m, stop):
        # Add m on result cursor i.
        k = self.empty()
        test = self.step(1 - i, m, k, stop)
        return self.step(i, 2, test, test, k)

    def compare(self, m, smaller, larger, k):
        # Cursor zero has phase -x. During a whole m-lap it returns
        # strictly before the end iff x < m. Undo the translation by
        # -(-(m-x)+m). Both branches retain -x.
        def undo(stop):
            return self.negate(0, self.march(1, m, self.negate(1, stop)))

        left = undo(smaller)
        right = undo(larger)
        ok = self.march(0, m, left)
        return self.step(0, 2, self.step(1, m, k, right), self.step(1, m, ok, right), k)

    def inspect(self, d, divisible, other, k):
        # Count only modulo d while transferring -x to +x, then
        # transfer back. The input is nonzero.
        stops = [self.negate(1, t) for t in (other, divisible)]
        keys = [k] + [self.empty() for _ in range(d - 1)]
        for j, q in enumerate(keys):
            a = keys[(j + 1) % d]
            b = stops[int(j == d - 1)]
            self.step(0, 2, self.step(1, 2, a, a), self.step(1, 2, b, b), q)
        return k

    def scale(self, a, d, overflow, smaller):
        # Consume d steps at a time. Take a on the spare result cursor.
        # End early on a wrap, finishing the live source lap first.
        k = self.empty()
        done = self.negate(1, smaller)
        rest = self.repeat(0, 2, overflow)
        k1 = k
        for _ in range(a):
            k1 = self.step(1, 2, k1, rest)
            done = self.step(1, 2, done, overflow)
        tail = self.step(0, 2, k1, done, at=k if d == 1 else None)
        for j in range(1, d):
            # Early return inside a group cannot occur on a divisible
            # input. Give it an exit for a total transition table.
            tail = self.step(0, 2, tail, 0, at=k if j + 1 == d else None)
        return k

    def race(self, m, n):
        # Four r laps against four m laps plus one idle tick, repeated.
        # A synthetic end is the idle tick after stage three.
        final = [self.empty() for _ in range(5)]
        for s, q in enumerate(final):
            if s == 4:
                self.step(0, n, self.repeat(0, n, 0), 1, q)
            else:
                self.step(
                    0,
                    n,
                    self.step(1, m, q, final[s + 1]),
                    self.step(1, m, self.repeat(1, m, 0), 0),
                    q,
                )
        nxt = final
        for lap in range(4):
            now = [self.empty() for _ in range(5)]
            for s, k in enumerate(now):
                if s == 4:
                    self.step(0, 2, now[0], nxt[0] if lap else 0, k)
                else:
                    self.step(
                        0,
                        2,
                        self.step(1, m, k, now[s + 1]),
                        self.step(1, m, nxt[s], nxt[s + 1]),
                        k,
                    )
            nxt = now
        return nxt[0]

    def ordered(self, m, n):
        race = self.race(m, n)
        low, even, three = [self.empty() for _ in range(3)]
        self.compare(m, self.scale(2, 1, race, low), even, low)
        self.inspect(2, self.scale(3, 2, race, even), three, even)
        self.inspect(3, self.scale(4, 3, race, three), self.repeat(0, 2, 0), three)
        # One step on cursor 1 then negate to cursor 0.
        init = self.step(1, 2, self.negate(1, low), 1)
        # Require m dividing r. Reject at the first return of r
        # if m has not returned there. Always finish at home.
        k = self.empty()
        return self.step(
            0, 2, self.step(1, m, k, k), self.step(1, m, self.repeat(1, m, 0), init), k
        )

    def both(self):
        a, b = self.ordered(0, 1), self.ordered(1, 0)
        k = self.empty()
        return self.step(
            0,
            0,
            self.step(1, 1, k, self.repeat(0, 0, a)),
            self.step(1, 1, self.repeat(1, 1, b), a),
            k,
        )

    def table(self):
        start = self.both()
        # Merge states with identical output and indistinguishable future
        # actions on arbitrary incoming flag words.
        old = [0, 1] + [2] * (len(self.rows) - 2)
        while True:
            d = {}
            new = [0, 1]
            for i, t, a, b in self.rows[2:]:
                sig = (i, t, old[a], old[b])
                new.append(d.setdefault(sig, len(d) + 2))
            if new == old:
                break
            old = new
        G = [None, None, *d.keys()]
        todo = [old[start]]
        numbers = {0: 0, 1: 1, old[start]: 2}
        L = [None, None]
        for z in todo:
            i, t, a, b = G[z]
            for q in (a, b):
                if q not in numbers:
                    numbers[q] = len(numbers)
                    todo.append(q)
            L.append([i, t, numbers[a], numbers[b]])
        return L


def play(table, home, translations, trace=None):
    points = [home, home]
    channels = [None, None]
    state = 2
    calls = Counter()
    while state >= 2:
        i, t, a, b = table[state]
        assert points[i] is home or channels[i] == t
        channels[i] = t
        points[i] = translations[t][points[i]]
        match = points[i] is home
        if trace is not None:
            trace.append([state, i, t, int(match)])
        calls[t] += 1
        state = b if match else a
    assert points[0] is home and points[1] is home
    return state, [calls[i] for i in range(3)]


def price(table, N, seed):
    clock = Clock(N, seed)
    # A reusable step, its reverse and a changed generator where available.
    layers = {d: clock.blocks[t] for d, t in clock.layer.items()}
    for d, points in layers.items():
        for i in points:
            x = clock.zero
            for j in range(d):
                x = clock.translations[i][x]
                assert (j == d - 1) == (x is clock.zero)
    curves = Counter()
    verdicts = Counter()
    rows = []
    for a, b, r in product(sorted(layers), repeat=3):
        triple = tuple(layers[q][0] for q in (a, b, r))
        flag, cost = play(table, clock.zero, [clock.translations[j] for j in triple])
        assert flag == (a * b == r)
        for other in (
            tuple((-j) % N for j in triple),
            tuple(layers[q][-1] for q in (a, b, r)),
        ):
            assert (flag, cost) == play(
                table, clock.zero, [clock.translations[j] for j in other]
            )
        wt = len(layers[a]) * len(layers[b]) * len(layers[r])
        verdicts[flag] += wt
        curves[flag, sum(cost)] += wt
        rows.append([sum(cost), a, b, r, cost, flag])
    assert sum(verdicts.values()) == N**3
    return {
        "clock": N,
        "layers": len(layers),
        "triples": len(rows),
        "totals": [verdicts[j] for j in (0, 1)],
        "maxima": [max(r for r in rows if r[-1] == q) for q in (0, 1)],
        "charges": [
            sum(k * n for (j, k), n in curves.items() if j == q) for q in (0, 1)
        ],
    }


def run(times, inputs):
    table = Program().table()
    return {
        "machine": table,
        "boards": [
            price(table, n, 57341 + 17 * j) for j, n in enumerate((36, 60, 70, 308))
        ],
    }
