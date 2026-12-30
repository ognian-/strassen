"""Independent checks for restored searches and both-end constraints."""

import unittest
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from sympy import Matrix

from composition.fiftyseven import bothends, closing, earlycaps, shallow
from composition.fortyseven.common import past
from test_composition57_closing import manual


class TestRecovered(unittest.TestCase):
    def test_tour(self):
        data = past(57, "earlycaps")
        self.assertEqual(
            [x["status"] for x in data["runs"]], ["attained", "excluded", "excluded"]
        )
        self.assertEqual(
            [x["nodes"] for x in data["runs"]], [752996417, 610925166, 646774829]
        )
        a = data["runs"][0]["witness"]
        peak, h = manual(8, a["word"])
        self.assertEqual(peak, 12)
        self.assertEqual(
            abs(Matrix([h[i] for i in a["dates"]]).det(method="domain-ge")), 1
        )
        self.assertEqual(closing.witness(8, a["word"], 12), a)
        self.assertEqual(
            [x["mode"] for x in data["runs"]], [x[1] for x in earlycaps.CASES]
        )

    def test_native(self):
        # At much shorter lengths neither symmetry nor simultaneous
        # transport can turn an exclusion into a valid completion.
        with TemporaryDirectory() as d:
            f = closing.compile_solver(d)
            rows = list(
                closing.decode(
                    8, f, [(12, i, 30, 20000) for i in (0, 1, 32, 33, 64, 65)]
                )
            )
        self.assertEqual([x["status"] for x in rows], ["excluded"] * 6)

    def test_frontiers(self):
        a = past(57, "shallow")
        self.assertEqual(a["completed"], shallow.records())
        self.assertEqual(a["integral_lower"], [36, 36])
        for r, v in a["open_upper"].items():
            self.assertEqual(closing.witness(8, v["word"], int(r), closed=False), v)
        w = a["insured_after_five"]
        self.assertEqual([len(w[k]) for k in ("Q", "Z", "robust")], [32, 34, 36])
        self.assertEqual(w["Q"][:5], w["robust"][:5])

    def test_debts(self):
        a = past(57, "bothends")
        self.assertEqual(a["completed_log"], bothends.record()[0])
        self.assertEqual(a["depth_six"][2][:7], a["completed_log"][3][:7])
        self.assertEqual(a["controls"], [70, 60])
        self.assertEqual(a["completed_log"][3][-2:], [1, 0])
        d, s = a["palette"]
        self.assertEqual(
            [j for j, t in enumerate(d, 1) if t == 1], [7, 10, 11, 12, 13, 14]
        )
        self.assertEqual(s, list(range(34, 56)))

    def test_opposites(self):
        # Same labels in the graph, no way to reach their opposite on
        # the same walk. Conversely, pairwise co-use need not balance.
        with TemporaryDirectory() as d:
            path = Path(d) / "pairs"
            check_output(
                [
                    "g++",
                    "-std=c++17",
                    "-O1",
                    "-I",
                    str(bothends.HERE),
                    "-x",
                    "c++",
                    "-",
                    "-o",
                    path,
                ],
                text=True,
                input="""
#include "_opposite.hpp"
using namespace ledger;
int main(){
  unit=1;
  Tape g{};
  g.n=4;g.start=0;g.finish=3;
  g.E={{0,1,1},{1,3,1},{0,2,-1},{2,3,-1}};
  g.build();
  assert(g.cut(2,4,true));
  assert(!remove_unpaired(g,2));
  g.n=5;g.start=0;g.finish=4;
  g.E={{0,1,1},{1,2,1},{2,3,1},{3,4,-1}};
  g.build();
  assert(g.cut(4,5,true)&&remove_unpaired(g,4));
  g.E[1].t=-1;
  assert(g.cut(4,5,true)&&remove_unpaired(g,4));
}
""",
            )
            self.assertIn("mates 4 0", check_output([path], text=True))


if __name__ == "__main__":
    unittest.main()
