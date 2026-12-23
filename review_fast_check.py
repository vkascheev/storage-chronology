"""Compare each fast lower envelope to direct evaluation of every ordering."""
from fractions import Fraction as Q
from itertools import combinations_with_replacement, permutations

from certificate import Map
from fast import rotations


def check(days, needs, extra):
    actual = rotations(days, needs, extra)
    for i, result in enumerate(actual):
        after = days[:i] + days[i+1:] + ([extra] if extra else [])
        x = days[i](needs[i])
        def evaluate(order):
            end = x
            for f in order:
                end = f(end)
            return end
        expected = min(evaluate(order) for order in permutations(after))
        if expected != result:
            raise AssertionError((days, needs, i, extra, result, expected))


def main():
    groups = pivots = 0
    for alpha in (Q(1), Q(2, 3)):
        kinds = [Map(alpha, Q(b), Q(c)) for b, c in
                 [(-2, -1), (-1, 0), (-1, 4), (0, 0),
                  (0, 2), (1, 1), (1, 3), (2, 1)]]
        for n in (1, 4):
            for entries in combinations_with_replacement(kinds, n):
                needs = [Q(i * 3, 2) for i in range(n)]
                for other in (None, Map(Q(1), Q(1), Q(0)),
                              Map(Q(1), Q(-1), Q(3)), Map(Q(1, 2), Q(1), Q(2)),
                              Map(Q(4, 5), Q(-1), Q(-1))):
                    check(list(entries), needs, other)
                    groups += 1
                    pivots += n
    print(f"{groups} groups, {pivots} pivot values, all matched")


if __name__ == "__main__":
    main()
