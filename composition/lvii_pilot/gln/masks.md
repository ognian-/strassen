# Buying an exposure by modulus or by angle

[Physical experiments](turns.md) · [Gaussian relative phase](angles.md) · [Checks](masks.py) · [Data](../../../artifacts/campaign57_pilot/gln_masks.json)

Fix the three arithmetic high bits on $B=U_{24}/\{\pm1\}$. Here $U_M=(\mathbb Z/M)^\times$. The goal is to simulate the observed law conditionally on the address, either with the original criterion alone or with both criteria available. The only other input will be a larger residue address or a geometric angle. All probability statements in the finite part use uniform addresses.

## How large must the conductor be?

Take a multiple $M$ of 24. Insist on reflection invariance and allow arbitrary decoding from characters of order dividing $2^h$ at this modulus. The table gives the **smallest common modulus**. Individual conductor bounds with unrestricted least common multiple would be a different question.

| Observations required | Quadratic | Order dividing 4 | Order dividing 8 | Unrestricted |
|---|---:|---:|---:|---:|
| Original law only | 840 | 120 | 96 | 96 |
| Both laws, or all record labels | 9,240 | 240 | 240 | 192 |

**Reason.** Write $M=2^a u$ with $u$ odd. In the mirror quotient take the unique representative $1\bmod4$. The group is a cyclic $2$-group of order $2^{a-2}$ times $U_u$. Indeed $5$ has order $2^{a-2}$ modulo $2^a$ by successive squaring. For an odd prime power the 2-part of the units is cyclic of order $2^{v_2(p-1)}$ by reduction to the field, since the kernel has odd size. The allowed observations quotient by $2^h$ powers. The number of distinct equally weighted labels **over each given mirror address** is $2^{D_h}$, where
\[
  D_h=\min(a-2,h)-1+
     \sum_{\substack{p\mid M\\p>3}}\min(v_2(p-1),h).
\]
The two bits of $B$ have already been paid for. With unrestricted observations the odd part multiplies the number of labels by an odd integer. It cannot change the necessary divisibility.

The original address has at most two ones. Some address has two, requiring four equally likely results there. Two fair coins suffice throughout by using the two coins and their parity as masks. In the transported observation one address has three ones, forcing eight equally likely results there. Three fair coins suffice for the whole coupling. Thus $D_h\ge2$ or $3$, respectively. At any given modulus assign the labels in each fibre evenly. The checks scan every smaller positive multiple of 24, and check the realizing maps both by the formula and by direct powers. For the unrestricted column it suffices to truncate at $h=4$ since the desired capacity is at most three.

Explicit maps help distinguish the costs.

* At 96 or 192 take the index of the representative among the successive powers of 5 modulo 32 or 64. Its parity is part of the old address. The remaining binary digits yield two or three masks.
* At 120 take the two bits of the exponent of 2 modulo 5. At 240 add the second bit of the power of 5 modulo 16. These are functions of fourth roots.
* At 840 take the signs given by being a square modulo 5 and 7. At 9,240 add 11. Use the representative normalized above, so these are **even** quadratic characters. The Chinese remainder theorem proves the required independence from $B$.

The two-coin construction gives a useful failure. Using the three masks $u,v,u+v$ simulates the original law exactly. With a fair pair it **also** produces the original output law after transport. Every proper mask projection works, yet the obstruction one wished to measure has disappeared. Conversely a faithful choice of three independent masks does not imply they are three quadratic characters. The modulus 192 demonstrates that distinction.

## Angular alternative and sharp bandwidth

Use a uniform angle $x$ in turns and take $y=2\|x\|_{\mathbb R/\mathbb Z}$, uniform on $[0,1]$. Each mask must be the sign of a real even trigonometric polynomial in $x$, independent of the address. Any convention at its finitely many zeros works. To simulate both laws, **degree three is necessary and sufficient** for the largest of the three degrees. Indeed each test is a polynomial in $\cos(\pi y)$, with at most its degree many internal cuts. Eight output words require at least seven cuts. The following three sets of cuts, in eighths of the interval, attain that bound,
\[
                     \{2,5,7\},\quad\{1,3,6\},\quad\{4\}.
\]
For a set $C$ use $\prod_{j\in C}(\cos(2\pi x)-\cos(\pi j/8))$, setting a bit at negative sign. In order this visits $000,010,110,100,101,001,011,111$.

