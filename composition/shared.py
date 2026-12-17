"""Disjoint-support linear circuits, with free signs and fan-out."""
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations

from .geometry import indices


def _positive(form):
    return form if form[0] > 0 else tuple(-x for x in form)


def _forms(rows):
    for row in rows:
        if not any(row) or any(x not in (-1, 0, 1) for x in row):
            raise ValueError("nonzero signed forms required")
        yield tuple(x*i for i, x in enumerate(row, 1) if x)


@lru_cache(maxsize=16384)
def _splits(form):
    result = []
    # Only the side containing the first literal is distinguished.
    for mask in range(1, 1 << (len(form)-1)):
        a = tuple(x for i, x in enumerate(form) if not ((2*mask >> i) & 1))
        b = tuple(form[i+1] for i in indices(mask))
        result.append((a, b))
    return result


@dataclass(frozen=True)
class Circuit:
    """Inputs numbered from one, then gates. A negative reference negates."""
    lower: int
    gates: tuple
    outputs: tuple

    def verify(self, rows):
        n = len(rows[0])
        values = [None] + [tuple(int(i == j) for j in range(n)) for i in range(n)]

        def read(ref):
            if type(ref) is not int or not 1 <= abs(ref) < len(values):
                raise ValueError("dangling wire")
            v = values[abs(ref)]
            return v if ref > 0 else tuple(-x for x in v)

        for i, j in self.gates:
            x, y = read(i), read(j)
            if any(a*b for a, b in zip(x, y)):
                raise ValueError("overlapping inputs")
            values.append(tuple(a+b for a, b in zip(x, y)))
        if tuple(map(read, self.outputs)) != rows or not 0 <= self.lower <= len(self.gates):
            raise ValueError("incorrect signed interface or interval")
        return self

    def transpose(self, width):
        """Reverse a live graph and sum at fan-outs. All input letters must occur."""
        gates = []
        incoming = [[] for _ in range(width+len(self.gates)+1)]

        def wire(i, value):
            incoming[abs(i)].append(value if i > 0 else -value)

        for k, ref in enumerate(self.outputs, 1):
            wire(ref, k)
        outputs = []
        for i in reversed(range(1, len(incoming))):
            if not incoming[i]:
                raise ValueError("unused input or gate")
            acc, *rest = incoming[i]
            for x in rest:
                gates.append((acc, x))
                acc = len(self.outputs)+len(gates)
            if i > width:
                for ref in self.gates[i-width-1]:
                    wire(ref, acc)
            else:
                outputs.append(acc)
        return Circuit(max(0, self.lower+len(self.outputs)-width), tuple(gates),
                       tuple(reversed(outputs)))


@lru_cache(maxsize=4096)
def _choose(requested, limit):
    """Minimum closed set of nontrivial subforms. Return a live upper witness."""
    names, codes, rules = [], {}, []

    def node(form):
        if len(form) == 1:
            return 0
        if form not in codes:
            opts = tuple(node(a) | node(_positive(b)) for a, b in _splits(form))
            codes[form] = 1 << len(names)
            names.append(form)
            rules.append(opts)
        return codes[form]

    required = sum(map(node, requested))
    frequency = Counter(j for opts in rules for mask in opts for j in indices(mask))

    def unresolved(state):
        for i in indices(state):
            opts = rules[i]
            if not any(x & state == x for x in opts):
                yield tuple(sorted({x & ~state for x in opts}))

    def priority(x):
        return x.bit_count(), -sum(frequency[i] for i in indices(x)), x

    # Greedy completion gives the initial ceiling.
    best = required
    while todo := list(unresolved(best)):
        best |= min(min(todo, key=len), key=priority)
    seen = set()
    lower = required.bit_count()

    def search(state):
        nonlocal best, lower
        if state in seen or len(seen) >= limit or state.bit_count() >= best.bit_count():
            return
        seen.add(state)
        todo = sorted(unresolved(state), key=len)
        if not todo:
            best = state
            return
        # Every unresolved node needs a split. Disjoint families of
        # missing children contribute additive lower bounds.
        used, bound = 0, state.bit_count()
        for opts in todo:
            pool = 0
            for x in opts:
                pool |= x
            if not pool & used:
                used |= pool
                bound += min(x.bit_count() for x in opts)
        if state == required:
            lower = bound
        if bound >= best.bit_count():
            return
        for extra in sorted(todo[0], key=priority):
            search(state | extra)

    search(required)
    if len(seen) < limit:
        lower = best.bit_count()
    return lower, tuple(names[i] for i in indices(best))


def compile_stage(rows, limit=50000):
    """Optimize in the given orientation. Branches may stop at a state cap."""
    forms = tuple(_forms(rows))
    demanded = tuple(sorted({_positive(f) for f in forms if len(f) > 1}))
    lower, selected = _choose(demanded, limit)
    available = set(selected)
    circuit = []
    width = len(rows[0])
    refs = {(i,): i for i in range(1, width+1)}

    def build(form):
        key = _positive(form)
        if key not in refs:
            for a, b in _splits(key):
                if all(len(x) == 1 or _positive(x) in available for x in (a, b)):
                    circuit.append((build(a), build(b)))
                    refs[key] = width+len(circuit)
                    break
        return refs[key] if form[0] > 0 else -refs[key]

    outputs = tuple(map(build, forms))
    return Circuit(lower, tuple(circuit), outputs).verify(rows)


def compile_host(host, limit=50000):
    """The third stage acts on product symbols, with the original output labels."""
    left, right, labels = zip(*host)
    a, b, dual = (compile_stage(rows, limit) for rows in (left, right, labels))
    output = dual.transpose(len(labels[0])).verify(tuple(zip(*labels)))
    return a, b, output


def interval(stages):
    return sum(c.lower for c in stages), sum(len(c.gates) for c in stages)
