"""All minimal input circuits and a physical register audit on walk 19."""

from io import StringIO
from itertools import combinations, product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftythree.lift import src
from ._sixlabels import goal


def combos(forms, budget):
    # Close freely under demanded forms to classify the minimal value sets.
    # Only here can a form be evaluated early. Enumerate every gate choice
    # on these sets independently before deciding any lifetimes.
    unit = {1 << i for i in range(9)}
    seen = set()

    def rec(F, c):
        while True:
            add = {x for x in forms if x not in F and any(x ^ a in F for a in F)}
            if not add:
                break
            F.update(add)
        g = frozenset(F)
        if g in seen:
            return
        seen.add(g)
        if set(forms) <= F:
            assert c == 0
            yield g
            return
        if c == 0:
            return
        for x in {x ^ y for x, y in combinations(F, 2)} - F:
            if c == 1 and not any(x ^ s in F for s in forms if s not in F):
                continue
            yield from rec(F | {x}, c - 1)

    yield from rec(unit, budget)


def tables(s, budget):
    combos1 = list(combos(s, budget))
    for F in combos1:
        vals = sorted(x for x in F if x.bit_count() > 1)
        for q in product(
            *[[(x, y, x ^ y) for y in F if y < x ^ y and x ^ y in F] for x in vals]
        ):
            pending = list(q)
            solved = {1 << i for i in range(9)}
            order = []
            while pending:
                pos = next(
                    (
                        k
                        for k, (x, y, z) in enumerate(pending)
                        if y in solved and z in solved
                    ),
                    None,
                )
                if pos is None:
                    break
                x, y, z = pending.pop(pos)
                solved.add(x)
                order.append((x, y, z))
            else:
                yield order


def exclude(words, forms, prices):
    text = StringIO()
    options = {}
    for i, (scores, indices) in enumerate(prices):
        if len(words[i]) != 15 or scores[2] != 34:
            continue
        print("W", i, file=text)
        for a, b, _ in words[i]:
            print(a, b, file=text)
        for key in indices[:2]:
            if key not in options:
                s, _, program = forms[key]
                options[key] = list(tables(s, len(program) - len(s)))
            scripts = options[key]
            print(len(scripts), len(scripts[0]), file=text)
            for script in scripts:
                print(*(x for row in script for x in row), file=text)
    with TemporaryDirectory() as d:
        exe = Path(d) / "peak"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                str(Path(__file__).with_name("_twopeak.cpp")),
                "-o",
                str(exe),
            ]
        )
        lines = check_output([str(exe)], input=text.getvalue(), text=True)
    result = [list(map(int, l.split())) for l in lines.splitlines()]
    assert len(result) == 5 and all(a and b and not c for i, a, b, c in result)
    return result


def dag(word, inputs):
    nodes = {}

    def mk(x, d):
        nodes[x] = tuple(s for s in d if s is not None)
        return x

    def ix(k, x):
        return (k, x) if x.bit_count() > 1 else None

    for k, prog in enumerate(inputs[:2]):
        for x, a, b in prog:
            mk((k, x), [ix(k, a), ix(k, b)])
    m = {}
    for j, (x, y, z) in enumerate(word):
        m.setdefault(z, []).append(mk((2, j), [ix(0, x), ix(1, y)]))
    if len(inputs) == 3:
        for x, a, b in reversed(inputs[2]):
            u, *rest = m[x]
            for j, v in enumerate(rest):
                u = mk((3, x, j), [u, v])
            for c in [a, b]:
                m.setdefault(c, []).append(u)
    return nodes, m


def replay(words, plans):
    receipts = []
    for i, scripts, path in plans:
        word = words[i]
        for k, prog in enumerate(scripts):
            made = {1 << j for j in range(9)}
            for u, a, b in prog:
                assert a in made and b in made and u == a ^ b and u not in made
                made.add(u)
            assert {item[k] for item in word} <= made
        nodes, outputs = dag(word, scripts)
        order = list(nodes)
        assert sorted(path) == list(range(len(nodes)))
        children = {s: set() for s in nodes}
        for a, row in nodes.items():
            for b in row:
                children[b].add(a)
        stack = {}
        built = set()
        records = []
        for j in path:
            x = order[j]
            assert set(nodes[x]) <= stack.keys()
            built.add(x)
            dead = [u for u in nodes[x] if children[u] <= built]
            for u in dead:
                del stack[u]
            dst = next(k for k in range(1, len(nodes) + 1) if k not in stack.values())
            if children[x]:
                stack[x] = dst
            records.append(dst)
        assert not stack
        # Each output update is immediate at the birth of its contributor.
        # Recompute the coefficient mask on all products, followed by every
        # one of the original 729 tensor cells as packed binary slices.
        products = {}
        for k in order:
            if k[0] == 2:
                products[k] = 1 << k[1]
            if k[0] == 3:
                a, b = nodes[k]
                products[k] = products[a] ^ products[b]
        sums = 0
        final = [0] * len(word)
        for b in range(9):
            users = outputs.get(1 << b, ())
            sums += max(0, len(users) - 1)
            for u in users:
                for j in range(len(word)):
                    if products[u] >> j & 1:
                        final[j] ^= 1 << b
        assert final == [z for x, y, z in word]
        assert src.tensor(word) == goal
        price = sum(k[0] != 2 for k in order) + sums
        assert price == sum(map(len, scripts)) + len(word) - 8
        receipts.append([i, price, max(records), scripts, path, records])
    return receipts
