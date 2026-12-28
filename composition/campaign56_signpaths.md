# An ordered triple decides the octonion sign on every balanced pair

[Forecast](fiftysix/reflected_plan.md) · [Physical cuts and convention](campaign56_transport.md) · [Guarded comparison](campaign56_rayorders.md) · [Program](fiftysix/signpaths.py) · [Certificates](../artifacts/campaign56/signpaths.json) · [Checks](../test_composition56_signpaths.py)

For a balanced switch word $w$, let $w^*$ reverse the order and interchange A and B. Use the same label increments $1,13,27,28$ and close along the baseline. The words have identical directed displacement counts on the cylinder. On reversing the open velocity list and conjugating each complex velocity, each A block becomes a B block and conversely. This operation preserves every open lag. The last chord is real, so the closed lists agree in cyclic power too.

With the two [pilot cut transports](campaign56_transport.md#one-common-physical-connection), the column-action returns satisfy
\[
  H(w^*)=Z^{\,\#\mathrm{AAB}(w)+\#\mathrm{ABB}(w)}H(w),\qquad
  Z=\mathrm{diag}(1,1,-1,-1,-1,-1,1,1).
\]
Here the counts are **ordered subsequences**, including nonadjacent visits. They are exactly the two coefficients in the positive ordered expansion using letters $1+X,1+Y$. Modulo two their sum detects the entire difference between the two frame returns. This gives a geometric meaning to a third-order word measurement for the specific connection.

## Derivation

Write $C=BAB$ here. The signed permutations satisfy $A^4=B^2=C^4=I$, $AC=CA$ and $Z=A^2C^2$. The 32 products $A^i C^j B^b$ for $0\le i,j<4$, $0\le b<2$ are distinct. These facts follow on the seven imaginary units and the checker verifies multiplicativity on the basis products. In particular $Z$ is central and has order two. The actions preserve the homogeneous basis up to sign and permutation. A general change of octonion frame can mix the grades. Also $ABA\ne BAB$, so the two cut maps by themselves cannot serve as braid generators.

For $q$ copies of each letter, slide the B actions to the right in the matrix product. A letter A becomes C if it has an odd number of later B letters. If $j$ counts these events then $H=A^{q-j}C^jB^q$. On the partner, $j^*$ counts B's with an odd number of earlier A's. The two unsigned sums before taking parities both count AB. Use
\[
 (x\bmod2)\equiv x-2\binom{x}{2}\pmod4 .
\]
Thus $j^*-j$ is twice the difference of the two triple counts modulo four, proving the formula. This also accounts for arbitrary common continuations. A sign gap persists through every shared invertible transport. If **each repeats its own lap** the gap disappears on every even power.

| Blocks | Same necklace, equal | Same necklace, different | Different necklaces, equal | Different necklaces, different |
|---:|---:|---:|---:|---:|
| 4 | 0 | 1 | 0 | 0 |
| 6 | 2 | 4 | 0 | 0 |
| 8 | 11 | 8 | 0 | 8 |
| 10 | 28 | 32 | 22 | 28 |
| 12 | 96 | 46 | 108 | 180 |
| 14 | 186 | 192 | 618 | 656 |

Count each unequal pair once, retaining the actual origins. Equality here is of the based matrices. At ten blocks every return has the form $A^iC^jB$. Conjugating by $A^2$ multiplies it by $Z$, so all 28 new gaps between distinct necklaces also disappear on forgetting the frame up to conjugacy. At eight the pilot includes $I$ versus $Z$, which survive that quotient.

## Shortest physical continuation and a movable reference

Use the real quadratic step $x^2+5/4$ at $x=1/2+u$, $u=H e_2$. Its fixed sphere makes each subsequent block act on the unit $u$ by transport alone. Retain the scalar pair
\[
   \|(e_1 e_2)x+e_7\|^2,\qquad
   \|e_1(e_2x)+e_7\|^2 .
\]
The two histories give opposite $u$ supported at the same one of $2,3,4,5$. Only axis 4 exposes the sign in this panel. There the values are $17/4,1/4$ in one order or the other. The associator has the same norm on both. From axes $2,3,4,5$ the shortest additional words are respectively B, BA, empty, A. This follows by the directed basis actions and is checked over the group. In particular the first available scalar can require **two** further complete blocks. The data store squared norms multiplied by four, including the associator norm.

For example, `AAAAABBBABBB` against `AAABAAABBBBB` starts on axis 3. BA exposes the sign. On the common extension ABA, transporting just the final reference $e_7$ from the beginning reverses which bracketing gives the larger value. The comparison uses the same installation on both histories. Transporting all marks preserves all scalar readings by equivariance. The finite check searches shortest words in both versions over the entire 32-element group. All 32 initial frames admit a reversal. Six require more than four added blocks, and the maximum is six.

At a freely selected terminal axis one may instead calibrate the final vector along $(e_1e_2)u$ using the predicted first candidate. The two left-bracket values separate without additional travel. If $u$ lies on axis 2 or 3 the right bracket is then identical to the left by quaternion associativity. Changing the second mark to $e_4$ restores the bracket contrast there. Thus paying for the choice of seam measurement differs from paying for the shortest continuation at a fixed installation. The [bare-square orthogonal symmetry](campaign56_transport.md) applies before the extra product and marks.