If every test must be a **single** cosine $\cos(2\pi k x)$, the least maximum frequency is four. In fact for any number of masks these signs are independent exactly when the frequencies have different 2-adic valuations. In a nonempty subproduct translate $x$ by $2^{-a-1}$, with $a$ the least valuation present. The unique lowest sign changes and the others stay fixed. All nonconstant sign moments therefore vanish. For the converse, write two frequencies as $gu,gv$ with $(u,v)=1$. The correlation of their signs is
\[
 \begin{cases}
 0&uv\ \text{even},\\
 (-1)^{(uv-1)/2}/(uv)&uv\ \text{odd}.
 \end{cases}
\]
To see this, integrate to find the odd cosine coefficients $4(-1)^{(j-1)/2}/(\pi j)$ of the square wave, with all even ones zero. In the inner product only $j=v\ell,k=u\ell$ occur. For $u,v$ odd the sign is independent of odd $\ell$. Normalization follows by the same calculation at $u=v=1$. Thus the single-frequency optimum for $r$ independent exposures is $2^{r-1}$. These prices use signs with no phase shift. Arbitrary threshold tests on an already available real angle are a different cost model.

## Why split Gaussian primes give this joint law

Let $p$ split in $\mathbb Q(i)$. Take the address of $p$ on $B$ and the angle from $e^{2\pi i x}=\Xi_2(\mathfrak p)$ for either prime above $p$. Reflection-invariant tests agree on the two choices. **Under the [prime-sum clause](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/Statement/HeckeRiemannHypothesis.lean#L5-L32)** the limiting joint law is uniform on the four addresses times uniform folded angle. The argument also works for the larger mirror moduli. An angular theorem alone would leave correlations with the addresses undecided.

Take an even residue character $\eta$ modulo $M$ and the ideal character
\[
              (\eta\circ N)\,\Xi_{2m} .
\]
Use modulus $(M)$ and the complex embedding consistent with the angle. At infinity take exponent $8m$ and radial exponent zero. For generators congruent to 1 the norm character is trivial. For $m\ne0$, conjugate prime ideals at a split prime away from $M$ have the same norm and different character values by [the infinite-order test](global_twists.md). For $m=0$ and $\eta$ nonprincipal, the positive generators $1+kM$ first force any possible norm exponent to vanish. Choose a residue where $\eta$ is nontrivial, replace it by its negative if necessary to make it 1 modulo 4, and use [Dirichlet's theorem](https://ocw.mit.edu/courses/18-785-number-theory-i-fall-2021/mit18_785f21_lec18.pdf#page=7). A prime in that class splits and rules out the trivial power. Thus each nonconstant joint mode qualifies.

Inert prime ideals up to norm $X$ contribute at most $O(\sqrt X)$ terms. The ramified and omitted primes cost $O_M(1)$. For clarity the denominator also has the required order. Apply the same clause over $\mathbb Q$ to the nontrivial character modulo 4 with the odd archimedean sign (a negative generator acquires that sign). This gives $2\pi_{\rm split}(X)=\pi(X)+O_\epsilon(X^{1/2+\epsilon})$. The elementary lower bound $\pi(X)\gg X/\log X$ follows by bounding $\binom{2n}{n}$ between $4^n/(2n+1)$ and $(2n)^{\pi(2n)}$ using the carry count. Divide the mode estimates by the number of split prime ideals. Trigonometric approximation now proves the claim for continuous tests and intervals with negligible boundaries. There is no claimed square-root error for the discontinuous mask law. That would need estimates uniform in the harmonics used in approximation.

### Check at one million

Use the single frequencies $1,2,4$. For $p=a^2+b^2$ with $a>b>0$, the signs are the real-part signs of $(a+ib)^8,(a+ib)^{16},(a+ib)^{32}$. This tests them with integers. None has real part zero by infinite order. Over all **39,175** split primes through a million, the 32 address–mask counts range from 1,180 to 1,255. In binary cell order the two simulated histograms are

| $t$ | 000 | 001 | 010 | 011 | 100 | 101 | 110 | 111 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 17083 | 4873 | 4927 | 2461 | 4906 | 2465 | 2460 | 0 |
| 1 | 15891 | 6065 | 6159 | 1229 | 6116 | 1255 | 1212 | 1248 |

The deliberately coupled frequencies 1 and 3 give sign correlation $-12991/39175$, against a prediction of $-1/3$. These are finite populations. The angular construction needs a new geometric observation, and so is fully consistent with the larger minimum moduli for residue-only measurements.
