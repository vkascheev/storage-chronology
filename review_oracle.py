"""Independent exact checks of certify via inequalities on the hourly states.

Run from the project root with python -B chronology/review_oracle.py.
Oracle inputs (r, b) encode retention 1/r and additive input b, both r, b integer.
Scaling makes all tests integral even though the states are continuous.
"""
from collections import Counter
from fractions import Fraction
from itertools import chain, combinations_with_replacement, permutations, product
from random import Random

from certificate import certify


def feasible(hours, capacity):
    """Eliminate every intermediate state, leaving only initial-state bounds."""
    # R = product r, D = sum R_t b_t. The transformed states R*x-D
    # are nonincreasing and each lies in [-D, R*capacity-D].
    R = 1
    D = 0
    lo = 0
    ceiling = None
    for r, b in hours:
        R *= r
        D += R * b
        lo = max(lo, -D)
        hi = R * capacity - D
        ceiling = hi if ceiling is None else min(ceiling, hi)
        if -D > ceiling:
            return False
    # y_n = R*x_0-D must fit below all earlier ceilings and x_0.
    # Both terminal inequalities and x_0 <= capacity are easiest at x_0 = lo.
    return lo <= capacity and R * lo - D <= min(lo, ceiling)


def check(blocks, capacity, stats):
    days = {(s, i): d for s, season in enumerate(blocks) for i, d in enumerate(season)}
    poss = [permutations((s, i) for i in range(len(b))) for s, b in enumerate(blocks)]

    def valid(path):
        return feasible(chain.from_iterable(days[i] for i in path), capacity)

    data = [[[(Fraction(1, r), b) for r, b in d] for d in season] for season in blocks]
    ok, w = certify(data, capacity)
    if ok:
        assert w is None
    else:
        assert len(w) == len(days) and set(w) == days.keys()
        assert any(sorted(k[0] for k in w) == [k[0] for k in w[j:] + w[:j]]
                   for j in range(len(w))), (blocks, capacity, w)
        assert not valid(w), (blocks, capacity, w)
    flags = set()
    for order in product(*poss):
        flags.add(valid(chain.from_iterable(order)))
        stats["orders"] += 1
    assert ok == (False not in flags), (blocks, capacity, w, flags)
    stats["all" if ok else "mixed" if True in flags else "none"] += 1


def main():
    if not __debug__:
        raise RuntimeError("Run without -O to keep assertions enabled")
    types = (
        ((1, 0),), ((1, 1),), ((1, -1),), ((2, 0),), ((2, 1),),
        ((1, 3), (1, -2)), ((1, -1), (1, 2)), ((3, 1), (1, -1)),
    )
    exhaustive = Counter()
    for sizes in [(1,), (4,), (2, 2), (1, 2, 1)]:
        groups = [combinations_with_replacement(types, n) for n in sizes]
        for blocks in product(*groups):
            for capacity in (0, 1, 2, 3):
                check(blocks, capacity, exhaustive)
    print("exhaustive", dict(exhaustive))
    rng = Random(273520)
    random = Counter()
    for _ in range(1500):
        sizes = rng.choice([(2, 3, 2), (1, 1, 3, 2), (4, 1, 2), (5,), (1, 2, 1, 1, 2)])
        day = lambda: tuple((rng.choice([1, 1, 1, 2, 3]), rng.randint(-2, 3))
                            for _ in range(rng.randint(1, 4)))
        blocks = [[day() for _ in range(n)] for n in sizes]
        check(blocks, rng.randint(2, 9), random)
    print("random", dict(random))


if __name__ == "__main__":
    main()
