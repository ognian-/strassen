# Local absence at every auxiliary place and a coefficient-place control

[The fixed Kummer point](campaign64_strata_kummer.md) · [Prediction](campaign65_strata_forecast.md) · [Period checks](sixtyfive/strata.py) · [Ledger](../artifacts/campaign65/strata.json)

Keep $a=-(32-i)/(32+i)$, the non-CM elliptic curve $E_a:w^2=x(x-1)(x-a)$, its Kummer K3 and the higher cycle $Z_a$. On the primitive part remaining after the old divisor axes take
$$
     V_\ell=\operatorname{Sym}^2 H^1_{\rm et}
               (E_{\bar k},\mathbf Q_\ell)(2).
$$
Indeed the degree-two product comparison at rational coefficients identifies the new cohomology with the two first-cohomology factors, and removing the diagonal leaves their symmetric square. We ask about the projected first étale edge class in $H^1(k,V_\ell)$ over a number field of definition containing $\mathbf Q(i)$. At bad primes we work on its **generic** Galois representation with its actual local action. We make no identification with Chow groups on a singular model.

**The localization of this class is zero at every finite place away from $\ell$, even after arbitrary finite extension.** At the potentially multiplicative places the entire rational local degree-one group is zero. At a place above $\ell$ the latter statement fails by a predictable amount. Even a vanishing localization at all other places is therefore not a test of the coefficient at its own prime.

## The two reasons for vanishing

