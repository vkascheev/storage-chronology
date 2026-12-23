# Can the same storage design serve every calendar consistent with the data?

22 December 2026 · Provisional manuscript · Based on the publicly posted version

**Question.** Suppose a model retains each day's hourly profile and the season in which it occurred, but loses the ordering of days within each season. How can one check whether a proposed energy capacity can meet every such cyclic calendar? A negative answer should produce an actual failing calendar. The number of orders can exceed $10^{396}$ even for a single year split into months.

**Result.** For the scalar store below with $H$ time steps, $N$ days, and $m_s$ days in each season $s$, a certificate or counterexample takes

$$
O\left(H+\sum_s m_s\log(m_s+1)\right)
$$

arithmetic operations and comparisons when the product of the hourly retention factors is the same for each day of a given season. Individual days may have different net supplies, charge limits, discharge requirements, conversion losses and internal profiles. The common-product assumption holds in particular with equal day lengths and a constant fractional standing loss. Without it the reference algorithm needs $O(H+\sum_s m_s^2\log(m_s+1))$ operations. Seasons with and without this property can coexist. Space is linear. The implementation uses exact fractions for integer and rational inputs. This is an arithmetic complexity result. The bit lengths of exact coefficients can grow with the horizon.

**Quantifiers matter.** The calendar is chosen, then repeated exactly. Every admissible calendar must have some feasible cyclic trajectory. Calendars may have different starting levels. The guarantee does not protect a fixed initial inventory against every order or against a different adversarial order every year. For example, the two unit steps $+1,-1$ with unit capacity and no losses admit both cyclic orders but need opposite starting states.

## Physical model

There is a single energy balance. After accounting for charging power, discharge power and efficiencies, let the largest possible stored energy at the end of one step from state $x$ be

$$
f(x)=\min(E,ax+b),\qquad 0<a\le1,
$$

where $E\ge0$ is the energy capacity. If the maximum is negative the step fails. Otherwise it is attainable. Curtailment of excess supply is allowed. The inputs must already exclude instantaneously impossible loads, for example a discharge need above the power limit. No prices, networks, coupled stores, start costs, endogenous changes of efficiency or operational reserves enter the theorem. A cyclic trajectory using the stepwise maxima suffices if any cyclic trajectory exists, as shown below.

For algebraic operations extend these maps to the whole real line, even when a negative state has no physical meaning. Each nonempty composition has form $\min(Ax+B,C)$, by monotonicity. For every prefix of a day check $C\ge0$. Otherwise that day is impossible. Set its minimum admissible starting state $d=\max(0,\max_{\mathrm{prefixes}}(-B/A))$. If $d>E$, the day is impossible. The day's full map together with $d$ is then sufficient. Daily inputs at or above $d$ make every prefix feasible under the maximum trajectory. Inputs below $d$ cannot succeed.

## Why testing all cyclic cuts is exact

For one fixed ordering of days write $d_i$ for their thresholds, $f_i$ for their extended daily maps, and $(Tx)_{i+1}=f_i(x_i)$ with cyclic indices. The calendar is feasible if and only if $T^N d\ge d$ coordinatewise.

For necessity any feasible sequence of daily inputs $x$ has $x\ge d$ and $Tx\ge x$. Monotonicity gives $T^N x\ge x$. Each output $(T^N x)_i$ depends only on $x_i$ and has Lipschitz constant at most one. Decreasing $x_i$ to $d_i$ therefore yields $(T^N d)_i\ge d_i$.

Conversely let $u=\max_{0\le r<N} T^r d$ coordinatewise. Each coordinate of $T$ is an increasing function of a single input coordinate, so $Tu=\max_{1\le r\le N}T^r d\ge u$. The iterates from $u$ increase weakly and are bounded above by $E$. Continuity gives a fixed point dominating $d$. Its daily maxima are feasible at every internal step and link exactly around the year. This also covers zero storage and years with several fixed points.

## Avoiding enumeration

For each season compute the pointwise minimum of the extended output over its permutations. This is a single capped affine map. To see why, expand a composition into the minimum of the uncapped affine term and one term from each cap propagated through the later affine maps. All uncapped terms have the same slope. Minimize their intercept and the constant terms separately. The resulting minimum at any input is attained by some order. One order need not work for every input.

Order the affine maps $a_i x+b_i$ by decreasing fixed point $b_i/(1-a_i)$, placing positive translations first and negative translations last. This minimizes the full affine term by adjacent exchange. To minimize a cap term, place after its day all other maps with fixed point at most that cap in sorted order, moving the unused maps before its day. Each chosen map reduces the state weakly and leaves it at least at the next fixed point. This proves the optimal suffix rule. Appendix A proves these statements and the accelerated computation of all pivots.

