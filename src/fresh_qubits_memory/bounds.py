"""Calculator for the memory limit: upper and lower bounds for any q, k and eps.

    python -m fresh_qubits_memory.bounds --q 0.9 --k 5 --eps 0.01
    python -m fresh_qubits_memory.bounds --q 0.9 --k 5 --eps 0.01 --n 20 --json

Noise keeps the state of every qubit with probability q per time step, k qubits are reinitialized per time step, and the
memory depth W(eps) is the number of past inputs that still change the state by more than eps in trace distance.
W_{q,k}(eps) is its maximum over all reservoirs with any number of qubits, any (ideal) unitaries and any encoding.
Sources, numbered as in the Supplemental Material of manuscript version 2 (docs/manuscript-2026-12-22-v2e.md):

  exact_rate          Lambda(q^2) = sum_j q^(2j) / (1 - q^(2j)); log2 W_{q,k} = k Lambda(q^2) to leading order in k (Theorem 1)
  log2_upper_bound    Theorem S4, minimized over its two free parameters m and eta; every choice of them is a valid bound
  log2_lower_bound    Theorem S7: algorithmic-cooling reservoir with a large register, unitaries that depend on the input
  idle_qubit_depth    a single qubit that keeps the input without repair
  log2_size_limit     Proposition S6: at most n - k qubits are retained from one time step to the next
  information_limit   Eq. (6): bits that the state holds about the whole input history

The bounds are close to each other only at large k. At small k, registers of finite size give better lower bounds than
Theorem S7 (Table S1, computed by paper/prl-source/sim/collective_memory.py). The upper bound also holds if k is replaced by
the total entropy b, in bits, that is removed per time step (Sec. IX). Standard library only; double precision, rounded
outward by a relative margin of 1e-12, not interval arithmetic.
"""

import argparse
import json
import math
import sys
from dataclasses import asdict, dataclass

MARGIN = 1e-12        # relative outward rounding
MAX_TERMS = 400_000   # terms of the sums, enough for 1 - q >= 1e-4
MAX_COUNT = 10**15    # largest k and n
MIN_EPS = 1e-300


def _check(q, eps=0.5):
    if not (isinstance(q, (int, float)) and 0 < q < 1):
        raise ValueError("q must satisfy 0 < q < 1")
    if not (isinstance(eps, (int, float)) and MIN_EPS <= eps < 1):
        raise ValueError("eps must satisfy 0 < eps < 1 (and eps >= 1e-300)")


def _check_count(name, value):
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= MAX_COUNT:
        raise ValueError(f"{name} must be a positive integer, at most 10^15")


def _terms(q, tolerance):
    """x^j and 1 - x^j for x = q^2 and j = 1, 2, ... until x^j <= tolerance."""
    log_x = 2 * math.log(q)
    count = max(1, math.ceil(math.log(tolerance) / log_x))
    if count > MAX_TERMS:
        raise ValueError("q is too close to 1 for this calculator")
    return [(math.exp(j * log_x), -math.expm1(j * log_x)) for j in range(1, count + 1)]


def exact_rate(q):
    """Lambda(q^2): bits by which log2 W grows per fresh qubit at large k."""
    _check(q)
    return math.fsum(y / c for y, c in _terms(q, 1e-18 * (1 - q)))


def information_limit(q, k):
    """Largest information, in bits, that the state holds about the whole input history."""
    _check(q)
    return k * q * q / ((1 - q) * (1 + q))


def idle_qubit_depth(q, eps):
    """Memory depth of one qubit that keeps the input without repair: 1 + max{L : q^(L+1) > eps}."""
    _check(q, eps)
    depth = max(0, math.ceil(math.log(eps) / math.log(q)) - 1)
    while depth > 0 and q**depth <= eps * (1 + MARGIN):
        depth -= 1
    return depth


def log2_size_limit(q, retained, eps):
    """Upper bound on log2 W for systems that retain n - k qubits from one time step to the next."""
    _check(q, eps)
    _check_count("n - k", retained)
    value = -retained * math.log2(1 - q) + math.log2(math.log(1 / eps))
    return _log2_ceil(value) * (1 + MARGIN)


def _log2_ceil(value):
    """log2 of ceil(2^value), rounded up: the margin comes before the ceiling, so that rounding errors cannot lower it."""
    return math.log2(math.ceil(2**value * (1 + MARGIN))) if value < 40 else value * (1 + MARGIN)


