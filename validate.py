"""Independent tiny cyclic checks and a reproducible year-length stress case."""

from fractions import Fraction as Q
from itertools import chain, permutations, product
from math import factorial
from random import Random
from time import perf_counter

from certificate import certify, envelope, Map


def fixed(days, energy):
    """Direct hourly check on every circular interval. No compressed maps."""
    hrs = list(chain.from_iterable(days))
    for k in range(len(hrs)):
        full = energy
        empty = 0
        for a, b in hrs[k:] + hrs[:k]:
            full = a * full + b
            if full < 0:  # not even an initially full battery can cover this interval
                return False
            empty = a * empty + b
        if empty < 0:  # even uncapped net gain over this rotation is negative
            return False
    return True


def verify(seasons, energy):
    result, witness = certify(seasons, energy)
    if witness:
        assert not result
        assert sorted(witness) == [(s, j) for s, ds in enumerate(seasons)
                                    for j in range(len(ds))]
        ss = [i for i, j in witness]
        assert sum(i > j for i, j in zip(ss, ss[1:] + ss[:1])) <= 1
        assert not fixed([seasons[s][j] for s, j in witness], energy)
    elif not result:
        raise AssertionError("missing witness")
    truth = True
    count = 0
    for orders in product(*(permutations(s) for s in seasons)):
        count += 1
        if not fixed(list(chain.from_iterable(orders)), energy):
            truth = False
    assert truth == result, (seasons, energy, witness, truth)
    return count, int(truth)


def check():
    rng = Random(20261222)
    yes = cases = orders = 0
    symbols = [(1, -2), (1, -1), (1, 0), (1, 2), (Q(1, 2), -1), (Q(1, 2), 2)]
    for flat in product(symbols, repeat=4):
        for energy in (1, 3):
            days = [[h] for h in flat]
            for ss in ([days], [days[:2], days[2:]]):
                total, feasible = verify(ss, energy)
                cases += 1
                orders += total
                yes += feasible
    for _ in range(900):
        sizes = rng.choice([(1,), (2, 1, 2), (3, 3), (4, 1), (2, 3, 1), (2, 2, 2, 1)])
        ss = [[[(rng.choice((1, 1, Q(3, 4), Q(9, 10))), rng.randint(-2, 4))
                for _ in range(rng.randint(1, 3))] for _ in range(k)] for k in sizes]
        total, feasible = verify(ss, rng.randint(0, 9))
        cases += 1
        orders += total
        yes += feasible
    print(f"Exact checks: {cases} instances, {orders} orders, {yes} robust, {cases-yes} rejected")
    for _ in range(200):
        group = [Map(Q(rng.randint(1, 4), 4), Q(rng.randint(-4, 4)), Q(rng.randint(-3, 6)))
                 for _ in range(rng.randint(1, 5))]
        worst, order, reset = envelope(group)
        for x in (-3, 0, 2, 6):
            def run(p):
                level = x
                for j in p:
                    level = group[j](level)
                return level
            assert worst(x) == min(run(p) for p in permutations(range(len(group))))
            assert min(run(order), run(reset)) == worst(x)
    print("Capped affine envelopes: 800 exact evaluations passed")


def stress():
    # Hypothetical independent balancing area, energy units MWh. A daily
    # 20 MWh surplus or a 10 MWh deficit, all in one hour, with no decay.
    # Alternate days, then let their order vary only within 30-31 day groups.
    months = []
    for n in [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]:
        months.append([[(1, 0)] * 12 + [(1, 20 if j % 2 == 0 else -10)] +
                       [(1, 0)] * 11 for j in range(n)])
    print("Illustration only. Days:", sum(map(len, months)))
    size = 1
    for s in months:
        size *= factorial(len(s))
    print("Number of digits in labelled within-month order count:", len(str(size)))
    for ss, k in [([[d] for ds in months for d in ds], 10), (months, 299), (months, 300)]:
        start = perf_counter()
        ok, bad = certify(ss, k)
        print(f"groups={len(ss)}, MWh={k}, robust={ok}, seconds={perf_counter()-start:.3f}")
        if bad:
            vals = [ss[i][j][12][1] for i, j in bad]
            worst = cur = 0
            for v in vals * 2:
                cur = min(0, cur + v)
                worst = min(worst, cur)
            print("Witness deficit MWh:", -worst)
            assert -worst == 300
        assert ok == (k != 299)


if __name__ == "__main__":
    check()
    stress()
