# An ordinary zeta theorem used as a Lean input

[Review](../../campaign57_gln.md) · [Proof path](paths.md) · [The integrated wave](covariance.md) · [Clock recovery](alias.md) · [Verification](verification.md)

## A direct application

We had an [arithmetic and spectral comparison](../../campaign57_waveinside.md) before this review. A stronger question asks when finite measurements obtained from zeros can actually be interpreted as inner products, and what information is lost on taking their norm. There is a direct way to use the formalization for this.

[Wave.lean](Wave.lean) imports Mathlib. [WaveAt.lean](WaveAt.lean) imports the former file and a compiled [solution module](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/RiemannHypothesisAndCodes.lean#L9). It typechecks this application at the ordinary, unqualified Mathlib target.

```lean
example : _root_.RiemannHypothesis := GaussianFoundations.Main.riemann
```

The zero predicate uses exactly the three hypotheses in this definition. It requires a zero of `riemannZeta`, excludes the negative even integers and excludes 1. In particular it does not put the real part of the zero into the premise.

For $w_s(t)=\exp((s-1/2)t)$, the statement is equivalent to $|w_s(1)|=1$ **for every such zero**. This follows by the real exponential and injectivity. It is the theorem `test_one`. The observation time is fixed but the population of zeros is unrestricted. A bounded list would give a weaker assertion.

Form an arbitrary finite kernel $K(v)=\sum_{k\in J}m_k w_{s_k}(v)$ at such zeros. The theorem `spectral_test` in the second file now has **no RH hypothesis**. For positive real weights the following real quantity is nonnegative, and vanishes exactly when every inner sum on the right vanishes.
\[
 \operatorname{Re}\sum_{i,j\in I}a_i\overline{a_j}K(t_i-t_j)
      =\sum_{k\in J} m_k
           \left|\sum_{i\in I}a_i w_{s_k}(t_i)\right|^2 .
\]
The identity itself follows in `energy` for arbitrary real weights. It uses $w_s(t-u)=w_s(t)\overline{w_s(u)}$. Positivity of every weight is needed to read the entire null space. Repetition of a zero is harmless, and neither an enumeration nor simplicity of the zeros is assumed.

Lean 4.34.1 reported `propext`, `Classical.choice` and `Quot.sound` for both the imported result and `spectral_test`. The [joint file](Audit.lean) also loads the independent examples on local parameters and finite geometry. It excludes the separate challenge-based projector experiment. The [verification record](verification.md) distinguishes local compilation from export checks.

## Which additional conclusions need mathematics outside this Lean file?

* On the critical line $s(1-s)=1/4+\gamma^2$. Thus the terms at a conjugate pair in the [integrated wave](covariance.md) have a common positive weight and contribute $2m_\gamma\cos(\gamma t)/(1/4+\gamma^2)$. The [finite clock comparison](alias.md) uses this particular dependence of the weight on frequency. Treating the weights as arbitrary loses an identification result.
* For an infinite positive summable system, a fixed finite set of times passes through the identity by absolute convergence, since all summands have unit modulus before weighting. Nullity still means that each positive term vanishes. The summability calculation, the arithmetic explicit formula, the [primitive filters](delays.md), and the [gain limit](gain.md) are paper deductions.
* The [two-point cup](cup.md) is a further interpretation. It requires one compatible model realizing both measurements with the specified normalization. Neither the finite identity nor ordinary RH constructs it. Likewise the finite spectral kernel does not by itself supply [automorphic continuation or local parameters](automorphic.md).
