"""Verify the recovery law without the realization of the target planes."""

import json
import unittest
from itertools import combinations
from pathlib import Path
from shutil import which
from subprocess import check_output

from composition.fiftyseven import flatmenus as f
from composition.fortyseven.common import past


class TestFlats(unittest.TestCase):
    def test_inverse(self):
        for name, count in (("Pappus", 18), ("parabola", 36)):
            levels = past(57, "flatmenus")[name]
            self.assertEqual(list(map(len, levels)), [1, 9, count, 1])
            # Starting only with the list of flats, build the sales table
            # and reconstruct the original observations from single losses.
            rank = {
                sum(1 << (ord(c) - 97) for c in x): j
                for j, strings in enumerate(levels)
                for x in strings
            }
            savings = {s: max(j for t, j in rank.items() if not t & ~s) for s in f.SETS}
            self.assertEqual(set(f.recover(savings)), set(rank))

    def test_moment_curve(self):
        for size, pool in zip(
            (12, 15), past(57, "flatmenus")["sixth_reserves"], strict=True
        ):
            self.assertEqual(len(pool), size)
            for x, y in combinations("abcdefghi", 2):
                count = sum(x in t and y in t for t in pool)
                self.assertGreaterEqual(count, 1)
                if size == 12:
                    self.assertEqual(count, 1)

    @unittest.skipUnless(which("node"), "optional JavaScript replay")
    def test_disclosure(self):
        page = (
            Path(f.__file__).parents[1] / "context/driver/disclosure.html"
        ).read_text()
        source = page.split("<script>")[1].split("</script>")[0]
        dom = """
const nodes={};
const mock=()=>({children:[],append(x){this.children.push(x)},setAttribute(){}});
const document={createElement:mock,getElementById(i){return nodes[i]??=mock()}};
"""
        checks = """
el("trap").onclick(); const a=inspect(s,p,"rotation");
el("advice").onclick(); const b=inspect(s,p,"rotation");
el("order").onclick(); const c=inspect(s,p,"rotation");
el("swap").onclick(); const d=inspect(s,p,"rotation");
let totals=[];
for(let mode of ["rotation","curve"]){
 let flats=0,fails=0,thresholdFails=0;
 for(let x=0;x<=all;x++){
  const t=inspect(x,compare(x),mode);
  flats+=Number(t.flat);fails+=Number(t.n!==t.m);
  s=x;el("threshold").onclick();
  thresholdFails+=Number(inspect(x,p,mode).m!==t.n);
 }
 totals.push([flats,fails,thresholdFails]);
}
console.log(JSON.stringify([[a.m,b.m,c.m,d.m],totals]));
"""
        examples, totals = json.loads(
            check_output(["node", "-e", dom + source + checks])
        )
        self.assertEqual(examples, [8, 7, 7, 8])
        self.assertEqual([x[0] for x in totals], [29, 47])
        self.assertEqual(totals[0][1], 0)
        self.assertGreater(totals[1][1], 0)
        self.assertEqual(totals[0][2], 0)
        self.assertGreater(totals[1][2], 0)


if __name__ == "__main__":
    unittest.main()