At good places the [LXIV calculation](campaign64_strata_kummer.md#every-good-place-boundary-on-the-first-axis) gives zero projected inertia residue on $Z_a$. The local class is thus unramified. The unramified quotient is controlled by Frobenius coinvariants. For geometric Frobenius the untwisted symmetric square has eigenvalues of complex absolute value the residue cardinality, so twisting by two leaves absolute value the reciprocal of that cardinality. There is no eigenvalue one. This proves zero in the full group for the specified class. The group itself can be nonzero. The two other cycles $Z_b,Z_c$ detected by [the old graph differences](campaign63_strata_kummer.md#actual-independent-readings) are controls.

At the remaining places, above $2,5,41$, the valuation of $j$ is negative. Pass to a finite local extension $L$ splitting the Tate curve, which is enough since restriction followed by corestriction is multiplication by a nonzero integer. Put $W=T_\ell E\otimes\mathbf Q_\ell$. Then $V_\ell\simeq\mathrm{Sym}^2 W$ via the Weil pairing. We have
$$
     0\longrightarrow\mathbf Q_\ell(1)\longrightarrow W
                  \longrightarrow\mathbf Q_\ell\longrightarrow0 .
$$
The extension class is the Kummer class of the Tate parameter, nonzero by its positive valuation. This holds also when $\ell$ equals the residue characteristic. In particular
$$
      H^0(L,V_\ell)=0,\qquad
      H^0(L,V_\ell^\vee(1))=H^0(L,\operatorname{End}^0 W)=0 .
$$
For the first equality, quotient the symmetric square by its top Tate line $\mathbf Q_\ell(2)$. The extension of the trivial character by $\mathbf Q_\ell(1)$ in this quotient has twice the original nonzero class. The two Tate lines have no invariants. For the second, an endomorphism preserves the distinguished line, and its two scalar actions agree by nonsplitting. A remaining upper entry would be a map between unequal characters. Trace zero leaves nothing. Both vanishings descend to the original local field, and stay valid over every further finite extension.

For a finite local field $K_v$ use [Tate duality and the local Euler characteristic formula](https://warwick.ac.uk/fac/sci/maths/people/staff/david_loeffler/research/galcoho/galois_cohomology_7.pdf#page=3). Thus at the bad places
$$
         \dim H^1(K_v,V_\ell)
         =\begin{cases}
           0 & v\nmid\ell,\\
           3[K_v:\mathbf Q_\ell] & v\mid\ell .
          \end{cases}
$$
This strengthens the auxiliary conclusion from good reduction to every finite place. Neither an integral torsion group nor a vertical cycle modulo rational equivalence is evaluated by this calculation.

## What changes at the coefficient place

At all coefficient places $V_\ell$ is de Rham, with weights $-2,-1,0$ in the convention that the cyclotomic character has weight $-1$. There are no invariants. At a good place this follows from crystalline comparison and the same Frobenius weight computation after the residue-degree power, at a bad place from the extension. By the [Bloch–Kato dimension formula](https://math.stanford.edu/~conrad/BSDseminar/refs/BKintro.pdf#page=25),
$$
              \dim H^1_f(K_v,V_\ell)=2[K_v:\mathbf Q_\ell].
$$
The full group at a good coefficient place has dimension $3[K_v:\mathbf Q_\ell]+\dim H^0(K_v,\operatorname{End}^0 W)$ by the same Euler formula. No assertion about local extra endomorphisms is needed.

At the bad coefficient places the finite and de Rham conditions coincide for this representation. Indeed for any de Rham $D$, the discrepancy between $H^1_f$ and $H^1_e$ has dimension $\dim D_{\rm cris}(D)^{\varphi=1}$ by the [Bloch–Kato exact sequences](https://perso.ens-lyon.fr/laurent.berger/autrestextes/barcelone.pdf#page=15). Use duality of $e,g$ and of $f,f$ to compare $g$ and $f$ for $V_\ell$ by that same expression on its dual twist. After the splitting extension the crystalline part of the semistable module of $\operatorname{End}^0 W$ is the kernel of monodromy. In the Tate basis monodromy on $W$ has one nonzero upper entry, and on the endomorphism space acts by commutator. Its trace-free centralizer is the line of maps from the trivial quotient into $\mathbf Q_\ell(1)$, with Frobenius $1/\ell$ times the scalar Frobenius. It has no fixed vector, also before the extension. Hence $\dim H^1_g=\dim H^1_f$ there. This uses the standard semistable module of a Tate curve with nonzero valuation, independently of the unit part of the parameter.

The comparison has a particularly small control. Above 41 in $\mathbf Q(i)$ the coefficient 13 has an empty rational local group while coefficient 41 has full dimension three and finite dimension two. Above two the corresponding pair of dimensions for coefficient two is six and four. These are dimensions of possible observations. Computing the actual coefficient-place class of $Z_a$, or its global class, still requires a separate regulator argument. The real mixed form from the previous work already detects a class in its own receiver.
## The distance to the holomorphic periods can have no minimizer

Here is a different test, still at the original fixed point. Use the [exact period group](campaign64_strata_kummer.md#the-exact-real-line-in-the-integral-holomorphic-period-lattice) with
$$
     \rho=(32-i)/\sqrt{1025},\quad
     \rho A^2=U+iV,\quad L=|A|^2,\quad
     q=-2\rho I/U,\quad \theta=V/L .
$$
Normalize a complex reading $w$ by the two real coordinates $(2\Re(\rho w)/U,2\Im(\rho w)/L)$. Then the periods occupy **exactly**
$$
          (n,h\theta+s),\qquad n,h,s\in\mathbf Z,\quad h\equiv n\bmod 2 .
$$
Indeed $n=r-t$ and $h=r+t$ in the earlier integral basis. The normalized reading of $-mI$ is $(m q,0)$. We use Euclidean distance in these normalized coordinates.

Since $\theta$ is irrational, at any fixed $n$ the permitted second coordinates are dense in the line, by the density of the rotation by $2\theta$ modulo one. Zero is attained only for even $n$. Thus the infimal distance of $-mI$ to the period group is $\operatorname{dist}(m q,\mathbf Z)$. It is a minimum **exactly when a nearest integer is even**. Exact period membership still requires $m q\in2\mathbf Z$. In particular the unmultiplied cut has infimum $1-q$ with no closest period. At multiplier ten a closest period exists. These statements require neither a numerical lattice cutoff nor a decision of the irrationality of $q$.

Suppose the first coordinate is fixed at its nearest integer 1 for the original cut. Charge the absolute height $|h|$ of the second reading, with the integer offset $s$ free. For strict second-coordinate tolerance $\delta$ the exact price is the least positive odd $h$ with $\|h\theta\|_{\mathbf R/\mathbf Z}<\delta$. The [interval calculation](sixtyfive/strata.py) gives the following values. They are also prices for strict Euclidean tolerance $\sqrt{(1-q)^2+\delta^2}$, since every other first coordinate is already too far.

| $\delta$ | Least absolute height |
|---:|---:|
| $10^{-3}$ | 1,331 |
| $10^{-6}$ | 672,487 |
| $10^{-9}$ | 135,702,903 |
| $10^{-12}$ | 343,424,380,427 |
| $10^{-15}$ | 1,166,614,576,068,385 |
| $10^{-18}$ | 299,884,982,058,581,171 |
| $10^{-21}$ | 236,049,315,658,529,027,303 |

To verify a price, let $x=|\theta|$. Take consecutive fractions $a/b<x<c/d$ of determinant one, requiring each **odd** denominator endpoint to have absolute linear error greater than $\delta$. Any positive denominator below $b+d$ cannot lie strictly between these endpoints, by expanding the numerator-denominator pair in their unimodular basis. Outside, the two nonzero contributions to the linear error have the same sign. An odd denominator uses an odd denominator endpoint with nonzero coefficient. Thus no smaller odd denominator succeeds. The [ledger](../artifacts/campaign65/strata.json) lists both endpoints, followed by their mediant numerator and denominator, in every row. The latter is odd and strictly succeeds. For example $18/1261,1/70$ yield $19/1331$. The even denominator 70 would already succeed if the parity constraint from the first measurement were forgotten.

### Error bounds and the longer exclusion

Reuse the [24 certified panels](campaign64_strata_kummer.md#a-verified-rational-interval), including the exact polynomial approximations to $A$ and the earlier [ledger](../artifacts/campaign64/strata.json). Its maximum coefficient residual is at most $26442\cdot10^{-62}$ and the approximation norm is below 13. Hence the pointwise error is below $7.1\cdot10^{-57}$ by the same inverse-root inequality. This gives
$$
       |\Delta A|<5.7\cdot10^{-56},\qquad
       |\Delta J|<7.5\cdot10^{-55}.
$$
For the second bound use $4\cdot26.1$ times the pointwise error on the triangular integral. In fact $|A|\le8$ since $\Re P(u)\ge1$ throughout the old interval. The error in $\Re((32-i)A^2)$ is therefore below $33\cdot17\cdot5.7\cdot10^{-56}$. The denominator is above 800 in the earlier computation and the approximate quotient between zero and one. Allowing also the last truncation of the earlier approximation to 60 places gives
$$
 |q-0.953109166965307697263397410747331105753522438113730874990500|
                       <6\cdot10^{-56}.
$$
The ledger encloses the *entire* interval between adjacent fractions both for $q$ and for $q/2$. By their determinant, either test excludes all positive multipliers through
$$
                       3\,128\,417\,266\,732\,293\,191\,499\,806\,230 .
$$
This strengthens the old finite cutoff with no new conjecture about the real value of $q$.

To check the angle independently, write $A$ up to the common scaling as $A_0+iB_0$. The absolute ratio is
$$
      x=\frac{|64A_0B_0-A_0^2+B_0^2|}
                   {\sqrt{1025}(A_0^2+B_0^2)} .
$$
The checker uses the two exact integers from the dyadic panels for $A_0,B_0$ and floors $\sqrt{1025}$ to 65 decimals by integer square root. Replacing $A$ with its approximation of real part above two changes this ratio by less than $10^{-53}$. For example normalize each complex number by its magnitude, using a change bounded by twice the error divided by the smaller magnitude, and square the unit complex value. The root truncation contributes less than $10^{-64}$. All endpoint tests use an enclosing error $10^{-52}$, also after multiplication by the displayed integer denominators. In particular an exact real cut, its limiting best numerical match, and a nearest period at a given cost are genuinely different questions.
