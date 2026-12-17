"""Hash-consed arithmetic and the safe-real Work 127 EML lowering.

A graph counts structural gates. Only its arithmetic source is run on large
integers. The EML target has no floor, implicit modular arithmetic or loop.
"""

from collections import Counter
from fractions import Fraction
from math import exp, log


class Graph:
    def __init__(self):
        self.nodes = []
        self.ids = {}
        self.support = []
        self.expanded = []
        self.depth = []

    def node(self, op, *args):
        key = (op, *args)
        if key not in self.ids:
            i = len(self.nodes)
            self.nodes.append(key)
            self.ids[key] = i
            s, cost, depth = 1 << i, int(op != "load"), 0
            if op != "load":
                for j in args:
                    s |= self.support[j]
                    cost += self.expanded[j]
                    depth = max(depth, self.depth[j] + 1)
            self.support.append(s)
            self.expanded.append(cost)
            self.depth.append(depth)
        return self.ids[key]

    def load(self, value):
        return Expression(self, self.node("load", value))

    def measure(self, roots):
        active = 0
        for i in roots:
            active |= self.support[i]
        counts = Counter(op for j, (op, *_) in enumerate(self.nodes) if active >> j & 1)
        loads = counts.pop("load", 0)
        return dict(
            shared=sum(counts.values()),
            loads=loads,
            ops=counts,
            expanded=sum(self.expanded[i] for i in roots),
            depth=max(self.depth[i] for i in roots),
        )

    def run(self, env):
        values = []
        for op, *args in self.nodes:
            if op == "load":
                (k,) = args
                value = env[k] if isinstance(k, str) else k
            else:
                x, y = (values[j] for j in args)
                if op == "+":
                    value = x + y
                elif op == "-":
                    value = x - y
                elif op == "*":
                    value = x * y
                elif op == "E":
                    if y <= 0:
                        raise ValueError("nonpositive EML logarithm")
                    value = exp(x) - log(y)
                else:
                    raise ValueError("unknown opcode")
            values.append(value)
        return values

    def lower(self):
        target = Graph()
        one = target.node("load", 1)

        def E(a, b):
            return target.node("E", a, b)

        def X(x):
            return E(x, one)

        def L(x):
            return E(one, X(E(one, x)))

        def S(a, b):
            return E(L(a), X(b))

        def G(x):
            return S(X(x), x)

        def A(x, y):
            return S(X(x), S(G(x), y))

        def P(a, b):
            return X(A(L(a), L(b)))

        def M(x, y):
            a, b, c, d = X(x), G(x), X(y), G(y)
            return S(A(P(a, c), P(b, d)), A(P(a, d), P(b, c)))

        mapping = []
        for op, *args in self.nodes:
            if op == "load":
                mapping.append(target.node(op, *args))
                continue
            x, y = (mapping[i] for i in args)
            if op == "+":
                r = A(x, y)
            elif op == "-":
                r = A(x, S(G(y), X(y)))
            elif op == "*":
                r = M(x, y)
            else:
                raise ValueError("expected arithmetic")
            mapping.append(r)
        return target, mapping

    def compare(self, roots):
        target, ids = self.lower()
        return dict(arithmetic=self.measure(roots), eml=target.measure([ids[i] for i in roots]))


class Expression:
    def __init__(self, graph, index):
        self.graph, self.index = graph, index

    def binary(self, op, b):
        if not isinstance(b, Expression):
            b = self.graph.load(b)
        if self.graph is not b.graph:
            raise ValueError("different graphs")
        return Expression(self.graph, self.graph.node(op, self.index, b.index))

    def __add__(self, b):
        return self.binary("+", b)

    __radd__ = __add__

    def __sub__(self, b):
        return self.binary("-", b)

    def __rsub__(self, b):
        return self.graph.load(b) - self

    def __mul__(self, b):
        return self.binary("*", b)

    __rmul__ = __mul__

    def __pow__(self, n):
        if type(n) is not int or n < 0:
            raise ValueError("natural exponent required")
        if n == 0:
            return self.graph.load(1)
        if n == 1:
            return self
        h = self ** (n // 2)
        return h * h if n % 2 == 0 else h * h * self


def bits(x):
    return max(abs(x.numerator).bit_length(), x.denominator.bit_length())


def polynomial(degree, mode):
    g = Graph()
    x = g.load("x")
    if degree == 2:
        coeff = (1, 1, 41)
    elif degree == 6:
        coeff = (1, -15, -1493, 9243, 401884, -143652, -4128984)
    else:
        raise ValueError("unknown control")
    if mode == "horner":
        value = x + coeff[1]
        for c in coeff[2:]:
            value = value * x + c
    elif mode == "direct":
        value = x**degree
        for i, c in enumerate(coeff[1:-1], 1):
            term = x ** (degree - i)
            value = value + (term if c == 1 else term * c)
        value = value + coeff[-1]
    else:
        raise ValueError("unknown evaluation")
    if degree == 6:
        value = value * Fraction(1, 72)
    return g, value.index