Now cut the cyclic calendar just before a chosen day $i$ and evaluate at $d_i$. After this day, all other seasons appear in a single consecutive block, in cyclic order. This block can be placed **anywhere** among the other days of the current season. Every such placement is allowed, since rotating back to the calendar boundary joins the two pieces of the current season. Minimize the other seasons in sequence, using monotonicity and the independent choice of each permutation. Their combined minimum map is one additional item. Prefix and suffix compositions of the season minima construct all these external blocks in linear time after sorting.

For each starting day, minimize the output over permutations of the remaining days and the optional block. Check it against that day's threshold. Every minimum must pass, by the fixed-calendar criterion and interchange of the two universal quantifiers. If one fails, realize its minimizing term, expanding the external block at its actual input, to obtain a failing order. The common-retention algorithm evaluates all those minima for a season together and needs just one explicit reconstruction if a check fails. Otherwise the reference implementation works one cut at a time.

## Independent checks

Run the scripts from the same folder with standard Python 3.10 or later. The model operates on integers or fractions. Decimal strings converted to fractions avoid binary rounding at the feasibility boundary.

| Script | Check |
|---|---|
| `validate.py` | All 85,401 labelled orders in 6,084 small instances, and 800 independent evaluations of the envelope, with exact arithmetic |
| `review_oracle.py` | A second implementation eliminates hourly states by scaling the inequalities. It checked 132,128 orders in 17,252 instances, including 2,010 with both feasible and infeasible orders. Every returned negative witness failed its independent check. |
| `test_fast.py` | Agreement with the separate per-pivot method for 13,568 exact outputs. An illustrative all-feasible 365-day single season took about 0.02 s vs 1.17 s in one local run. |
| `review_fast_check.py` | Direct permutation minima for 13,280 starting-day outputs, including one external block with a different retention |

These checks supplement the argument. There has been no formal verification or human peer review.

## Position and scope

