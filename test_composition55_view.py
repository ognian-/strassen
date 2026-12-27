"""Independent checks for the offline viewer, including its inline JS when Node is available."""

import json
import re
import shutil
import subprocess
import unittest
from itertools import combinations
from pathlib import Path

from sympy import Matrix, isprime

ROOT = Path(__file__).resolve().parent
HTML = (ROOT / "composition/campaign55_motion.html").read_text(encoding="utf-8")
ARCHIVE = ROOT / "artifacts/campaign55"


def script(name):
    match = re.search(
        r'<script\b[^>]*id="' + name + r'">(.*?)</script>', HTML, re.DOTALL
    )
    return match.group(1)


DATA = json.loads(script("observations"))
JOINT_DATA = json.loads((ARCHIVE / "oddmotion.json").read_text(encoding="utf-8"))
JOINT = next(x["joint"] for x in JOINT_DATA["radii"] if x["pairs"] == 5)
ODD = json.loads((ARCHIVE / "ulamodd.json").read_text(encoding="utf-8"))["5"]
RING = range(10)
POOLS = [
    [
        {(int(s) + k) % 10 for s in pattern}
        for _, _, pattern in DATA["seeds"][i : i + 3]
        for k in RING
    ]
    for i in (0, 3)
]


def offsets():
    """Run the actual shortcut on each representative, independent of the UI formula."""
    values = {}
    for z in range(1, 1025):
        a = z
        marks = []
        for j in RING:
            if a % 2:
                marks.append(j)
                a = 3 * a + 1
            a //= 2
        values[tuple(marks)] = (a << 10) - z * 3 ** len(marks)
    return values


class Source(unittest.TestCase):
    def test_six_prime_records_and_rotations(self):
        for r, j, s in DATA["seeds"]:
            self.assertEqual(
                "".join(
                    str(i)
                    for i in RING
                    if isprime((2 * r - 1) ** 2 + j + 4 * r * i // 5)
                ),
                s,
            )
        self.assertEqual(len({tuple(sorted(x)) for pool in POOLS for x in pool}), 60)
        for t in combinations(RING, 4):
            a, b = [sum(set(t) <= record for record in pool) for pool in POOLS]
            self.assertEqual(a, b)

    def test_matching_archive(self):
        self.assertEqual(
            ["".join(map(str, pair[0])) for pair in ODD["odd_pairs"]], DATA["positive"]
        )
        self.assertEqual(ODD["odd_kernel"], DATA["columns"])
        self.assertEqual(DATA["paths"], [JOINT_DATA["prime"][-1], JOINT["gates"]])
        self.assertNotRegex(HTML, r"<(?:script|link|img)\b[^>]*(?:src|href)=")


def orders(prefix=(), distance=0):
    """Insert each new maximum with at most four inversions in the final order."""
    i = len(prefix)
    if i == 10:
        yield prefix, distance
    else:
        for cost in range(min(i, 4 - distance) + 1):
            pos = i - cost
            yield from orders(prefix[:pos] + (i,) + prefix[pos:], distance + cost)


def chart():
    """Use both signs of each stored pair, independent of the viewer's reflection map."""
    return {
        frozenset((i + k) % 10 for i in labels): tuple(
            sign * col[j] for col in ODD["odd_kernel"]
        )
        for j, pair in enumerate(ODD["odd_pairs"])
        for labels, sign in zip(pair, (1, -1), strict=True)
        for k in RING
    }


@unittest.skipUnless(shutil.which("node"), "Node runs the offline JavaScript model")
class Interactive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        payload = (
            script("model")
            + "\nconst data="
            + json.dumps(DATA)
            + r""";
        const M=experiment(data);
        const paths=data.paths.concat([[8,8,2,1,6,2,3,7,5]]);
        const routes=paths.map(path=>Array.from({length:path.length+1},(_,i)=>{
          const {p,kept}=M.trail(path.slice(0,i));
          return {p,kept,all:M.labels.map(c=>M.reading(p,c))};
        }));
        console.log(JSON.stringify({routes,proof:M.census(),tested:M.controls.length}));
        """
        )
        cls.results = json.loads(
            subprocess.check_output(
                [shutil.which("node")], input=payload, text=True, timeout=45
            )
        )

    def test_readings_and_rank(self):
        table = offsets()
        vectors = chart()
        self.assertEqual(len(table), 1024)
        for gates, states in zip(
            [*DATA["paths"], [8, 8, 2, 1, 6, 2, 3, 7, 5]],
            self.results["routes"],
            strict=True,
        ):
            p = list(RING)
            rows = set()
            for step, state in enumerate(states):
                if step:
                    t = gates[step - 1]
                    p[t], p[t + 1] = p[t + 1], p[t]
                self.assertEqual(p, state["p"])
                for c, d in enumerate(state["all"]):
                    order = p[c:] + p[:c]
                    totals = [
                        sum(
                            table[tuple(i for i, v in enumerate(order) if v in m)]
                            for m in pool
                        )
                        for pool in POOLS
                    ]
                    matches = [pool.count(set(order[5:])) for pool in POOLS]
                    self.assertEqual(totals, d["totals"])
                    self.assertEqual(matches, d["matches"])
                    self.assertEqual(totals[0] - totals[1], d["gap"])
                    self.assertEqual(d["gap"], 256 * d["r"][0])
                    self.assertEqual(
                        tuple(d["r"]), vectors.get(frozenset(order[5:]), (0,) * 4)
                    )
                    rows.add(tuple(d["r"]))
                self.assertEqual(len(state["kept"]), Matrix(list(rows)).rank())
                for k in state["kept"]:
                    self.assertEqual(k["row"], states[k["step"]]["all"][k["cut"]]["r"])

    def test_budget_census(self):
        vectors = chart()
        support = {frozenset(x) for pool in POOLS for x in pool}
        counts = [[i, 0, 0] for i in range(5)]
        rows = [set() for _ in counts]
        for p, d in orders():
            halves = {frozenset((p + p)[i : i + 5]) for i in RING}
            counts[d][1] += 1
            counts[d][2] += bool(halves & support)
            rows[d].update(vectors.get(s, (0,) * 4) for s in halves)
        basis = set()
        for count, more in zip(counts, rows, strict=True):
            basis.update(more)
            count.append(Matrix(list(basis)).rank())
        self.assertEqual(counts, self.results["proof"]["counts"])
        self.assertEqual([x[2] for x in counts], [0, 0, 0, 0, 6])

    def test_proof_and_witness(self):
        self.assertEqual(self.results["tested"], 210)
        proof = self.results["proof"]
        self.assertEqual(
            proof["prefixes"], [count for _, count in JOINT["prefixes"]] + [0]
        )
        near, joint, _ = self.results["routes"]
        for states, cut in [(near, 6), (joint, 3)]:
            last = states[-1]["all"]
            self.assertEqual(last[cut]["totals"], [46669, 46925])
            self.assertEqual(last[(cut + 5) % 10]["gap"], 256)
        self.assertEqual([len(s["kept"]) for s in near], [0, 1, 1, 1, 2])
        kept = joint[-1]["kept"]
        self.assertEqual(
            [k["step"] for k in kept],
            [i + 1 for i, take in enumerate(JOINT["take"]) if take],
        )
        self.assertEqual(abs(Matrix([k["row"] for k in kept]).det()), 1)
