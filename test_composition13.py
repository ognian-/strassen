"""Campaign XIII. Check exact witnesses without rerunning the large searches."""

import json
from collections import Counter
from math import comb
from random import Random
from unittest import TestCase
from composition.campaign13 import ARCHIVE
from composition.campaign12 import ARCHIVE as XII
from composition.thirteen import (
    compiler,
    digits,
    execution,
    fox,
    labels,
    matrix,
    rdic,
    transport,
    walsh,
    wires,
)
from composition.twelve import reuse
from composition.geometry import indices, basis
from composition.shared import Circuit
from composition.cancellation import trace
from test_composition10 import cpp


def read(name, archive=ARCHIVE):
    return json.loads((archive / (name + ".json")).read_text())


def hosts():
    root = compiler.restore(read("compiler", XII)["winners"][1]["host"])
    return list(dict.fromkeys(h for p, h in compiler.a.walks(root)))


class Programs(TestCase):
    def test_walks(self):
        c = read("compiler")
        hs = hosts()
        self.assertEqual(len(hs), 149)
        self.assertEqual(c["walks"], [[list(p), hs.index(h)] for p, h in compiler.a.walks(hs[0])])
        for r, h in zip(c["results"], hs, strict=True):
            group = [c["stages"][j]["program"] for j in r["stages"]]
            self.assertEqual(compiler.a.x.f.verify(group), r["price"])
            for s, rows in zip(group, zip(*h)):
                f = Circuit(0, s["gates"], s["outputs"])
                trace(f, rows)
                trace(f.transpose(9), tuple(zip(*rows)))
        self.assertEqual(sum(r["price"] == 66 for r in c["results"]), 11)
        f = read("follow")
        w = f["winner"]
        h = hs[w["seed"]]
        for j in w["path"]:
            h = list(compiler.a.x.flips(h))[j][1]
        self.assertEqual(h, compiler.restore(w["host"]))
        self.assertEqual(compiler.a.x.f.verify([s["program"] for s in w["programs"]]), w["price"])
        self.assertLessEqual(w["price"], min(f["prices"]))

    def test_partial(self):
        p = read("partial")
        c = read("compiler")
        hs = hosts()
        used = set()
        for tag, records in p["work"].items():
            h = hs[int(tag)]
            cones = reuse.matrix(c, c["results"][int(tag)])
            self.assertEqual(len(records), 511)
            for m, row in enumerate(records, 1):
                active, jobs = compiler.sliced(h, m)
                self.assertEqual(jobs[-1][0], tuple(indices(m)))
                self.assertEqual(row[3], len(active))
                self.assertEqual(row[4], reuse.direct(cones, m))
                self.assertEqual(
                    row[5], len(active) + sum(len(p["stages"][i]["gates"]) for i in row[:3])
                )
                for k, (_, rows) in enumerate(jobs):
                    stage = p["stages"][row[k]]
                    used.add(row[k])
                    trace(
                        Circuit(0, stage["gates"], stage["outputs"]),
                        tuple(zip(*rows)) if k == 2 else rows,
                    )
        self.assertEqual(used, set(range(6212)))
        win = [r[5] for r in p["work"]["111"]]
        self.assertEqual(win, [min(r[5] for r in rows) for rows in zip(*p["work"].values())])
        self.assertEqual(sum(a < b for a, b in zip(win, p["library"])), 421)

    def test_runtime(self):
        mm = compiler.selected(ARCHIVE)
        rng = Random(1391)
        units = [tuple(int(i == j) for i in range(9)) for j in range(9)]
        for m in range(1, 512):
            left, r = ([rng.randrange(-5, 6) for i in range(9)] for j in range(2))
            expected = tuple(
                sum(left[3 * (i // 3) + j] * r[3 * j + i % 3] for j in range(3)) for i in indices(m)
            )
            self.assertEqual(mm(left, r, m), expected)
            for i, x in enumerate(units):
                for j, y in enumerate(units):
                    expected = tuple(
                        int(i % 3 == j // 3 and k == 3 * (i // 3) + j % 3) for k in indices(m)
                    )
                    self.assertEqual(mm(x, y, m), expected)
        with self.assertRaises(ValueError):
            mm(left, r, 0)

    def test_labels(self):
        d = read("labels")
        c = read("compiler")
        lib = [reuse.matrix(c, c["results"][j]) for j in d["ids"]]
        z = d["fresh"]
        self.assertEqual(d["ids"][z["reference"]], 105)
        self.assertEqual((z["table"]["triples"]["first"], z["table"]["triples"]["any"]), (3, 2))
        for tag, r in z["dispatch"].items():
            codes = {}
            for m, i in enumerate(r["chosen"], 1):
                prices = [reuse.direct(w, m) for w in lib]
                self.assertEqual(prices[i], min(prices))
                if tag == "first":
                    self.assertEqual(i, prices.index(min(prices)))
                k = labels.key(lib[z["reference"]], m, r["weights"], r["modulus"])
                self.assertEqual(codes.setdefault(k, i), i)
            self.assertEqual(len(codes), r["entries"])
        self.assertEqual(labels.run({}, ARCHIVE), d)

    def test_walsh(self):
        panel = read("walsh")
        self.assertEqual(panel["counts"]["boundaries"], 350457)
        self.assertEqual(panel["best"]["circuit"]["price"], 56)
        for tag in ("best", "useful"):
            r = panel[tag]["circuit"]
            p = walsh.x.Program(16)
            p.ops = list(map(tuple, r["ops"]))
            p.outputs = r["outputs"]
            p.check()
            self.assertEqual(len(p.ops), r["price"] + 16)


class Geometry(TestCase):
    def test_cycles(self):
        panel = read("transport")
        old = read("transport", XII)
        source = read("transport", transport.TEN)
        count = closed = 0
        for k, cycles in panel["cycles"].items():
            _, spaces, h = transport.data(source[k])
            for c in cycles:
                count += 1
                ids = c["vertices"]
                w = [spaces[i] for i in ids]
                opts = [old[k]["options"][i] for i in ids]

                def overlaps(mask):
                    return {
                        (i, j): h[ids[i], ids[j]]
                        for bit, (i, j) in enumerate(c["edges"])
                        if mask >> bit & 1
                    }

                for rec in c["certificates"]:
                    self.assertTrue(all(x in group for x, group in zip(rec["section"], opts)))
                    transport.verify(
                        w,
                        overlaps(rec["mask"]),
                        source[k]["reading"],
                        rec["section"],
                        rec["frames"],
                    )
                for m, n, unknown in c["collapsed"]:
                    edges = overlaps(m)
                    trials = list(transport.sections(opts, edges))
                    self.assertEqual((len(trials), unknown), (n, 0))
                    self.assertTrue(
                        all(
                            transport.glue(w, edges, source[k]["reading"], v, 1) is False
                            for v in trials
                        )
                    )
                    closed += 1
        self.assertEqual((count, closed), (12, 46))
        self.assertEqual(transport.triangle(), panel["triangle"])

    def test_digits(self):
        x = read("digits")[0]
        prev = read("digits", XII)[str(x["centre"])]
        counts = Counter()
        for g in x["groups"]:
            loops = digits.x.rebase(x["centre"], prev["components"], g["deleted"])
            self.assertEqual(json.loads(json.dumps(digits.localize(loops))), g["local"])
            for v in g["paths"]:
                for j, w, r, t in v["trials"]:
                    counts[tuple(t)] += 1
            for m in g["marks"]:
                self.assertEqual(len(m["control"]), 14)
                self.assertGreater(m["killed_rank"], 0)
        self.assertEqual(counts, {(8,): 512, (4,): 80, (2,): 48, (): 32})

    def test_rdic(self):
        tested = hits = actual = 0
        charts = {c["centre"]: c for c in rdic.u.charts()}
        for r in read("rdic"):
            loops = charts[r["centre"]]["loops"]
            for cert in r["library"]:
                rows = [rdic.u.observe(loops, b)[i] for b, i in cert["rows"]]
                vec = [sum(a * v for a, v in zip(cert["dual"], col)) for col in zip(*rows)]
                d = 1 << (cert["arrival"] - 1)
                self.assertTrue(all(x % d == 0 for x in vec))
                self.assertEqual(rdic.u.parity([x // d for x in vec]), cert["functional"])
            for _, _, _, gap, pred in r["cases"]:
                tested += 1
                hits += pred
                actual += bool(gap)
                self.assertTrue(not pred or gap)
        self.assertEqual((tested, hits, actual), (14704, 2540, 3078))

    def test_diagonal(self):
        z = read("union")
        self.assertEqual(sum(r["cost"] for r in z["rows"]), 7440)
        d = z["diagonal"]
        self.assertFalse(d["certificate"]["factors"])
        self.assertEqual(d["certificate"]["residual"], {"5": 1, "14": 1})
        for k, v in rdic.naive(d["maps"], 4).items():
            self.assertEqual(d["counts"][k], v)
        self.assertEqual(d["counts"]["union"][-1], 13)


class Windows(TestCase):
    def test_positive_controls(self):
        driver = r"""
#define XIII_SWEEP_LIBRARY
#include "../thirteen/sweep.cpp"
#define XIII_MATRIX_LIBRARY
#include "../thirteen/matrix.cpp"
int main(){
 int n;
 while(std::cin>>n){
   Fast s;
   for(int i=0;i<n;++i)for(int j=0;j<3;j++)std::cin>>s.a[i][j];
   for(int k=0;k<3;k++){
     Cut &c=s.c[k];
     c.cache.resize(1<<n);
     for(int j=0;j<n;j++){
       c.companion[j]=outer(s.a[j][(k+1)%3],s.a[j][(k+2)%3]);
       for(int l=0;l<9;l++)c.slot[l]|=((s.a[j][k]>>l)&1)<<j;
     }
   }
   int result=s.process9((1<<n)-1);
   if(result==1||result==2)return 1;
   for(int k=0;k<3;k++)if(s.ranks[k]==9){
      Probe q(s.c[k],s.b[k]);
      if(!spans(q,false,s.ranks[(k+1)%3])||!spans(q,true,s.ranks[(k+2)%3]))return 2;
   }
   std::cout<<result<<"\n";
 }
}
"""
        rng = Random(1393)
        data = []
        for i in range(60):
            seq = [(1 << j,) * 3 for j in range(9)]
            seq.extend(tuple(rng.randrange(1, 512) for j in range(3)) for k in range(4))

            # Require all three companion lists to be independent.
            def outer(a, b):
                return sum(b << (9 * j) for j in indices(a))

            if all(len(basis(outer(v[k - 1], v[k - 2]) for v in seq)) == 13 for k in range(3)):
                data.append([13, *sum(seq, ())])
        rows = list(map(int, cpp(driver, data)))
        self.assertIn(0, rows)
        self.assertIn(3, rows)

    def test_cache(self):
        p = read("planes")
        old = read("sample", XII)
        for k, rows in p.items():
            ref = {v[0]: v for v in old[k]["8"] if v[1] == 0}
            for r in rows:
                a = ref[r[0]]
                self.assertEqual(r[1:6], [a[2], *a[4:8]])
                self.assertEqual(r[7] + r[9], r[10])
        self.assertEqual(sum(map(len, p.values())), 456)

    def test_coverage(self):
        p = read("sweep")
        q = read("matrix")
        old = read("matrix", XII)
        prior = read("sample", XII)
        combined = 0
        for k, v in p.items():
            self.assertEqual(v["cheap"], old[k]["bins"]["9"]["-1"][0])
            self.assertEqual(len(v["no_inside"]), old[k]["bins"]["9"]["0"][0])
            total = v["cheap"] + v["forced"] + v["rank8"]
            for tag in ("no_inside", "with_inside"):
                a = set(v[tag])
                self.assertEqual(len(a), len(v[tag]))
                self.assertTrue(all(m.bit_count() == 14 and m < 1 << 23 for m in a))
                r = q[k][tag]
                survivors = set(r["open"])
                self.assertTrue(survivors <= a)
                self.assertEqual(len(survivors) + sum(r["excluded"]), len(a))
                total += len(a)
                combined += len(survivors - {r[0] for r in prior[k]["9"] if r[2]})
            self.assertEqual(total, comb(23, 14))
            self.assertFalse(set(v["no_inside"]) & set(v["with_inside"]))
        self.assertEqual(combined, read("coverage")["totals"]["open9"])
        self.assertEqual(read("coverage"), matrix.coverage({}, ARCHIVE))

    def test_sieve_replay(self):
        p, q = read("sweep"), read("matrix")
        jobs = []
        for k, r in p.items():
            jobs.extend((k, r[tag][:8]) for tag in ("no_inside", "with_inside"))
        replay = matrix.survey("matrix", jobs, {}, 3)
        for k, lines in replay.items():
            for tag in ("no_inside", "with_inside"):
                j = next(i for i, row in enumerate(lines) if row.startswith("stats"))
                survivors = set(q[k][tag]["open"])
                self.assertEqual(
                    list(map(int, lines[:j])), [v for v in p[k][tag][:8] if v in survivors]
                )
                lines = lines[j + 1 :]
            self.assertFalse(lines)


class Arithmetic(TestCase):
    def test_wire_obstruction(self):
        d = read("wires")
        strips = d["partitions"]["strips"]
        self.assertEqual(strips["fused"], [18, 1, 1])
        self.assertEqual(strips["separate"], [18, 2, 1])
        for name in ("strips", "pairs"):
            for b in d["partitions"][name]["blocks"]:
                self.assertEqual(wires.relation(tuple(map(tuple, b["keys"]))), b["relation"])
                self.assertEqual(b["separately_saturated"][2], int(name == "strips"))
        self.assertEqual(d["unmarked_square"]["fused"], [1296, 9, 2, 2, 1])
        for r in d["copies"]:
            self.assertEqual((r["fused"][r["n"]], r["exact"][str(r["n"])]), (1, 2))

    def test_half_and_clock(self):
        d = read("fox")
        z = d["collision"]
        self.assertEqual(fox.determinant(z["matrix"]), 0)
        self.assertEqual(z["minor"], -32)
        r = read("fox", XII)["partial"]["rows"]
        p, q = z["unrestricted"]
        self.assertEqual(fox.x.evaluate(p, r[:12]), fox.x.evaluate(q, r[:12]))
        self.assertNotEqual(fox.x.evaluate(p, r[:18]), fox.x.evaluate(q, r[:18]))
        for c1, c2 in zip(*(v["subsets"] for v in d["clocks"])):
            if len(c1["primes"]) == 1:
                self.assertEqual(c1, c2)
            if c1["primes"] == [2, 11]:
                self.assertEqual((c1["mixed"], c2["mixed"]), (0, 1))
        self.assertEqual([z["work"] for z in d["jets"]["plans"].values()], [5663, 3927, 3927, 3927])

    def test_probes(self):
        rows = read("execution")
        for r in rows:
            frozen = 0
            once = rolling = r["training"]
            for i, (a, b, c, d, ok) in enumerate(r["batches"]):
                self.assertEqual(ok, execution.accept(a, b))
                if i == 0:
                    once += a + b
                    first = ok
                once += d if first else c
                rolling += a + b + (d if ok else c)
                frozen += c
            self.assertEqual([frozen, once, rolling], r["nodes"])
        for v in read("primes"):
            self.assertIn(v["start"], (528, 560))
            old = next(
                r for r in read("primes", XII) if r["start"] == 496 and v["degree"] == r["degree"]
            )
            self.assertEqual(
                v["selected"]["frozen"]["constants"], old["selected"]["union"]["constants"]
            )
