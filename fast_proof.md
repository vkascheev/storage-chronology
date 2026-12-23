# All starting days in one sweep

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

Run `python -B chronology/review_fast_check.py` from the project root. Direct evaluation of all permutations after each starting day matched all 13,280 returned values across 3,380 groups. Tests include singleton groups, duplicate maps, ties, translations of either sign, fractional retention and an optional extra block of varying slope. The reference calculation uses neither suffix deletion nor the ordinary envelope routine.

The related affine ordering and single active constant arguments are discussed in [Kawase, Makino and Seimi (ISAAC 2016)](https://doi.org/10.4230/LIPIcs.ISAAC.2016.42), particularly Theorems 1 and 4 and Lemma 13. The sweep here computes all single-day exclusions together.
