"""Exact addressed row certificates for deletion and restoration of observations."""

import json
from collections import Counter
from functools import cache
from itertools import combinations
from time import perf_counter

from ..campaign21 import ARCHIVE
from ..frontier_pilot import proof_states
from ..twentyone.rdic import indices, u

TARGET = 20
LITERAL = ((10, 3), (12, 3), (48, 1))


def dataset():
    loops = next(c["loops"] for c in u.charts() if c["centre"] == 3085553)
    return {(b, i): v for b in (*u.BASES, 48) for i, v in enumerate(u.observe(loops, b))}


def pack(row):
    return int.from_bytes(bytes(x & 7 for x in row), "little")


class Eliminate:
    """One byte per coordinate. Signed row subtraction takes place modulo eight."""

    def __init__(self, rows):
        self.rows = list(rows)
        self.width = len(self.rows[0])
        self.n = len(self.rows)
        self.step = self.width * 8
        self.one = pack([1] * self.width)
        self.mask = self.one * 7
        self.ext = pack([1] * (self.width + self.n))
        self.raw = [pack(v) for v in rows]
        self.data = [v | (1 << (self.step + 8 * i)) for i, v in enumerate(self.raw)]
        self.target = pack([(TARGET >> i) & 1 for i in range(self.width)])

    def triangular(self, m):
        rows = [self.data[i] for i in indices(m)]
        guard, low = self.ext * 64, self.ext * 7
        subtractions = 0
        pivots = []
        for g in (1, 2, 4):
            keep = []
            while rows:
                r = rows.pop()
                mark = r & (self.one * g)
                if not mark:
                    if r & self.mask:
                        keep.append(r)
                    continue
                j = ((mark & -mark).bit_length() - 1) // 8 * 8
                # Every odd integer is its own inverse modulo eight.
                r = (r * (((r >> j) & 7) // g)) & low
                pivots.append((j, g, r))
                for pool in (rows, keep):
                    for i, v in enumerate(pool):
                        a = (v >> j) & 7
                        if a:
                            pool[i] = (guard + v - (a // g) * r) & low
                            subtractions += 1
            rows = keep
        return pivots, subtractions

    def solve(self, m, pivots, d):
        """Return a row combination or a separating column, checked independently."""
        mod = 1 << d
        low = self.ext * (mod - 1)
        rhs = self.target * (mod // 2)
        b = rhs
        for k, (j, g, r) in enumerate(pivots):
            a = (b >> j) & 7
            if a % g:
                col, scale = j // 8, mod // min(g, mod)
                break
            if a:
                b = (self.ext * 64 + b - r * (a // g)) & low
        else:
            residue = b & self.mask
            if not residue:
                ws = (b >> self.step).to_bytes(self.n, "little")
                proof = [(i, (-x) % mod) for i, x in enumerate(ws) if x]
                check = 0
                for i, x in proof:
                    if not m >> i & 1:
                        raise ArithmeticError("absent proof row")
                    check = (check + x * self.raw[i]) & low
                if check != rhs:
                    raise ArithmeticError("bad proof")
                return True, proof
            col, scale = ((residue & -residue).bit_length() - 1) // 8, 1
            k = len(pivots)
        z = [(col, scale)]
        for j, g, r in reversed(pivots[:k]):
            value = sum(((r >> (8 * i)) & 7) * x for i, x in z)
            if value % g:
                raise ArithmeticError("nondivisible pivot")
            a = (-value // g) % mod
            if a:
                z.append((j // 8, a))
        if not sum(((TARGET >> i) & 1) * x for i, x in z) % 2 or any(
            sum(self.rows[t][i] * x for i, x in z) % mod for t in indices(m)
        ):
            raise ArithmeticError("failure separator")
        return False, z


def starts(keys, literal):
    for m in range(1, 64):
        active = [i for i, (b, _) in enumerate(keys) if b == 48 or m >> u.BASES.index(b) & 1]
        s = sum(1 << j for j in active)
        for i, j in combinations(active, 2):
            t = s ^ (1 << i) ^ (1 << j)
            if t & literal != literal:
                yield t


def run(times, inputs):
    begin = perf_counter()
    observations = dataset()
    keys = list(observations)
    engine = Eliminate(list(observations.values()))
    full = (1 << len(keys)) - 1

    def support(addresses):
        return sum(1 << keys.index(tuple(r)) for r in addresses)

    literal = support(LITERAL)
    if any(engine.rows.count(observations[item]) != 1 for item in LITERAL):
        raise ArithmeticError("literal rows are no longer unique")
    history = json.loads((ARCHIVE / "rdic.json").read_text())["records"]
    work = Counter()
    samples = {}

    @cache
    def arrival(m):
        piv, n = engine.triangular(m)
        work.update(solves=1, rows=m.bit_count(), pivots=len(piv), subtractions=n)
        # A certificate of failure at d=1 on the full panel rules it out everywhere.
        for d in (2, 3):
            ok, w = engine.solve(m, piv, d)
            work["proofs" if ok else "separators"] += 1
            samples.setdefault(str((d, ok)), [m, w])
            if ok:
                return d
        return 4

    ok, kernel = engine.solve(full, engine.triangular(full)[0], 1)
    if ok:
        raise ArithmeticError("unit target")
    universe = [(s, arrival(s)) for s in starts(keys, literal)]
    times["initial"] = perf_counter() - begin
    reports = []
    for d, record in enumerate(history, 2):
        begin = perf_counter()
        supports = [literal] + [support(p["rows"]) for p in record["proofs"]]
        proofs = []
        for s in supports:
            k = arrival(s)
            if k > d or any(arrival(s ^ (1 << i)) <= d for i in indices(s)):
                raise ArithmeticError("support")
            valid, witness = engine.solve(s, engine.triangular(s)[0], k)
            if not valid or {i for i, x in witness} != set(indices(s)):
                raise ArithmeticError("coefficient support")
            proofs.append([s, k, witness])
        relevant = sum(1 << i for i in range(len(keys)) if any(t >> i & 1 for t in supports))
        cases = [s for s, k in universe if k <= d]
        if len(cases) != record["cases"]:
            raise ArithmeticError("case count")
        deleted = Counter()
        restored = Counter()
        transitions = Counter()
        proof_cost = 0
        memo = {}

        def check(m, relevant=relevant, memo=memo, proofs=proofs, d=d):
            nonlocal proof_cost
            actual = arrival(m)
            live = m & relevant
            if live not in memo:
                possible = [(k, len(w), j) for j, (s, k, w) in enumerate(proofs) if live & s == s]
                memo[live] = min(possible, default=(4, 0, -1))
            k, n, _j = memo[live]
            if (actual <= d or k <= d) and actual != k:
                raise ArithmeticError("library/row mismatch")
            proof_cost += n
            return actual

        tries = 0
        first = {}
        for m in cases:
            for i in indices(m):
                s = m ^ (1 << i)
                before = check(s)
                tries += 1
                if before > d:
                    deleted[i] += 1
                for h in indices(full ^ s):
                    panel = s | (1 << h)
                    after = check(panel)
                    kind = "undo" if h == i else "other"
                    transitions[kind, before, after] += 1
                    if before > d and after <= d and i != h:
                        restored[h] += 1
                    first.setdefault((kind, before, after), [m, i, h])
        times[f"edits_{d}"] = perf_counter() - begin
        baseline = proof_states(record)
        if sum(deleted.values()) != baseline["losses"]:
            raise ArithmeticError("deletion census")
        reports.append(
            {
                "depth": d,
                "cases": len(cases),
                "attempts": tries,
                "losses": sum(deleted.values()),
                "deletion_states": baseline["states"],
                "addresses": list(indices(relevant)),
                "edit_states": 1 << relevant.bit_count(),
                "visited": len(memo),
                "costs": proof_cost,
                "proofs": proofs,
                "lost_by": sorted(deleted.items()),
                "regained_by": sorted(restored.items()),
                "transitions": [[*k, v, *first[k]] for k, v in sorted(transitions.items())],
            }
        )
    return {
        "centre": 3085553,
        "keys": keys,
        "functional": TARGET,
        "level_one_failure": kernel,
        "examples": samples,
        "work": work,
        "records": reports,
    }