def log2_upper_bound(q, k, eps):
    """Upper bound on log2 W_{q,k}(eps). k may be any number >= 1: fresh qubits, or bits of entropy removed per time step."""
    _check(q, eps)
    if not (isinstance(k, (int, float)) and 1 <= k <= MAX_COUNT):
        raise ValueError("k must be at least 1 and at most 10^15")
    gap = (1 - q) * (1 + q)                                                # 1 - x
    terms = _terms(q, 1e-3 * gap * gap / k)
    purity = k * q * q / gap + math.log2(1 / eps)                          # log2(P/eps)
    shift = math.log2(math.log(1 / eps))

    def exponent(m, eta):
        """log2 of (1/delta) ln(1/eps) for blocks of m steps."""
        parts = [y / (c - eta) for y, c in terms[:m]]
        return 1 / eta + k * math.fsum(parts) + 2 * parts[-1] * purity + shift

    low, high = math.log(gap) - 0.6 * math.log(k + 10) - 5, math.log(gap) - 1e-3
    grid = [low + (high - low) * i / 40 for i in range(41)]
    coarse = [(math.inf, 0)] * len(terms)                                  # best grid point for every block length
    for i, log_eta in enumerate(grid):
        eta, total = math.exp(log_eta), 0.0
        for m, (y, c) in enumerate(terms, 1):
            part = y / (c - eta)
            total += part
            value = math.log2(m) + 1 / eta + k * total + 2 * part * purity
            if value < coarse[m - 1][0]:
                coarse[m - 1] = (value, i)
    lengths = sorted(range(1, len(terms) + 1), key=lambda m: coarse[m - 1][0])[:8]
    ratio, best = (math.sqrt(5) - 1) / 2, math.inf
    for m in lengths:                                                      # convex in eta at fixed m: golden-section search
        i = coarse[m - 1][1]
        a, b = grid[max(i - 1, 0)], grid[min(i + 1, 40)]
        for _ in range(40):
            c, d = b - ratio * (b - a), a + ratio * (b - a)
            if exponent(m, math.exp(c)) <= exponent(m, math.exp(d)):
                b = d
            else:
                a = c
        best = min(best, math.log2(m) + _log2_ceil(exponent(m, math.exp((a + b) / 2)) * (1 + MARGIN)))
    return best * (1 + MARGIN)


def _gaussian_exponent(k):
    """kappa_k = y^2/2 with a standard Gaussian tail of 2^-(k+1) beyond y, rounded down."""
    target = -(k + 1) * math.log(2)

    def log_tail(y):
        if y < 30:
            return math.log(math.erfc(y / math.sqrt(2)) / 2)
        return -y * y / 2 - math.log(y * math.sqrt(2 * math.pi)) + math.log1p(-1 / (y * y))    # lower bound on the tail

    low, high = 0.0, math.sqrt(-2 * target) + 1
    for _ in range(200):
        middle = (low + high) / 2
        low, high = (middle, high) if log_tail(middle) >= target else (low, middle)
    return low * low / 2 * (1 - MARGIN)


def log2_lower_bound(q, k, eps):
    """Lower bound on log2 W_{q,k}(eps) from Theorem S7, or None where the theorem gives no positive number."""
    _check(q, eps)
    _check_count("k", k)
    value = _gaussian_exponent(k) * exact_rate(q) / math.log(2) + math.log2((1 - eps) / 2)
    if value > 50:
        return value * (1 - MARGIN)
    return math.log2(2**value - 1) * (1 - MARGIN) if value > 1 else None


@dataclass(frozen=True)
class MemoryBounds:
    """W is the longest memory for the given q, k and eps, over reservoirs of any size."""

    q: float
    k: int
    eps: float
    rate: float                      # Lambda(q^2), bits per fresh qubit at large k
    leading_term: float              # k Lambda(q^2)
    log2_lower: float | None         # better of Theorem S7 (large registers) and an idle qubit; None if neither shows W >= 1
    log2_upper: float                # Theorem S4
    information_bits: float
    n: int | None = None
    log2_upper_n: float | None = None    # upper bound for n qubits: Theorem S4 or the size limit, whichever is lower


def memory_bounds(q, k, eps, n=None):
    """All bounds for one set of parameters; n adds the upper bound for systems of n qubits."""
    _check(q, eps)
    _check_count("k", k)
    if n is not None:
        _check_count("n", n)
        if n <= k:
            raise ValueError("n must exceed k")
    rate, idle, upper = exact_rate(q), idle_qubit_depth(q, eps), log2_upper_bound(q, k, eps)
    candidates = [log2_lower_bound(q, k, eps), math.log2(idle) if idle > 0 else None]
    lower = max((c for c in candidates if c is not None), default=None)
    upper_n = None if n is None else min(upper, log2_size_limit(q, n - k, eps))
    return MemoryBounds(q, k, eps, rate, k * rate, lower, upper, information_limit(q, k), n, upper_n)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m fresh_qubits_memory.bounds", description=__doc__.splitlines()[0])
    parser.add_argument("--q", type=float, required=True, help="probability that noise keeps the state of a qubit, 0 < q < 1")
    parser.add_argument("--k", type=int, required=True, help="qubits reinitialized per time step")
    parser.add_argument("--eps", type=float, default=0.01, help="accuracy in trace distance (default 0.01)")
    parser.add_argument("--n", type=int, help="total number of qubits, for the size limit")
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args(argv)
    try:
        result = memory_bounds(args.q, args.k, args.eps, args.n)
    except ValueError as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(asdict(result), indent=1))
        return 0
    up = lambda x: math.ceil(x * 10) / 10
    low = "" if result.log2_lower is None else f"{math.floor(result.log2_lower * 10) / 10:.1f} <= "
    unit = 10.0 ** (math.floor(math.log10(result.information_bits)) - 2)              # three digits, rounded up
    information = math.ceil(result.information_bits / unit * (1 - MARGIN)) * unit
    print(f"exact rate at large k                 {result.rate:.4g} bits per fresh qubit")
    print(f"longest memory W at this k, any size  {low}log2 W <= {up(result.log2_upper):.1f}"
          f"   (k times the rate: {result.leading_term:.1f})")
    if args.n is not None:
        print(f"memory of a system with {args.n} qubits".ljust(38) + f"log2 W <= {up(result.log2_upper_n):.1f}")
    print(f"information about all past inputs     at most {information:.4g} bits")
    return 0


if __name__ == "__main__":
    sys.exit(main())
