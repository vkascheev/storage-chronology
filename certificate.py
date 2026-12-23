"""A cyclic storage adequacy certificate. Only Python's standard library is needed.

An hour is (retention, maximum net addition) in stored-energy units. Powers
and conversion losses are already accounted for. Use ints or Fractions.
Each season is a nonempty sequence of days, each day a nonempty sequence
of hours. Repeated days are separate occurrences with distinct positions.
"""
from bisect import bisect_left
from dataclasses import dataclass
from fractions import Fraction as Q
from math import inf
from fast import rotations


@dataclass(frozen=True)
class Map:
    a: Q
    b: Q
    c: Q

    def __call__(self, x):
        return min(self.a * x + self.b, self.c)

    def then(self, other):
        return Map(other.a * self.a, other.a * self.b + other.b, other(self.c))

    def key(self):
        # Larger equilibrium comes first. Put constant translations at ends.
        if self.a == 1:
            return -inf if self.b >= 0 else inf
        return -self.b / (1 - self.a)


def day_map(hours, capacity):
    """Return the extended propagator and the minimum admissible input."""
    e = Q(capacity)
    if not hours or e < 0:
        raise ValueError("empty day or negative capacity")
    need, f = Q(0), None
    for retention, addition in hours:
        a, b = Q(retention), Q(addition)
        if not 0 < a <= 1:
            raise ValueError("retention must be in (0,1]")
        t = Map(a, b, e)
        f = t if f is None else f.then(t)
        need = max(need, -f.b / f.a)
        if f.c < 0 or need > e:
            return None, None
    return f, need


def envelope(maps):
    """Return pointwise minimum across all permutation outputs, plus witnesses.

    Witness indices here refer to positions in the argument, not calendar IDs.
    """
    if not maps:
        raise ValueError("empty permutation group")
    order = sorted(range(len(maps)), key=lambda i: maps[i].key())
    seq = [maps[i] for i in order]
    keys = [f.key() for f in seq]
    # suffix[k] is the uncapped affine composition of seq[k:].
    suffix = [(Q(1), Q(0))] * (len(seq) + 1)
    for k in range(len(seq) - 1, -1, -1):
        a, b = suffix[k + 1]
        suffix[k] = a * seq[k].a, a * seq[k].b + b
    best = None
    for i, f in enumerate(seq):
        # Process exactly the suffix with fixed points below this cap, omitting i.
        k = bisect_left(keys, -f.c)
        a, b = suffix[k]
        v = a * f.c + b
        if i >= k:
            ai, bi = suffix[i]
            ar, br = suffix[i + 1]
            v = ar * ((v - bi) / ai) + br
        if best is None or v < best:
            best, winner, start = v, i, k
    reset = [order[u] for u in range(start) if u != winner]
    reset.append(order[winner])
    reset.extend(order[u] for u in range(start, len(seq)) if u != winner)
    return Map(*suffix[0], best), order, reset


def realize(triple, x):
    f, ordinary, capped = triple
    return ordinary if f.a * x + f.b <= f.c else capped


def compose(seq):
    result = seq[0]
    for f in seq[1:]:
        result = result.then(f)
    return result


def certify(seasons, capacity, *, accelerate=True):
    """Return (is_robust, counterexample) for fixed season order.

    The witness starts with the pivot day. It is a rotation of a valid
    cyclic year. Coordinates are (season_index, day_index).
    """
    if not seasons or any(not s for s in seasons):
        raise ValueError("at least one day per season required")
    ids = [[(s, i) for i in range(len(days))] for s, days in enumerate(seasons)]
    data = {j: day_map(seasons[j[0]][j[1]], capacity) for group in ids for j in group}
    if any(x is None for x, _ in data.values()):
        return False, [j for g in ids for j in g]
    maps = {j: v[0] for j, v in data.items()}
    bundles = [envelope([maps[j] for j in group]) for group in ids]
    # Prefix and suffix composition keep the cost linear in the number of seasons.
    prefix, suffix = [None], [None] * (len(ids) + 1)
    for f, _, _ in bundles:
        prefix.append(f if prefix[-1] is None else prefix[-1].then(f))
    for s in reversed(range(len(ids))):
        f = bundles[s][0]
        suffix[s] = f if suffix[s + 1] is None else f.then(suffix[s + 1])
    for s, group in enumerate(ids):
        rest = [f for f in (suffix[s + 1], prefix[s]) if f is not None]
        outer = compose(rest) if rest else None
        probes = group
        if accelerate and len({maps[j].a for j in group}) == 1:
            thresholds = [data[j][1] for j in group]
            ends = rotations([maps[j] for j in group], thresholds, outer)
            # One explicit replay suffices to produce a failing calendar.
            probes = [j for j, v in zip(group, ends) if v < data[j][1]][:1]
        for j in probes:
            start = data[j][1]
            x = maps[j](start)
            labels = [i for i in group if i != j]
            pool = [maps[i] for i in labels]
            if outer is not None:
                labels.append(None)
                pool.append(outer)
            if not pool:
                return (False, [j]) if x < start else (True, None)
            worst = envelope(pool)
            if worst[0](x) >= start:
                if probes is not group:
                    raise ArithmeticError("inconsistent replay")
                continue
            path = [j]
            for pos in realize(worst, x):
                label = labels[pos]
                if label is not None:
                    path.append(label)
                    x = maps[label](x)
                else:
                    for step in range(1, len(ids)):
                        t = (s + step) % len(ids)
                        for i in realize(bundles[t], x):
                            item = ids[t][i]
                            path.append(item)
                            x = maps[item](x)
            assert x < start
            return False, path
    return True, None
