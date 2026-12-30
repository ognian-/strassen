from unittest import TestCase

from composition.lvii_pilot.gln.client import joint as j
from composition.lvii_pilot.gln.client.graft import spine


class JointUse(TestCase):
    def proof(self, target):
        terms = []

        def emit(d):
            terms.append(dict(ie=len(terms), **d))
            return len(terms) - 1

        ns = {
            s: (i, "thm")
            for i, s in enumerate(["SolubleTowers.tPc", j.ORIGINAL, target], 1)
        }

        def const(s):
            return emit({"const": {"name": ns[s][0], "us": []}})

        def apply(c, args):
            for a in args:
                c = emit({"app": {"fn": c, "arg": a}})
            return c

        changed, n, drop = j.RULES[target]
        args = [emit({"bvar": i}) for i in range(n)]
        args[drop] = const(j.ORIGINAL)
        node = apply(const(target), args)
        if target == j.STEP:
            node = apply(const("SolubleTowers.tPc"), [1, 2, node, 4, 0, 1, 2, 0])
        last = emit(
            {"lam": {"name": 0, "type": 3, "body": node, "binderInfo": "implicit"}}
        )
        return terms, last, emit, ns, {changed: 101}, args, drop

    def test_substitute_and_corrupt(self):
        for theorem, target in j.CALLS.items():
            terms, last, emit, ns, names, args, drop = self.proof(target)
            read = terms.__getitem__
            new = j.alter(theorem, last, read, ns, names, emit)
            self.assertEqual(terms[new]["lam"]["type"], 3)
            self.assertEqual(terms[new]["lam"]["binderInfo"], "implicit")
            branch = terms[new]["lam"]["body"]
            if target == j.STEP:
                h, q = spine(read, branch)
                self.assertEqual(read(h)["const"]["name"], 1)
                self.assertEqual(q[:2] + q[3:], [1, 2, 4, 0, 1, 2, 0])
                branch = q[2]
            h, q = spine(read, branch)
            self.assertEqual(read(h)["const"]["name"], 101)
            self.assertEqual(q, args[:drop] + args[drop + 1 :])
            read(args[drop])["const"]["name"] = 212
            with self.assertRaises(AssertionError):
                j.alter(theorem, last, read, ns, names, emit)

    def test_downstream(self):
        edges = [f"{k}\tthm\t{t}\t\t\n" for k, t in enumerate(j.CALLS, 1)]
        edges += [
            "6\tthm\tfirst\t3\t\n",
            "7\tthm\tlater\t\t6,4\n",
            "8\tthm\tunused\t\t\n",
        ]
        ans = j.affected(edges)
        self.assertEqual(list(ans), list(range(1, 8)))
        with self.assertRaises(AssertionError):
            j.affected([*edges, "9\tdef\tincomplete\t7\t\n"])

    def test_reorder(self):
        s = b'{"header":0}\n{"thm":{"all":[1],"name":1}}\n{"thm":{"all":[3],"name":3}}\n'
        kept = j.removed(s, {3: "last"})
        self.assertEqual(len(kept), 1)
        n, start, stop, val = kept[0]
        self.assertEqual(
            (n, start, stop, val["name"]), ("last", s.rindex(b'{"thm"'), len(s), 3)
        )
        with self.assertRaises(AssertionError):
            j.removed(s, {4: "absent"})
