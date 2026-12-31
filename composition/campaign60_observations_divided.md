# LX · One order certifies both the interpolation price and the obstruction

[Four physical rings](campaign60_observations_digits.md#why-higher-precision-can-merge-two-different-tests) · [Prediction and revision](sixty/observations.md#extending-the-cluster-charge-past-two-levels) · [Checker](sixty/observations_divided.py) · [Price bounds, witnesses and mixed examples](../artifacts/campaign60/observations_divided.json)

Which node really has to be read more accurately? On the physical request $\{1,2,3,4,11\}$ on cuts $(1,0,2,0)$ and $(2,0,2,0)$, moving from four to five digits of precision erases the difference. Upgrade **only sites 1 and 11**. That is already enough. No set missing either site has this effect, even if the marked site 2 itself is upgraded. The pair is an exact joint requirement, although the two selected sites both prescribe value zero. The [replay](../test_composition60_observations_late.py) tests all 32 upgrade masks on both cuts. Here is how to recover such distinctions for arbitrary depths, using both a valuation computation and an explicit divided difference.

## The prefix criterion with individual budgets

Take distinct integer nodes $x$, integer values $y_x$, and positive precisions $n_x$. Require an integer-coefficient polynomial satisfying $P(x)\equiv y_x\bmod 5^{n_x}$ for every node. Let $v$ be valuation at five and $v(0)=+\infty$. For a subset $A$ put
$$
 b_A(x)=\sum_{u\in A,\ u\ne x}v(x-u),\qquad
 m_A=\max_{x\in A}\{b_A(x)-n_x\}.
$$
Given the prefix $B$ already selected, choose a remaining $x$ minimizing $b_B(x)-n_x$, breaking ties arbitrarily. This is the Newton ordering from the [uniform ring test](campaign59_renewals.md#a-third-physical-ring-and-the-north-request) with a different criterion when site budgets differ.

**Test each nonempty prefix $A$ of this single order** for the inequality
$$
  v\left(\sum_{x\in A}\frac{y_x}{\prod_{u\in A,\ u\ne x}(x-u)}\right)
           \ \ge -\max(0,m_A).
$$
All pass if and only if a polynomial exists. In particular every other subset then passes too. This argument uses only the valuation and interpolation rules, so it works with any prime in place of five.

### Why just these prefixes suffice

Necessity for any subset follows by replacing $y_x$ by the polynomial values. Their divided difference is integral, by division by the monic node polynomial. The replacements change the sum by an amount of valuation at least $-m_A$.

Write $x_i$ for the ordered nodes, $A_i$ for the first $i$, $F_i(T)=\prod_{x\in A_{i-1}}(T-x)$ and $\lambda_i=b_{A_{i-1}}(x_i)-n_{x_i}$. These minima are nondecreasing. By construction
$$
      v(F_i(x))-n_x\ge\lambda_i
$$
at every node, with equality at $x_i$.

On $A_i$, $m_{A_i}$ is exactly $\lambda_i$. To see why an earlier point cannot give more, suppose some $z\in A_i$ did. The monic polynomial $\prod_{x\in A_i,\ x\ne z}(T-x)$ would have adjusted valuation $v(P(x))-n_x>\lambda_i$ throughout $A_i$. Expand it in $F_1,\ldots,F_i$. Testing in order forces the coefficient on $F_j$ to have valuation strictly above $\lambda_i-\lambda_j$. Indeed this holds first at $x_1$. Each term already treated then has adjusted valuation strictly above $\lambda_i$ at every node. At $x_j$ all later terms vanish, proving the next assertion by subtraction. This contradicts the last coefficient being one.

Interpolate the target values exactly over the rationals. The coefficient on $F_i$ is the divided difference of $A_i$. If it is nonintegral at five, the test shows $\lambda_i>0$ and its valuation is at least $-\lambda_i$. Thus its contribution vanishes at every required precision and we can drop that entire term. Replace all coefficients integral at five by their ordinary integer residues at the largest requested precision. The resulting polynomial works simultaneously.

The checker evaluates every prefix and every nonempty subset of six nodes on two price vectors with 64 target vectors apiece. It constructs and evaluates the actual polynomial on each passing job. Eight pass in each of these two synthetic controls, with different sets of permitted targets. Site-specific precision is an added contract. The original north game charges equal precision.

## A matching price for one marked reading

Fix an additional node $t$. All nodes $z$ of the old set $Z$ require zero modulo $5^{n_z}$. How small can $v(P(t))$ be? Call this integer $\rho$. The zero polynomial does not minimize, since a constant of sufficiently high finite valuation works. The all-precision analogue of the [two-level cluster rule](campaign60_observations_digits.md#why-higher-precision-can-merge-two-different-tests) has both a buying formula and a certifying formula.

Take the same greedy order on **the zero nodes alone**. For $A\subseteq Z$ let
$$
 \begin{aligned}
   U(A)&= b_A(t)+\max\big(\{0\}\cup\{n_z-b_A(z)\mid z\notin A,\ z\in Z\}\big),\\
   L(A)&= b_A(t)-\max\big(\{0\}\cup\{b_{A\cup\{t\}}(z)-n_z\mid z\in A\}\big).
 \end{aligned}
$$
Then
$$
        \boxed{\rho=\min_A U(A)=\max_A L(A)}
$$
and for **both** extrema we can take just the prefixes of this one order, including the empty prefix. There is no need to change the order for different marked points outside $Z$.

Indeed $U(A)$ is the cost of the product of the linear factors on $A$ multiplied by the power of five needed on all other zeros. For $L(A)$ take the divided difference of a valid polynomial on $A\cup\{t\}$. The term at $t$ must have valuation at least the minimum of zero and the lower bounds on the remaining terms, giving $v(P(t))\ge L(A)$.

Write $r$ for the least prefix $U$. If $r=0$ the empty lower certificate works. Otherwise let $A_k$ be the first prefix with $b_{A_k}(t)\ge r$. It exists since the full product is an upper bound. Set $h_j=b_{A_j}(t)$, $\delta_j=v(t-x_j)$, for the zero nodes $x_j$. For $1\le j\le k$ we have $h_{j-1}<r$ and the prefix price $h_{j-1}+\max(0,-\lambda_j)\ge r$. Thus $\lambda_j\le h_{j-1}-r$.

For any $z\in A_k$ choose the **last** index $j\le k$ with $v(z-x_j)>v(z-t)$, allowing $x_j=z$. It exists, $z\in A_j$ and $\delta_j=v(z-t)$. For every later $\ell\le k$ we have $v(z-x_\ell)\le\delta_\ell$ by the ultrametric inequality. Applying the prefix maximum already proved at $j$,
$$
  b_{A_k\cup\{t\}}(z)-n_z
     \le \lambda_j+\delta_j+\sum_{\ell=j+1}^{k}\delta_\ell
     \le h_k-r.
$$
This is true of every zero in the prefix. Therefore $L(A_k)\ge r$, as required. If the desired output at $t$ is $5^d$ at precision greater than $d$, the sharp test is $d\ge\rho$. Multiply an attaining product by an additional power of five and by an integer correcting its unit.

### What changes physically?

On the first cut at sites $1,2,3,4,11$ the nodes are $96,101,106,116,246$. Write $t=101$. The four zero nodes each cost one in the valuation at $t$. The denominator on the full five-point set has valuation five at 96 and 246, and four at the other three. Only the full zero set can prove $\rho>3$, because any proper subset has $b_A(t)\le3$. It proves $\rho=4$ exactly when **both** sites 1 and 11 have precision five. On the other cut 96 becomes 136. All five denominator valuations are four. The same full lower certificate already gives four with no upgrades.

In the opposite direction the marked value need not behave like an independent price once a second value is changed. Keep the second cut and common precision four. Allow site 1 to prescribe 500 instead of zero, and site 2 to prescribe 125 or zero. Either single nonzero prescription fails. The two together work, for example by
$$
       2(T-106)(T-116)(T-246).
$$
The individual obstructions cancel in the divided difference. This is an intervention on the targets, keeping the real nodes. It is not a new permitted request in the original four-ring tariff.

The min-max check compares **every** subset with the two prefix optima on all 30 distinct marked-site charts of the real panel at precisions 4, 5 and 6. It returns $d=\rho$ and $d=\rho-1$ to the previous solver. Two extra mixed-precision controls give prices 5 and 9 with upper and lower prefix lengths $(1,2)$ and $(3,4)$. The orders, both prices, actual mixed permissions and signed coefficients on the physical test are in the archive. The next comparison is an installation question. A single order works for every additional marked point, yet the cheapest products can come from different prefixes. If sites can be bought once and shared, determine the cost of one common purchase when all those points may be requested after the purchase.
