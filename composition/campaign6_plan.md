# Campaign VI plan · Gadget search and the Walsh–Hadamard transform

**18 December 2026** · [Completed experiments](campaign6.md) · [Campaign V](campaign5.md) · [Prime and EML results](campaign5_primes.md)

The common question is which measurements suffice to reconstruct, price or exclude a configuration. The following are proposed experiments. Two preliminary bounds and a batch check for VI-K are recorded below.

| Line | First experiment |
|---|---|
| VI-A · Matrix composition | Try substitutions that reduce product count. Target a 23-to-22 step and certify every ordered coefficient. |
| VI-B · Arithmetic geometry | Search for shared covector obstructions across presentations and higher lifting digits. |
| VI-C · Compiler | Allow successive differences and internal cancellation. Check liveness, reversal and the price of reuse. |
| VI-D · Pascal geometry | Compare recovery from labelled intersections, multiplicities and ordered coefficients. |
| VI-E · Steering | Test overlap scores conditional on marginal incidence, including their construction cost. |
| VI-F · Gamma geometry | Measure how shared wire forms affect angles as height and dimension change. |
| VI-G · Work2 | Build legal rewrite graphs and determine which cycles survive the actual attaching relations. |
| VI-H · Prime polynomials | Extend the families and compare universal-divisor rejection, marginal counts and exact masks on new intervals. |
| VI-I · EML | Compare shared and stateful implementations, charging scaling and host operations separately. |
| VI-J · Diophantine constraints | Transfer cost-aware schedules to new batches, including planning cost and operand width. |
| **VI-K · Walsh–Hadamard** | **Search for fast exact transforms and reuse across overlapping gadget boxes.** |

## VI-K · Two distinct targets

For $N=2^d$, use the unnormalized Sylvester transform $H_N=H_2^{\otimes d}$, with entries $(-1)^{\langle i,j\rangle}$ in binary index order. Keep normalization, permutation and signs explicit.

