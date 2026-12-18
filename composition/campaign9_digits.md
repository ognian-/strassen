# Campaign IX proposal · Primes under digit changes

**18 December 2026** · [Campaign VIII](campaign8.md#6-next-experiments) · [Pilot](digit_pilot.py) · [Results](../artifacts/campaign9/digit_pilot.json) · [Checks](../test_digit_pilot.py)

**Add a bounded sixth line to IX.** Study which *certified* prime and composite configurations persist when the same integers are written in different bases. The pilot finds a specific benefit of retaining the signs of Walsh coefficients. It also shows how much apparent structure a small sieve already explains. There is no evidence here for replacing a primality test.

## What the archive already did

The source is [`poly_complex` at the comparison revision][pc]. The four original Wave 26 reports in a separate `poly-assist` checkout were unavailable. Its [ingestion record][wave] reports that digit-local cones and carries lost their apparent separation after sieve matching, even though carry cascades and the structure of composite neighbourhoods remained useful. Treat this as a historical report. This pilot uses its own control below.

* [Theory 189][t189] proves the fixed-observer obstruction. For a suffix in each of finitely many fixed bases and finitely many residue tests, put all the suffix powers and moduli into an LCM $L$. A prime $p$ and the composite $p(1+L)$ have identical observations. A Walsh transform of those observations preserves the collision. Growing windows, certificates and distributional questions remain open under [its reopening rule][reopen].
* The [append and substitution code][shift] follows $N=bn+d$ in bases 2, 8, 10 and 12. Appending 1 exposes $N-1=bn$ and appending $b-1$ exposes $N+1=b(n+1)$. In binary both apply to 1, and the archive stores the first branch. It also follows a decimal right-truncatable tree through six digits, trying endings 1, 3, 7 and 9. There are 70 prime nodes including the roots, 66 prime edges and 166 rejected children. The [294001 example][star] pairs a prime certificate with a complete cover of its 53 allowed substitutions by composite witnesses.
* [Theory 191][t191] retains the location of the first binomial defect. [Theory 197][t197] refines a carry count by weighting the positions of carries in **prime** base $p$. That base has an arithmetic role distinct from the chosen display radix.
* [Theory 234][t234] already uses a Walsh generator on the Boolean cube, together with conditional expectation and discarded information. [Theory 235][t235] tracks positions, carries, modular power cycles, directed append maps and cross-base comparison. Its phase Fourier transform acts on exponent cycles. Here the transform acts on independent digit choices. [Theory 246][t246] asks a different question about digit frequencies in concatenated polynomial values at primes. Its uniform estimate is conditional.

The pilot rechecked the 36 [fixed-observer collisions][blind], the identities and prime labels in 3,168 [append rows][rows], all 232 [tree edges][tree] and all 53 decimal mutations including their least divisors. These are independent small-integer checks. They do not reconstruct the missing Wave 26 runs or audit every recursive proof.

Digit sensitivity has an established mathematical context. [Tao](https://arxiv.org/abs/0802.3361) proves a positive-proportion result for primes isolated under single-digit changes in a fixed base. [Bourgain](https://arxiv.org/abs/1307.0398) studies counting primes with specified binary positions. The proposed experiment concerns finite configurations, equivalent descriptions and verification work.

## One prime, six geometries

Keep the ordinary numeral length fixed and forbid a leading zero. For two positions pick one alternative symbol at each. Write the primality indicators of the four corners in order $00,10,01,11$. The unnormalized mixed Walsh coefficient is

$$
f_{00}-f_{10}-f_{01}+f_{11}.
$$

With a prime at $00$ this equals 2 exactly when both single changes give composites and the double change gives a prime. Each pair of actual substitutions defines a Boolean square, including in base 10 or 12. No padding or invalid digit codes are needed.

| Base | Single changes to 294001 | Survive primes through 31 | Prime neighbours | Squares with coefficient 2 |
|---:|---:|---:|---:|---:|
| 2 | 18 | 3 | 0 | 28 |
| 4 | 29 | 6 | 1 | 48 |
| 8 | 48 | 9 | 2 | 115 |
| 10 | 53 | 13 | 0 | 196 |
| 12 | 65 | 24 | 9 | 228 |
| 16 | 74 | 12 | 2 | 249 |

The decimal square $294001,294003,294011,294013$ has labels $(1,0,0,1)$. So does the binary square $294001,294005,294009,294013$. The same two primes differ by 12. The two changed bits are 2 and 3, counting from zero. They occupy **one** base-4 digit, two octal digits and one hexadecimal digit. In base 12 the difference is one increment of the second digit. A diagonal becomes an edge while both endpoint labels stay fixed.

**Why keep the signs?** These two deliberately selected decimal squares in the same 4,096-number block change the units from 1 to 7 and the tens from 0 to 3. All eight numbers survive trial division through 97.

| Corners | Least divisors of composites, primes marked P | Walsh vector |
|---|---|---|
| 262901, 262907, 262931, 262937 | P, 283, 241, P | $(2,0,0,2)$ |
| 264001, 264007, 264031, 264037 | 227, P, P, 229 | $(2,0,0,-2)$ |

Every one-digit marginal agrees, as does every squared coefficient. Only the signed mixed term tells which diagonal contains the primes in these coordinates. Swapping the two choices on one axis flips its sign, so an address and orientation must accompany the coefficient. This is a counterexample to reconstructing a labelled square from power alone. The transform used the answers. Prediction must be tested separately.

## One transform for four radices

The second experiment uses only **suffix** changes. Fix the high prefix of each aligned 4,096-number block. Let $f(x)$ indicate primality on its 12 low bits. In base $b=2^k$ for $k=1,2,3,4$ the same bits form $d=12/k$ digits. For a Walsh mask $S$, let $w_k(S)$ count digit groups touched by the mask.

Replacing one digit by any different symbol sums a character over that digit except at its current value. The multiplier is $b-1$ for an untouched group and $-1$ otherwise, since a nonconstant character sums to zero. The adjacency eigenvalue is therefore $d(b-1)-b w_k(S)$. The unordered prime-pair count is

$$
E_b=\frac{1}{2\cdot4096}\sum_S
  \left[d(b-1)-b\,w_k(S)\right]\widehat f(S)^2.
$$

One [integer Walsh transform](parsimony.py) per block supplies all four counts. Directly grouping primes by all digits except one gives the same answer in all 768 block/base cases. This demonstrates reuse. Direct grouping may still cost less.

**Control.** In each block randomly assign its observed $m$ prime labels to the $n$ survivors of division by all primes through $q$, uniformly without replacement. This matches block density and the exact survivor graph. Individual residue vectors are not matched. With $e$ survivor edges, $h=\sum_v\binom{\deg(v)}2$ pairs sharing a vertex and $a_j=\binom mj/\binom nj$, the conditional mean and variance are

$$
\mu=e a_2,\qquad
V=\mu+2h a_3+2\left(\binom e2-h\right)a_4-\mu^2.
$$

Sum the moments across independent blocks. The last columns give $(E-\sum\mu)/\sqrt{\sum V}$. The first two screens were the initial comparison. The stronger screens were added after seeing a remaining deficit. All four bases reuse labels, and these statistics are descriptive.

| Interval | Base | Pairs | Odd only | Through 31 | Through 97 | Through 251 |
|---|---:|---:|---:|---:|---:|---:|
| $[2^{18},2^{19})$ | 2 | 11,494 | −53.28 | −1.16 | −0.67 | −0.39 |
| | 4 | 19,391 | −44.39 | −0.90 | +0.11 | −0.04 |
| | 8 | 32,123 | −35.92 | −1.32 | +0.20 | +0.55 |
| | 16 | 52,467 | −30.22 | −2.45 | −0.51 | +0.01 |
| $[2^{19},2^{20})$ | 2 | 20,636 | −70.62 | −1.41 | −0.84 | −0.07 |
| | 4 | 34,912 | −58.26 | −0.25 | +0.52 | +1.70 |
| | 8 | 57,542 | −48.13 | −2.33 | −1.01 | +0.46 |
| | 16 | 94,208 | −39.90 | −2.71 | −0.81 | +0.32 |

At 97 the largest absolute deviation is 1.01 standard deviations. An arithmetic reason to expect sensitivity to the screen is that every one-digit gap has the form $a\,2^{ki}$ with $0<|a|<b\le16$. For any prime $q>15$ the endpoints occupy different residues. Divisibility events for the two endpoints therefore cannot be independent under a common random translation modulo $q$. The data give little reason to use raw edge counts as a prime score.

## Suggested IX experiment

1. **Retain the six bases.** Record integer endpoints, ordered axes, actual substitutions, carry traces on re-encoding and exact labels. Distinguish the full numeral from the fixed-prefix experiment. For dyadic blocks group the same Walsh coefficients by the *set* of touched digits. For decimal and duodecimal use legal two-choice faces and direct counts. Test which labelled squares become edges or longer paths in another chart. Check explicitly that changing a digit order changes only the predicted signs.
2. **Freeze a prospective test.** Reserve $[2^{20},2^{21})$ and $[2^{21},2^{22})$ for new centre primes. Supply centre primality equally to every method. Score decimal isolation using only divisibility masks through 31, then repeat at 97. Compare the number of unblocked neighbours alone, counts per position, signed two-position interactions of the *screen*, their squares and direct counts of the same configurations. Keep all charts of a centre together. Exclude overlapping test labels from training, including neighbours outside a centre interval.
3. **Charge the verification work.** At equal budgets compare fully certified isolated centres and the cost of completing or rejecting a neighbourhood. Require a verified prime at the centre, a proper divisor at every rejected neighbour and independent checks of any prime neighbour. Include chart conversion, feature construction and shared certificate lookups. Keep the existing [prime-yield and scheduling controls](campaign8.md#5-execution-on-new-inputs) separate.
4. **Stop rule.** Advance prediction only if a frozen method improves on the strongest direct control on both fresh intervals after costs. Otherwise retain the signed counterexamples, cross-base geometry and any verified proof reuse. A transform of known prime labels is an analysis tool throughout.

### Reproduce

~~~sh
python -B -m composition.digit_pilot > /tmp/ix-digits.json
diff -q artifacts/campaign9/digit_pilot.json /tmp/ix-digits.json
python -B -m unittest -v test_digit_pilot
~~~

Add `--archive "$HOME/poly_complex/poly_complex"` to the first command for the four optional source checks. Their counts go to standard error. The pilot itself requires only this repository and Python 3.11 or later.

[pc]: https://github.com/ognian-/poly_complex/tree/b0b5416e2567c51dce4047d60ee34fdc2055e96f
[wave]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory189-wave26-ingestion.json
[t189]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory189.md
[reopen]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory189-wave26-reopening-rule.md
[shift]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory189_shifted_certificates.py
[star]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory189-digitally-delicate-factor-cover.json
[blind]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory189-finite-observer-blindness.json
[rows]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory189-digit-shift-factorization.json
[tree]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory189-certificate-truncatable-tree.json
[t191]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory191.md
[t197]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory197-weighted-carry-theorem.md
[t234]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory234_markov.py#L123
[t235]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory235-plan.md
[t246]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory246-prime-transfer.md
