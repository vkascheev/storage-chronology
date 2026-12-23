"""Compare each worst rotation numerically, including arbitrary external maps."""

from fractions import Fraction as Q
from random import Random
from time import perf_counter

from certificate import Map, certify, envelope
from fast import rotations


def suite():
    rng = Random(213)
    total = 0

    def sample(a):
        return Map(a, Q(rng.randint(-6, 5), 3), Q(rng.randrange(-3, 10), 2))

    for repeat in range(1800):
        n = rng.randint(1, 14)
        alpha = rng.choice([Q(1), Q(1), Q(3, 4), Q(4, 5), Q(99, 100)])
        days = [sample(alpha) for _ in range(n)]
        extra = sample(Q(rng.randint(1, 10), 10)) if repeat % 3 else None
        needs = [Q(rng.randrange(12), 3) for _ in days]
        fast = rotations(days, needs, extra)
        for i, obs in enumerate(fast):
            others = days[:i] + days[i+1:] + ([] if extra is None else [extra])
            begin = days[i](needs[i])
            expected = envelope(others)[0](begin) if others else begin
            assert obs == expected, (i, days, extra, obs, expected)
            total += 1
    print("All rotation outputs matched:", total)
    for n in (90, 365, 730):
        # All cases pass, so the reference method must inspect every pivot.
        days = [[(1, 2 if j % 2 == 0 else -1)] for j in range(n)]
        for fast_mode in (True, False):
            start = perf_counter()
            assert certify([days], n, accelerate=fast_mode) == (True, None)
            print(n, "fast" if fast_mode else "original", round(perf_counter() - start, 4),
                  flush=True)


if __name__ == "__main__":
    suite()
