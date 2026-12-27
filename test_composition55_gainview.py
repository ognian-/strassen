"""Replay the viewer's arithmetic against the unrounded rotated steps."""

import json
import shutil
import subprocess
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAGE = ROOT / "composition/campaign55_gain.html"


class PageScripts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_math = False
        self.arithmetic = ""
        self.links = []
        self.ids = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "id" in values:
            self.ids.append(values["id"])
        self.in_math = tag == "script" and values.get("id") == "arithmetic"
        self.links += [v for k, v in attrs if k in {"href", "src"}]

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_math = False

    def handle_data(self, data):
        if self.in_math:
            self.arithmetic += data


def direct(k):
    # Re + i sqrt(15) Im. Use the common scale 4^k for powers of (1+i sqrt(15))/4.
    scale = 4**k
    phases = [(scale, 0)]
    for _ in range(k):
        x, y = phases[-1]
        phases.append(((x - 15 * y) // 4, (x + y) // 4))

    def resolve(word):
        path = [(0, 0)]
        a = b = 0
        for j in range(k):
            peak = (word >> j) & 1
            for dx, dy, r in (
                (1, 0, 0),
                (2 * peak, 2, j),
                (2 - 2 * peak, -2, j + 1),
                (1, 0, 0),
            ):
                p, q = path[-1]
                path.append((p + dx, q + dy))
                c, s = phases[r]
                a += dx * c
                b -= dy * s
        assert path[-1] == (4 * k, 0)
        return a - 4 * k * scale, b

    ref, vertical = resolve(0)
    for word in range(2**k):
        x, y = resolve(word)
        assert y == vertical and (x - ref) % (2**k) == 0
        yield (x - ref) // (2**k)


class Viewer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = PageScripts()
        cls.page.feed(PAGE.read_text())

    def test_self_contained(self):
        self.assertEqual(self.page.links, [])
        self.assertEqual(len(set(self.page.ids)), len(self.page.ids))
        self.assertIn("function grid(", self.page.arithmetic)

    @unittest.skipUnless(shutil.which("node"), "JavaScript replay uses Node")
    def test_switches_and_inverse(self):
        runner = """
        for (let k=1; k<=12; k++) {
          const g=grid(k), byWord=[], bySlot=[];
          for (let i=0; i<g.n; i++) {
            const x=g.rows.map(t=>(i>>t.j)&1);
            const y=g.encode(x);
            const raw=g.rows.reduce((s,t)=>s+x[t.j]*t.delta*(g.n/t.size),0);
            byWord.push([y,raw]);
            const z=g.decode(i);
            bySlot.push(z.bits.reduce((a,b,j)=>a+(b<<j),0));
            let q=i;
            for (const t of z.steps) {
              if (t.q!==q || t.bit!==q%2 || t.sub!==t.bit*t.odd ||
                  !Number.isInteger(t.next) || t.next<0 || 2*t.next>=t.size ||
                  (t.sub+2*t.next)%t.size!==q) throw Error("invalid trace");
              q=t.next;
            }
            if (q!==0) throw Error("nonzero tail");
          }
          console.log(JSON.stringify([byWord, bySlot, g.jumps]));
        }
        """
        raw = subprocess.check_output(
            ["node", "-"], input=self.page.arithmetic + runner, text=True
        )
        panel = json.loads(
            (ROOT / "artifacts/campaign55/returndigits.json").read_text()
        )
        runs = list(map(json.loads, raw.splitlines()))
        self.assertEqual(len(runs), 12)
        for ref, (enc, dec, jumps) in zip(panel["closed"], runs, strict=True):
            k = ref["k"]
            n = 2**k
            self.assertEqual([enc[1 << i][0] for i in range(k)], ref["coefficients"])
            self.assertEqual([b for a, b in enc], list(direct(k)))
            for word, (slot, unwrapped) in enumerate(enc):
                self.assertEqual(slot, unwrapped % n)
                self.assertEqual(dec[slot], word)
            moved = [(v ^ dec[(y + 1) % n]).bit_count() for y, v in enumerate(dec)]
            self.assertEqual(
                sorted(Counter(moved).items()),
                [tuple(x) for x in ref["adjacent_changes"]],
            )
            self.assertEqual([i for i, t in enumerate(moved) if t == k], jumps)
