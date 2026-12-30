# The identity conjugate from three local readings

[Global label theorem](separation.md) · [Lean moment calculation](group_ring/Three.lean) · [One target](group_ring/Target.lean) · [Two axes](group_ring/Axis.lean) · [Several targets](siblings.md) · [Global witnesses](global_sample.md) · [Proof audit](group_ring/README.md)

The [actual tensor-product step](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L360-L405) invokes simultaneous separation for every pair of conjugates, then keeps just the pair $(g_1,g_1)$ indexed by the identity. This changes the measurement question. A global positive decomposition and **one marked character per good split place** suffice for the local identification of that pair. At the place the character is used in both slots. Read the powers zero, one and two of that diagonal twist.

The [Lean proof](group_ring/Axis.lean) treats the abstract product action with exactly the first eight separation laws. The following dictionary with the concrete number-field step is a source comparison. No edited version of the number-field client is assumed to have compiled.

## 1. Which factors survive?

Use $\Gamma\times\Gamma$ as labels. Write the action as
\[
 \lambda_{a,b}(\psi,\theta)=\eta_a(\psi)\eta_b(\theta).
\]
Here $\eta_a$ is conjugation on the scalar twisting character. Fix $g\in\Gamma$. At a given place choose $\psi$ with $\chi_w(\eta_g(\psi))=z$ and $\chi_w(\eta_a(\psi))=1$ for every $a\ne g$. Both slots are good. In the packet of the $l$th power of $(\psi,\psi)$ the target is multiplied by $z^{2l}$, either punctured axis by $z^l$, and the complement by one.

Let $E_l(k)$ be the sum of the $k$th powers of the entries in that transported union. The three readings give
\[
 \begin{split}
 E_2(k)-(1+z^k)E_1(k)+z^k E_0(k)
  &=(z^{2k}-1)(z^{2k}-z^k)\,p_k(Y_{g,g}).
 \end{split}
\]
Indeed the filter $(T-1)(T-z^k)$ kills both rival classes. The target multiplier is nonzero if $z^{2k}\ne1$. The argument uses all entries of the three local multisets, with multiplicities. It does not infer a list of roots from three scalar traces.

If the two competing target lists have sizes $a,b$ and nonzero roots, test through $\max(a,b)$ and pad the shorter by zeros. Newton identities force equality. Without knowing either size, the common total $R=\sum_{i,j}|Y_{i,j}|$ bounds both sizes. For example any finite order greater than $2R$ works. In Lean, `three` uses the bound on target sizes and `three_total` uses the total. These are sufficient bounds. With a fixed rank $r$ on both targets the exact condition for arbitrary lists against a nonempty complementary group of rank at least $r$ is $\operatorname{ord}(z^2)>r$ in the finite order case. Indeed a complete orbit of $z^2$ of size at most $r$ can be exchanged between the target and that group without changing even the infinite sequence of readings.

**Two fixed twists fail uniformly even for a $2\times2$ tensor product of singleton lists.** After removing common scalings, write the relative phases multiplying the first entry on the two axes as $s,t$. For the first query choose the left entries $(1,-s_1)$, for the second choose the right entries $(1,-t_2)$. Negate both right entries. Each query is invariant by opposite pairing on one axis. The desired product changes sign. The [checks](separation.py) take the identity and the first diagonal power and verify separation by the second power. The [cyclic version](global_sample.md#two-fixed-queries-fail-at-every-rank) works at every degree greater than one and all positive ranks, even for globally realizable inputs sampled at finitely many places. [Globally conjugate lists](conjugate.md) have a different contract.

## 2. Where the source supplies the hypotheses

| Source input | Use in the alternative argument |
|---|---|
| [Construction of the packets and split good set](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L360-L388) | Keep the cyclic induction, base change, support, nonzero Satake entries and split-place multiplicity one. These give the first eight laws. The local lists are the tensor products of the two indicated conjugate Satake multisets. |
| [Choosing a fresh split place](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L389-L397) | Keep the infinitude and finite exclusion argument. |
| [`mkR`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L282-L291) | Take a mark for one coordinate with $N=1$. The selected character is nontrivial on a unit, all rivals there are trivial, and the mark is good on the protected set. Put it in whichever one of the two slots differs, leaving the other at one. This gives `AxisFresh`. |
| [`mkU`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L292-L301) | Choose $g=g_1$, $N=2R$ and the auxiliary place equal to the primary one. Off the chosen index the local characters are trivial. The one large order on the uniformizer gives `AxisOrder`. |
| [Conclusion](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L400-L405) | `axis_target` returns $S(1)=\sum B_{a,b}$ and the required readings of $B_{g_1,g_1}$ on all good split places. Sphericality at the other required places still follows from membership in $S(1)$ and the untwisted packet theorem. |

Thus in this route the [simultaneous subset and order constructions](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L314-L354), with a second order chosen after the exponent of the first character is known, can be bypassed at this call site. The original source includes those arguments. Their presence in the exported proof is an observation about that proof. [The number-field test](client/README.md) uses the smaller hypotheses inside the Lean proof and separates that result from the checks of its callers.

**Three is a local count.** The proof of the global decomposition still uses the packet law for every twist, the ability to find new ramification away from finite sets, and a common global determination principle. The marked character may depend on the place. In particular this does not produce a fixed set of three global Hecke characters working separately at every split place.