[Kawase, Makino and Seimi, ISAAC 2016](https://doi.org/10.4230/LIPIcs.ISAAC.2016.42) already analyze total and partial affine composition ordering and isolate an active constant for the related clipped problem. [Kotzur et al. (2018)](https://doi.org/10.1016/j.apenergy.2018.01.023) model storage inside and across typical periods using a chronology. [Moradi-Sepahvand and Tindemans (2023)](https://doi.org/10.1109/PowerTech55446.2023.10202993) study time aggregation accounting for chronology and extremes. The proposed contribution is the combination of the cyclic all-cuts test, the season reduction and the simultaneous exclusion computation. This limited search does not establish priority.

A failing permutation is a stress test. Its probability is unknown. A physically appropriate uncertainty set can be much smaller than all reorderings within a month. Before using this test to change an investment, compare the witness with weather persistence, operational constraints, and the cost and reliability consequences under a full chronological model.


**Public research record.** Research initiated and coordinated by Vladislav Kashcheev; derivations, code, analyses and independent automated checks were produced by AI agents (Anthropic Claude and OpenAI Codex/Astra). No human peer review or independent human verification is claimed. This is a provisional discussion preprint, not a peer-reviewed publication or established priority.

[Original public note and source](https://gist.github.com/vkascheev/d437d4fe077277dbfe4995cf7f90f544).

# Appendix A. All starting days in one sweep

## Claim

Consider a season with $m\ge1$ labelled days. Each day has a map $f_i(x)=\min(g_i(x),c_i)$ with $g_i(x)=a_i x+b_i$ and a required starting level $d_i$. Suppose $a_i=\alpha\in(0,1]$ for these days. We may add one more map of the same form, with any slope in $(0,1]$, representing the other seasons as a single block. This extra map may appear anywhere among the remaining days but cannot be a starting day.

For every real day $i$, compute the smallest final value obtainable by starting at $d_i$, applying $f_i$, then applying each remaining map exactly once in any order. All $m$ answers together take $O(m\log(m+1))$ comparisons and arithmetic operations and $O(m)$ working space. The proof allows arbitrary real $b_i,c_i,d_i$. The complexity counts exact scalar operations, which can have growing bit cost for rational inputs.

## The two types of terms

Let $n$ count all maps including the optional block. Sort them in decreasing order of $r_i=b_i/(1-a_i)$, using $+\infty$ for nonnegative translations and $-\infty$ for negative translations. Break ties consistently and number sorted positions from 0 to $n-1$.

Expand a composition by distributing each increasing affine map over the minimum. Its value is the minimum of one purely affine term and one term for each cap $c_j$, followed by exactly the affine maps occurring after $j$. The minimum over orders can be taken separately for each term, since both index sets are finite.

For the purely affine term, sorting is optimal. The difference $g_q(g_p(x))-g_p(g_q(x))=(1-a_p)b_q-(1-a_q)b_p$ is nonpositive when $r_p\ge r_q$. This includes translations under the convention above. An increasing continuation preserves the inequality.

For the term starting at $c_j$, any subset of the other maps can follow $j$, in any order. Put the unused maps before $j$. Sort the chosen subset as above. Discarding its initial maps with $r>c_j$ can only help, since they map $[c_j,\infty)$ into itself. In the rest of the sorted sequence each successive fixed point is at most the current state. Applying its map reduces the state weakly while keeping it at least that fixed point. Negative translations come last and always reduce the state. Hence inserting every remaining eligible map can only help. The optimal suffix begins at

$$
k_j=\min\bigl(\{t:r_t\le c_j\}\cup\{n\}\bigr)
$$

and skips $j$ and any excluded starting day. The same $k_j$ works for every exclusion. Ties at $c_j$ are harmless.

## Deleting a position from an affine suffix

Write $S_t(x)=(g_{n-1}\circ\cdots\circ g_t)(x)=A_t x+B_t$, with $S_n(x)=x$. Thus $S_t(x)=S_{t+1}(g_t(x))$. Define

$$
h_i=B_i-a_iB_{i+1}, \qquad
L_i(y)=S_{i+1}(S_i^{-1}(y))=\frac{y-h_i}{a_i}.
$$

Indeed $A_i=a_iA_{i+1}>0$. If $g_i$ belongs to an affine suffix producing output $y$, removing it changes the output to $L_i(y)$. For two deletions, perform the earlier one first. The later deletion then still has its full suffix available. In general these operations do not commute.

Fix the starting day $i$ and set $x_i=f_i(d_i)$. The purely affine term over the remaining maps is $L_i(S_0(x_i))$. This also gives $x_i$ if the remaining sequence is empty.

For each candidate cap $j$, precompute

$$
u_j=S_{k_j}(c_j),\qquad
v_j=\begin{cases}L_j(u_j)& k_j\le j,\\ u_j& k_j>j.\end{cases}
$$

Thus $v_j$ skips $j$ itself wherever necessary. The table lists all contributions with $i\ne j$. Intervals are half open. Ignore empty intervals.

| Starting positions $i$ | Contribution | Heap key |
|---|---|---|
| $[0,\min(k_j,j))$ and $[j+1,k_j)$ | $v_j$ | $v_j$ |
| $[\max(k_j,j+1),n)$ | $L_i(v_j)$ | $v_j$ |
| $[k_j,j)$, real $j$ | $L_j(L_i(u_j))$ | $u_j-\alpha h_j$ |
| $[k_j,j)$, extra block $j$ | $L_j(L_i(u_j))$ | $u_j-\alpha h_j$ |

The first row excludes $i$ outside the suffix. The second row removes $i$ after any removal of $j$. In the last two rows $i$ occurs before $j$ in the suffix, so the first removal must be $i$. For any real starting day,

$$
L_j(L_i(u_j))
=\frac{u_j-\alpha h_j-h_i}{\alpha a_j}
=\frac{L_i(u_j-\alpha h_j)}{a_j}.
$$

Within each row, the contribution is an increasing function of its key for fixed $i$. In the third row $a_j=\alpha$, and the fourth has at most one map. Keeping the latter separate is essential when its slope differs.

## Sweep and complexity

Store each interval in a bucket at its left endpoint, with its key, exclusive right endpoint and map index. Scan all positions, adding each bucket to four separate minimum heaps, one for each row. Even at the extra block's position, perform the insertions. For a real starting day, remove expired entries while they are at a heap root. The root of each nonempty heap is then a least active key, since smaller expired keys have been removed. Take the minimum of the purely affine term and the contributions computed from these roots. Restore the original day labels.

The suffix arrays take linear time. Sorting and binary searches for $k_j$ cost $O(n\log(n+1))$. There are at most four intervals per map. Each enters one heap once and is removed at most once. The heaps and buckets use linear space. This proves the claim.

For $N$ days and $H$ hours, if the real days have a common slope **within each season**, the complete test takes $O(H+N\log(N+1))$ scalar operations. The common slope may differ between seasons. Each seasonal envelope uses one sort and suffix calculation, and prefix and suffix compositions across seasons supply the extra blocks in linear total time. If a day fails, reconstruct its ordering once by recomputing the ordinary envelope on the remaining maps and expanding the other seasons. This stays within the same bound. A season with unequal daily slopes uses the general algorithm.

## Independent check

Run `python -B review_fast_check.py` from the package directory. Direct evaluation of all permutations after each starting day matched all 13,280 returned values across 3,380 groups. Tests include singleton groups, duplicate maps, ties, translations of either sign, fractional retention and an optional extra block of varying slope. The reference calculation uses neither suffix deletion nor the ordinary envelope routine.

The related affine ordering and single active constant arguments are discussed in [Kawase, Makino and Seimi (ISAAC 2016)](https://doi.org/10.4230/LIPIcs.ISAAC.2016.42), particularly Theorems 1 and 4 and Lemma 13. The sweep here computes all single-day exclusions together.