1. **One dense transform.** Start at $N=4,8,16$. The usual butterfly computes $(x+y,x-y)$ for two operations, giving 8, 24 and 64 additions or subtractions respectively. Check the entire coefficient matrix exactly. Use $H_N^2=NI$ as a secondary check. Reduction modulo two loses all signs.
2. **A family of overlapping transforms.** [Plan 8, §12](../plan-8-seed.md#12-exploration-constellation-b--fourier-collapse-and-the-lifted-successor) computes a signed gadget's best pairing from the largest absolute Walsh coefficient on its box. Compare independent transforms, a shared circuit and direct scoring on the boxes actually visited by VI-A. Separate producing every coefficient from computing just a maximum or a maximizing witness.

### Why the compiler needs a larger search space

In the [Campaign V compiler](cancellation.py) a terminal difference requires a retained demand with one more input. Every row of $H_N$ has the same weight $N$. The rule therefore leaves only the disjoint-support core.

**Bound for that core.** Give signs and fan-out zero cost. Each binary addition or subtraction must join disjoint supports. A gate $g$ of support size $s_g$ has entries in $\{0,\pm1\}$. If it feeds $k_g$ output rows, each such row agrees with the gate up to sign on its support. Orthogonality gives
$$
k_g s_g^2 \le \lVert H_N g\rVert^2 = N s_g .
$$
Here $g$ also denotes the gate's coefficient vector. Unfold an output as a binary tree. Every input appears exactly once, since merging two paths carrying that input would violate disjointness. The sum of internal support sizes equals the sum of leaf depths, at least $N\log_2 N$ by the binary tree depth bound. Summing over all outputs of a $G$-gate circuit gives
$$
N^2\log_2 N \le \sum_g k_gs_g \le NG.
$$
The butterfly attains equality. Thus **the existing model already has an exact optimum of $N\log_2 N$**. In an optimal disjoint circuit every output tree is balanced and every gate saturates $k_gs_g=N$. These are useful pruning criteria for enumerating equivalent optima. The proof does not cover overlapping intermediate supports.

### A direct payoff for matrix composition

Consider an arbitrary $9\times9\times9$ array of weights on the coefficient cells of a three-by-three matrix product. Each axis has 36 unordered pairs. For each pair $(i,j)$ generate $x_i+x_j$ and $x_i-x_j$. Omitting global sign gives 72 two-entry forms. Including the nine singletons gives 81 forms. Apply these one-axis maps successively, retaining earlier work.

| Requested boxes | Boxes | Coefficients | Separate butterflies | Shared stages | Shared total |
|---|---:|---:|---:|---|---:|
| Two indices on each axis | 46,656 | 373,248 | 1,119,744 | 5,832 + 46,656 + 373,248 | 425,736 |
| One or two indices on each axis | 91,125 | 531,441 | 1,417,176 | 5,832 + 52,488 + 472,392 | 530,712 |

The first row shares intermediate sums across $36^3$ eight-point transforms. In the second, an axis can also pass singleton inputs through unchanged. Each output is a tensor product of three signed forms. The factorization proves the identities for all inputs. On a seeded integer array we also checked every coefficient against direct signed summation.

**Exact all-output bound.** The second row produces $81^3$ distinct linear forms up to sign, of which $9^3$ are inputs. Each scalar gate can supply at most one new form up to sign. The construction costs exactly $81^3-9^3=530712$, attaining that lower bound even if cancellation is allowed. This argument assumes individual scalar outputs and free wiring. It leaves room to improve the first row and subset queries. These are arithmetic counts. Measure storage, data movement, maxima and wall time separately.

### Benchmarks and stopping criteria

* Extend the compiler with internal signed overlaps and, separately, exact dyadic scalings. Keep three ledgers for addition/subtraction alone, arithmetic with each scalar multiplication charged, and fused multiply-add instructions. Report depth, live storage, coefficient growth and measured runtime. Charge any final rescaling before claiming a saving for the unnormalized transform.
* Reproduce [Alman and Rao](https://arxiv.org/abs/2211.06459) and compare with the [Sussman circuit repository](https://github.com/jacobalansussman/wht-fewer-operations), which reports a bound of $(5/6)N\log_2 N+N$ for $N=8^j$ with scalar multiplications charged. At 64 points that bound ties the ordinary 384 operations. At 512 points it gives 4,352 against 4,608. Independently replay the baseline before comparing candidate circuits. These are references, without a best-known claim.
* Study whether a local saving survives tensor powers, including interstage scaling and permutations. [OpenAI's finite tensor savings paper](https://github.com/openai/math/tree/main/preprints/Finite-tensor-savings-and-exact-Fourier-circuits-September-25-2026) motivates this question. Its Fourier result needs a separate transfer argument for the Walsh target.
* Feed actual subsets of VI-A box requests to VI-C. Compare the six axis orders, memoization of common subtransforms and incremental updates as requests change. Test VI-E's predictors against measured savings, and use VI-G to compare legal butterfly schedules. Report an exact certificate, a cost interval or a clearly bounded unsuccessful search for each panel.

### Reproduce the batch check

~~~python
from itertools import combinations, product
from random import Random

rng = Random(6011)
h = [rng.randrange(-1000, 1001) for _ in range(9**3)]
singles = [((i, 1),) for i in range(9)]
pairs = [((i, 1), (j, s)) for i, j in combinations(range(9), 2) for s in (1, -1)]

for full in (False, True):
    keys = singles + pairs if full else pairs
    values, stages = h, []
    for stride in (81, 9, 1):
        layer = []
        for start in range(0, len(values), 9*stride):
            if full:
                layer.extend(values[start:start+9*stride])
            for (i, _), (j, sign) in pairs:
                layer.extend(values[start+i*stride+k] + sign*values[start+j*stride+k]
                             for k in range(stride))
        stages.append(len(layer) - (len(values) if full else 0))
        values = layer
    separate = 0
    for (a, b, c), y in zip(product(keys, repeat=3), values, strict=True):
        assert y == sum(s*t*u*h[81*i+9*j+k] for (i,s),(j,t),(k,u) in product(a,b,c))
        separate += sum(len(e) == 2 for e in (a,b,c))
    print(len(values), separate, stages, sum(stages))
~~~
