"""Named replacement witnesses and private prefix tariffs on the actual clauses."""

import json
import unittest
from functools import reduce
from itertools import combinations, product
from operator import or_

from composition.campaign55 import ARCHIVE
from composition.fiftyfour._prioritysets import project
from composition.fiftyfour.common import past
from composition.fiftyfour.priorityclauses import expand


def unions(seq, absent=()):
    return reduce(or_, [e for i, e in enumerate(seq) if i not in absent], 0)


def active(seq, t):
    count = 0
    for d in range(1, t + 1):
        for rem in combinations(range(len(seq)), d):
            v = unions(seq, rem)
            for i in rem:
                if seq[i] & ~v:
                    count |= 1 << i
    return count.bit_count()


class Prefix(unittest.TestCase):
    def test_real(self):
        d = past(54, "priorityclauses")
        marks = d["marks"]
        d["masks"] = [expand(r, len(marks)) for r in d.pop("parts")]
        S = json.loads((ARCHIVE / "namepaths.json").read_text())
        for mode, record in S["families"].items():
            _, _, alphabet, E, ids = project(d, mode)
            symbols = {
                (v // len(marks), tuple(marks[v % len(marks)])): E[i]
                for v, i in zip(alphabet, ids)
            }
            for q in record["named"]:
                seq = []
                cost = 0
                t = q["withdrawals"]
                for i, (k, step) in enumerate(zip(q["assignment"], q["path"])):
                    _, o, m, _, _, moves, cumulative = step
                    e = symbols[o, tuple(m)]
                    seq.append(e)
                    self.assertEqual(
                        [j for j, x in enumerate(q["tests"]) if (e >> x) & 1],
                        [] if k < 0 else [k],
                    )
                    cost += len(moves)
                    self.assertEqual(cost, cumulative)
                    self.assertEqual(len(moves), q["costs"][i][k + 1])
                self.assertEqual(active(seq, t), q["active"])
            f = past(54, "essentialslots")["modes"][mode]["example"][0]
            fam = [symbols[o, tuple(m)] for o, m in f]
            trial = fam + fam
            self.assertEqual(active(trial, 2), 2 * len(fam))
            # Remaining budget one. A new copy can be as useful as the old survivor.
            v = unions(fam)
            cases = []
            for j, h in enumerate(fam):
                private = h & ~unions(fam, [j])
                x = max(E, key=lambda x: int(bool(private & ~x)) + int(bool(x & ~v)))
                cases.append(active(trial[:j] + [x] + trial[j + 1 :], 1))
            self.assertEqual(max(cases), 2)
            if "priced" in record:
                if mode == "first":
                    seq = [symbols[z[1], tuple(z[2])] for z in record["five"]]
                    self.assertEqual(active(seq, 1), 5)
                    self.assertEqual(record["five"][-1][-1], 8)
                groups = {}
                for (_, mark), e in symbols.items():
                    m = next(x for x in mark if x not in (1, 9))
                    self.assertEqual(groups.setdefault(e, m), m)
                for q in record["priced"]:
                    if "path" in q:
                        seq = [symbols[z[1], tuple(z[2])] for z in q["path"]]
                        self.assertEqual(active(seq, 1), 6)
                        self.assertEqual(
                            max(
                                z[-1] - r
                                for z, r in zip(
                                    q["path"], record["priced"][0]["minima"]
                                )
                            ),
                            q["regret"],
                        )

    def test_immediate(self):
        # Exhaust a four-test toy alphabet with a mixture of available and frozen names.
        letters = (3, 5, 9, 10, 12)
        for enabled in ([0, 1], [0, 2], [0, 1, 2]):
            table = {}
            for seq in product(letters, repeat=3):
                profile = []
                result = []
                for k in range(3):
                    for rem in combinations(enabled, k):
                        v = unions(seq, rem)
                        profile.append(v)
                        result.extend(
                            v | unions(add) for add in product(letters, repeat=k)
                        )
                self.assertEqual(table.setdefault(tuple(result), profile), profile)
