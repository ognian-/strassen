# A delay equation for the price of first returns

[Finite theorem and first three exact covers](adaptive.md) · [Global question](langlands.md) · [Positive lifts](nested.md)

The [cover theorem](adaptive.md) turns a question about how large a local twist needs to be into an extremal problem about first returns. Here the number $r$ of slots grows too. In this regime the leading price comes from compulsory first-return layers. The transition between few and many slots involves **Buchstab's function**.

Use $M_r(N)=1+\max\{K:B_r(K)\le N\}$ for the worst minimum effective order after seeing the unmarked list. The result below is a deduction for this model using classical estimates for rough numbers. The [distribution estimate](https://arxiv.org/pdf/2306.03347#page=2) and the [prime number theorem](https://math.mit.edu/classes/18.785/2021fa/LectureNotes16.pdf#page=4) are analytic inputs.

## Result

Let $\omega$ be Buchstab's function, given on $1\le u\le2$ by $\omega(u)=1/u$ and beyond two by $(u\omega(u))'=\omega(u-1)$. For **any** integer slot counts $r=r(N)\to\infty$ as $N\to\infty$, let $v=\max(1,\log N/(2\log r))$. Then
\[
             M_r(N)\sim
             \left(r^2+\frac{2 N\log r}{\omega(v)}\right)^{1/2}.
\]
In particular

* if $\log r=o(\log N)$ and $r\to\infty$, the equivalent is $\sqrt{2 e^\gamma N\log r}$,
* if $\log r/\log N\to\alpha\in(0,1/2)$, it is $\sqrt{2\alpha N\log N/\omega(1/(2\alpha))}$,
* for all $r\ge N^{1/4}$, it is $\sqrt{r^2+N\log N}$.

Here $\gamma$ is Euler's constant. The last statement concerns the leading relative asymptotic only. It gives no precision about the additive distance to the next admissible order when the $r^2$ term dominates.

## First-return layers which every design has to keep

Let $T_r(x)$ be the sum of $\varphi(n)$ for $n\le x$ having no prime divisor at most $r$, including one. Put $H=\lfloor\sqrt r\rfloor+1$. Then
\[
      T_r(K)\ \le\ B_r(K)\ \le\
              T_r(K)+\Phi(\lfloor K/H\rfloor)
\]
where $\Phi$ is the summatory totient. Every such integer is compulsory since no permitted multiplier other than one divides it. Conversely take those integers and the complete prefix up to $\lfloor K/H\rfloor$. For a demand $m$, divide out all prime factors at most $r$ with their multiplicities if their product is at most $r$. Otherwise a divisor between $H$ and $r$ exists. Either one of the small primes is already there, or multiply factors at most $\lfloor\sqrt r\rfloor$ until first crossing $\sqrt r$. Dividing by this divisor reaches the retained prefix. This also proves the two-sided inequality for $r=1$, when the second case is empty.

For comparison, taking $K\to\infty$ first gives
\[
 c_r=\frac{3}{\pi^2}\prod_{p\le r}\frac p{p+1}+O(1/r)
      \sim\frac{e^{-\gamma}}{2\log r}.
\]
The last step uses [Mertens' product theorem](https://web.math.princeton.edu/~gyujino/Selbergsieve.pdf#page=7) and the Euler product for $\zeta(2)$. It does not justify interchanging the limits. The joint estimate needs the distribution on the changing scale.

## Uniform comparison with rough numbers

Write $Q_r(x)$ for the count underlying $T_r(x)$. For $x\ge r\to\infty$ we have, uniformly,
\[
 Q_r(x)=\frac{x\omega(\log x/\log r)-r}{\log r}+o(x/\log r).
\]
For $x\ge r^2$ use [Fan, equation (1.3)](https://arxiv.org/pdf/2306.03347#page=2), where the subtracted term is absorbed in the error. For $r\le x\le r^2$ the count is exactly $1+\pi(x)-\pi(r)$, so the prime number theorem gives the same formula using $\omega(u)=1/u$. The function on $[1,\infty)$ is bounded between $1/2$ and $1$, with a uniform Lipschitz bound by the displayed delay equation. Its limit is $e^{-\gamma}$ as recalled on the same page.

Partial summation now gives
\[
 \sum_{\substack{n\le K\\ n\ \mathrm{counted\ by}\ Q_r}}n
 =\frac{K^2\omega(\log K/\log r)-r^2}{2\log r}
            +o(K^2/\log r).
\]
For instance, in the integration of $x\omega(\log x/\log r)$ from $r$ to $K$ one may replace the function by its value at $K$ at a cost $O(K^2/\log r)$ before the outer division. In the lower endpoint term use
$r^2|\omega(\log K/\log r)-1|=O(K^2/\log r)$, by the Lipschitz bound and boundedness of $(r/K)^2\log(K/r)$. The contribution from the integer one is harmless.

The replacement of $n$ by $\varphi(n)$ loses at most
\[
  \sum_{p>r}\frac1p\sum_{n\le K,\ p\mid n} n
         \ \le\ K^2 \sum_{p>r}\frac1{p^2}=O(K^2/r).
\]
The covering error is also $O(K^2/r)$. Consequently the same main term and error hold for $B_r(K)$.

## Inverting the price

Call the proposed equivalent $D$. Suppose first $r^2=O(N\log r)$. Then $D\asymp\sqrt{N\log r}$. At $K=\lfloor(1\pm\epsilon)D\rfloor\ge r$, with fixed $0<\epsilon<1$, the argument of $\omega$ differs from $v$ by $o(1)$. Also $r^2(\omega(v)-1)=o(N\log r)$. To see this, on any subsequence where $r^2/(N\log r)$ is bounded away from zero one has $v\to1$, and on the rest the factor $r^2$ is negligible. Hence $D^2\omega(v)-r^2=2N\log r+o(N\log r)$. The two comparison points strictly bracket the threshold for large $N$. A lower point below $r$ works automatically since $B_r(r)=1$.

If $r^2/(N\log r)\to\infty$, then $D\sim r$ and $B_r(\lfloor(1+\epsilon)r\rfloor)\gg_\epsilon r^2/\log r\gg N$ by the same uniform comparison. This and $B_r(r)=1$ suffice. These cases cover all sequences by subsequences. For $r\ge N^{1/4}$ the argument $v$ lies in $[1,2]$. If $r>\sqrt N$ and $r^2$ does not dominate $N\log r$, then $2\log r\sim\log N$, giving the last stated equivalent as well.

The delay enters through a counting function. The chain of mathematical implications is from simultaneous failures of ordered measurements to a divisor-closed cover, from the cover to forced polygon layers, and from those layers to the delay equation.

## What range the tensor argument can use

An instance of [one selected conjugate versus the pooled rivals](one_variable.md) has $r=1$ regardless of the number of conjugates. For a product of $r$ lists each with a nonempty marked part and a nonempty unmarked part, $N$ counts roots with multiplicity. Hence $N\ge2^r$. For growing $r$ in this product model we only reach $\log r=o(\log N)$. The first regime gives an upper bound $(1+o(1))\sqrt{2e^\gamma N\log r}$ for the adaptive effective order. The other regimes, and the general sharpness, are for freely grouped lists. Sharpness with the product constraint would need a separate construction. Neither the order nor the number of local readings prices the conductor of a global character.
