# Can we remove a proof step from the whole argument?

[Five uses in the number-field proof](README.md) · [Graph semantics](../paths.md) · [Exact changes to the terms](joint.py) · [Path counting](contexts.py)

Knowing that a theorem sits on a path to many results gives little information about the effect of replacing it. An alternative may add more auxiliary declarations than it removes. Two uses may share nearly all their work. A result can reach a helper along a second path, for instance through a proof about a *single* conjugate after the tensor-product proof has been changed. The relevant unit for inclusion–exclusion is a set of declarations. Path counts would count a highly reused declaration repeatedly.

This note gives an exact method for relating the original and modified selections to a larger fixed graph. The [checkpoint](../verification.md#additional-applications-and-unfinished-checks) includes two individual applications. The five-root comparison stopped during selection. The formulas and small control tests below do not require a completed joint export.

## Interface

We work with named constants and references in elaborated expressions. Choose a set $F$ of $m$ theorem bodies which may change. Leave each type unchanged. Each replacement is to be used with the same shared objects. Private additions are counted as fresh even if they would have the same printed name as some object elsewhere in the source tree. We track three relations independently.

* Follow references in the value, including any types **inside** that value.
* Follow references in either the value or the declaration type.
* Additionally close under mutual inductive records and the quotient primitives, as when selecting declarations for the independent checker.

The third rule makes it possible to measure the cost of checking a whole set of declarations. It includes companions such as a constructor even when there is no term path to it. None of the three relations measures mathematical necessity, number of tactics, run time or difficulty. Names have unit weight in these calculations.

## A sufficient statistic for all the choices

Starting from each public root, walk along the original graph until reaching a member of $F$. Include that member and stop there. For each vertex $x$, let $B(x)$ be the set of starts that reach it this way. The starts can also represent batches of roots.

Start again at each $i\in F$, and now allow that one vertex to send its outgoing edges. Stop on reaching any member of $F$ thereafter. Record at every $x$ the set $O(x)$ of starts $i$ reaching $x$ from the original version, and $N(x)$ for the new version. Include a length-zero path. A name with no occurrence in one calculation has an empty set for that calculation. The sets $N$ only require the new closure of the members of $F$. The rest of the full export does not have to be walked again.

**Claim.** For a choice $S\subseteq F$ of new bodies, put
\[
  I_S(x)=(O(x)\setminus S)\cup(N(x)\cap S).
\]
Solve just $m$ simultaneous equations for sets of external roots
\[
  Y_i=B(i)\cup\bigcup_{j\in I_S(i)}Y_j,\qquad i\in F.
\]
Use the **least** solution. Then the starts reaching $x$ in the changed graph are exactly
\[
  Y(x)=B(x)\cup\bigcup_{i\in I_S(x)}Y_i.
\]

**Proof.** Break a path at successive visits to $F$. Before its first visit it is independent of every choice. Each later segment uses exactly the version selected at its starting point. Away from the cut all edges are fixed. Conversely segments with matching endpoints concatenate into a path. Iterating from the direct-entry sets adds paths in order of the number of segments. A path to a cut vertex can be shortened to one without repeated cut vertices, even in a graph with cycles. At most $m$ rounds suffice. An arbitrary fixed point can wrongly assign reachability to a cycle with no incoming path. $\square$

The result is useful even when there are billions of expression nodes. Once the direct sets are computed, aggregate vertices by their triple $(B,O,N)$. A whole class changes together under every choice. Weight it by its cardinality. The exact cost of a **union** of requested roots is now a sum over classes whose final sets meet the request. This gives a concrete sufficient statistic for our recurring work on [folds, decision sharing and union cost](../connections.md). It works for any nonnegative additive weights supplied for the same vertices. The statistic does not preserve shortest path lengths.

## What the calculation checks

The [reader](../reach.cpp) propagates the three relations with the cut in place. [The evaluator](contexts.py) checks the original per-result totals against the independent, uncut [census](../../../../artifacts/campaign57_pilot/gln_terms.json). It also checks the largest sets against the names chosen for kernel verification. All $2^5$ choices use the same starting data. As a smaller control [the tests](../../../../test_composition57_gln_contexts.py) compare the equations to direct walks for all directed graphs on three vertices, including self-loops, and for all 32 choices on each of 31 larger graph pairs. This control specifically includes unreachable cycles.

The intended kernel tests are the original and simultaneous changes at the five roots. Both remain incomplete. The intermediate choices are graph evaluations only. Even acceptance of the five changed bodies would leave the downstream declarations outside the checked selection. [The reproduction steps](reproduce.md#reading-the-evidence) give the full graph test once the joint selection is ready.
