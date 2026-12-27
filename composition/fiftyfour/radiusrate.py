"""Spectral growth and integer invariants for hidden angles with block resets."""

import numpy as np

from ._radiusproof import (
    WORDS,
    alphabet,
    block_control,
    compiler,
    construct,
    cycle,
    describe,
    root,
)


def run(times, inputs):
    result = []
    with compiler() as lib:
        for name, words in WORDS.items():
            for n, w in enumerate(words, 1):
                Z = alphabet(name, n)
                H = cycle(Z, w)
                p = root(H)
                out = {
                    "name": name,
                    "length": n,
                    "pattern": w,
                    **describe(p, len(w) // n),
                }
                if n == 1:
                    cap = out["block_rate_units_1e16"][0]
                    assertions = []
                    for i, A in enumerate(Z[0]):
                        if i == w[0]:
                            continue
                        x = np.ones(32, dtype=object)
                        M = A.astype(object)
                        for j in range(1, 1025):
                            x = M @ x
                            if max(x) * 10 ** (16 * j) < cap**j:
                                assertions.append((i, j, int(max(x))))
                                break
                        else:
                            raise AssertionError((name, i))
                    out["upper"] = assertions
                else:
                    out.update(construct(lib, Z, w, H, p))
                result.append(out)
    return {"series": result, "single_pattern": block_control()}
