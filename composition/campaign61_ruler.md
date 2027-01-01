# LXI · From a measured class to its supports

[Scope](lxi_hodge/scope.md) · [Earlier proposals](lxi_hodge/followup.md) · [Forecasts and controls](sixtyone/ruler.md) · [Geometry of Context](context/README.md)

**For a single complete-intersection class, a successful support test below the hypersurface degree now constructs a cycle on the proposed section.** If the hypersurface and section have degrees $d,k$ with $k<d$, the sharp uniform number of Taylor orders needed is $\lfloor d/(d-k)\rfloor$ under the dimension condition below. Each order asks for membership in one fixed ideal. Eliminating the parameter then gives a signed cycle with a computable ambient correction.

## Three decisions on one marked class

1. **Recognize the model.** The [reconstruction](campaign61_rulerframe.md) starts with the proposed quadric pullback, checks its residue constant and the degree-$m$ lower bound and recovers every minimum section. A fresh triangular quartic hides its actual frame from the decoder. [Unequal recognition](campaign61_rulerinverse.md) recovers a split after a polynomial change of generators using a finite matrix square root. Two actual integral classes on different smooth quartics have the same polynomial moments and the same first ideal. One minimum locus is a smooth quadric of dimension six. The other is a singular cone of dimension five. Testing the ambient equation in the square of the recovered ideal distinguishes them.
2. **Locate the support and produce the cycle.** The [weighted split theorem](campaign61_rulersplit.md) applies on a smooth $2p$-dimensional hypersurface for $(p+1)(d-2)\ge d$. It proves necessity, sufficiency, independence of intermediate choices, explicit Chow support and sharpness for all $k<d$. The [quintic](campaign61_rulerodd.md) shows a two-component support locus one step above the minimum. The same chapter gives a partial derivative that first fails at order 33 in degree 33. At $k=d$ the positive weight disappears. See [the global test](campaign61_invariant.md), [other jet bounds](campaign61_invariant_jets.md) and [marked loops](campaign61_meridian.md).
3. **Pay for the information actually withheld.** A hidden nonsingular quadratic form needs 36 exact scalar readings even adaptively. A known polynomial frame and $F$ need zero. For integral symmetric entries [a new list of 37 binary masks](campaign61_rulerpanel.md) withstands any one loss at multiplier two. Retaining the old 36 needs 39 to attain that multiplier. The section compares a genuine cone quotient, where a unit repair relation coexists with multiplier four.

## Return to the earlier integral experiments

[Changing one polarization](campaign61_rulermiddle.md) converts a previously zero lower marginal into an algebraic reading of a primitive coordinate. With two possible changes known at decoding and one erased scalar, the full coordinate prices on six and eight sites are 9 and 21. The individual anchored Jones term uses 6 and 16. The old joint gate is now liable to lose rank. The predictions return to the same legal membership masks, the noncrossing diagrams and the ordered offsets.

[Two elliptic motions](campaign61_rulercm.md) take the best common pairing from 128 to 256. A sum of 24 explicit products of integral cross divisors still returns 128, including after a lost physical slot with announced repair. Removing a nonconstant synthesis frequency forces 256. The return to the quadratic and cone calculations is the distinction between restoring a missing address and restoring a missing integral direction.

## Reproduction

From the repository root with the project environment, use a fresh output directory and compare each complete result against the checked archive.

```bash
out=$(mktemp -d)
for suffix in frame odd split inverse panel middle anchor cm
do
    python -B -m composition.sixtyone.ruler"$suffix" --out "$out/ruler$suffix.json"
    cmp "$out/ruler$suffix.json" "artifacts/campaign61/ruler$suffix.json"
done
python -B -m unittest -v test_composition61_rulerframe test_composition61_rulerpanel
```

Each chapter links its own code and evidence. The helpers are [polynomial routines](sixtyone/ruler.py) and [serialization](sixtyone/calibrations.py). All finite checks use the stated model. The geometric arguments are manuscript proofs, without a formal verification or priority claim.

## Limits and next tests

* The sharp depth is for one specified complete-intersection line and affine variations over **all** multipliers and numerators. It measures order, with no bound of that size on total scalar queries. The two-class control above resolves one special case. A general sum can cancel a failure independently visible on its summands. Test a family of sums keeping the first ideal fixed while moving the binary roots.
* Recognition assumes exact comparison data. The quartic decoder knows its triangular chart and the unequal test supplies a changed frame and a coefficient solution. A blind identification of arbitrary period fields, descent of individual subvarieties and a classification of all Chow realizations are open here.
* Unit repair was proved on the indicated lattices and probe sets. The cone calculation uses its generated lattice, the anchored menu fixes which sites may appear, and the CM installation is common in cohomology. A useful next test is to forbid a specific geometric divisor product while preserving all harmonic permissions. Conversely, try a constrained probe family on the cone with identical rational span and a different saturation index.
