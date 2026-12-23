"""All leave-one-out minima for a season with a common daily retention.

The optional last map describes the other seasons and may have any slope.
Running time O(n log n) and space O(n), counting rational operations.
"""
from bisect import bisect_left
from fractions import Fraction as Q
from heapq import heappop, heappush


def rotations(days, needs, outer=None):
    """Return a list of worst final states, one for each starting day."""
    if not days or len(days) != len(needs):
        raise ValueError("one need per actual day required")
    alpha = days[0].a
    if any(f.a != alpha for f in days):
        raise ValueError("unequal day retentions")
    all_maps = days + ([] if outer is None else [outer])
    order = sorted(range(len(all_maps)), key=lambda i: all_maps[i].key())
    seq = [all_maps[i] for i in order]
    keys = [f.key() for f in seq]
    n = len(seq)
    suffix = [(Q(1), Q(0))] * (n + 1)
    h = [None] * n
    for i in reversed(range(n)):
        a, b = suffix[i + 1]
        suffix[i] = a * seq[i].a, a * seq[i].b + b
        # Removing i from an affine suffix maps its output y to (y-h_i)/a_i.
        h[i] = suffix[i][1] - seq[i].a * b

    def remove(i, y):
        return (y - h[i]) / seq[i].a

    # For each possible last cap j, the reducing suffix starts at k.
    # Bucket the expressions by pivot positions on which their form is fixed.
    starts = [[] for _ in range(n)]

    def interval(lo, hi, typ, val, j):
        if lo < hi:
            starts[lo].append((typ, (val, hi, j)))

    for j, f in enumerate(seq):
        k = bisect_left(keys, -f.c)
        a, b = suffix[k]
        u = a * f.c + b
        v = remove(j, u) if k <= j else u
        # i < k: exclusion does not affect the cap, unless i == j.
        interval(0, min(k, j), 0, v, j)
        interval(j + 1, k, 0, v, j)
        # k <= i and j < i: perform the later omission i last.
        interval(max(k, j + 1), n, 1, v, j)
        # k <= i < j: omit i, then j. Separate slopes of outer and real days.
        typ = 2 if order[j] < len(days) else 3
        interval(k, j, typ, u - alpha * h[j], j)

    heaps = [[], [], [], []]
    outputs = [None] * len(days)
    a, b = suffix[0]
    for i, idx in enumerate(order):
        for typ, entry in starts[i]:
            heappush(heaps[typ], entry)
        if idx == len(days):
            continue
        best = remove(i, a * days[idx](needs[idx]) + b)
        for typ, heap in enumerate(heaps):
            while heap and heap[0][1] <= i:
                heappop(heap)
            if not heap:
                continue
            val, _, j = heap[0]
            if typ == 1:
                val = remove(i, val)
            elif typ >= 2:
                val = remove(i, val) / seq[j].a
            best = min(best, val)
        outputs[idx] = best
    return outputs
