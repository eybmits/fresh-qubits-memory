"""Fast checks of the exact rate and the explicit bounds (paper/prl-source/sim/exact_rate.py).

Reference values come from independent formulas: the divisor-sum series of the rate, brute-force optimization of the
upper bound, exact memory depths of small explicit memories, and the exact trace distance of an idle qubit.  The checks
need NumPy, SciPy and mpmath (the paper extra) and are skipped without them."""

import importlib.util
import math
from pathlib import Path
import sys
import unittest

AVAILABLE = all(importlib.util.find_spec(name) is not None for name in ("numpy", "scipy", "mpmath"))
if AVAILABLE:
    import numpy as np

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "paper" / "prl-source" / "sim"))
    import collective_memory as cm
    import exact_rate as er


@unittest.skipUnless(AVAILABLE, "optional NumPy/SciPy/mpmath dependencies not installed")
class ExactRateTests(unittest.TestCase):
    def test_rate_is_the_divisor_sum(self):
        # sum_j x^j/(1-x^j) = sum_n d(n) x^n, with the number of divisors d(n)
        for q in (0.3, 0.5, 0.7, 0.9):
            x, N = q * q, 400
            series = sum(sum(n % j == 0 for j in range(1, n + 1)) * x ** n for n in range(1, N))
            self.assertAlmostEqual(er.rate(q) / series, 1.0, places=10)

    def test_ceiling_matches_a_grid_search(self):
        for q, k in ((0.5, 1), (0.9, 2), (0.9, 13), (0.99, 5)):
            r = q * q
            grid = min(math.log2(m) + er.exponent(k, q, 0.01, m, eta) + math.log2(math.log(100))
                       for m in range(1, 400) for eta in (1 - r) * np.geomspace(1e-3, 0.999, 300))
            value = er.log2_ceiling(k, q)[0]
            self.assertLess(value, grid + 0.2)                     # as good as the grid up to rounding of the number of blocks
            self.assertGreater(value, grid - 0.2)

    def test_bounds_enclose_the_rate_and_approach_it(self):
        for q in (0.5, 0.9):
            gap = []
            for k in (10, 100, 1000, 10000):
                up, low = er.log2_ceiling(k, q)[0] / k, er.log2_lower(k, q) / k
                self.assertTrue(low < er.rate(q) < up)
                gap.append(up - low)
            self.assertTrue(all(b < a for a, b in zip(gap, gap[1:])))
            self.assertLess(gap[-1], 0.04 * er.rate(q))

    def test_explicit_memories_stay_below_both_limits(self):
        for q in (0.5, 0.9):
            for r in (1, 3, 5, 7):                                 # repaired copies: k = r + 2 fresh, r retained qubits
                w = math.log2(cm.copies_depth(r, q))
                self.assertLess(w, er.log2_ceiling(r + 2, q)[0])
                self.assertLess(w, er.log2_size(r, q) + 1e-9)
            idle = next(L for L in range(1, 1000) if q ** (L + 1) <= 0.01)       # k = 1 stores into one idle qubit
            self.assertLess(math.log2(idle), er.log2_size(1, q))

    def test_exact_depth_of_repaired_copies(self):
        # all qubits together reveal the bit slightly longer than one copy, whose response is q lambda^t
        for r, p in ((1, 0.05), (3, 3 * 0.05 ** 2 * 0.95 + 0.05 ** 3)):
            one_copy = math.ceil(math.log(0.9 / 0.01) / -math.log(1 - 2 * p))
            self.assertTrue(one_copy <= er.copies_depth_exact(r, 0.9, 0.01) <= 1.05 * one_copy + 1)
        self.assertEqual(er.copies_depth_exact(3, 0.9, 0.01), 316)

    def test_collective_bound_equals_the_register_calculation_for_large_registers(self):
        # Theorem S7 at k = 5: a finite register of 1601 qubits already exceeds the bound that holds for large registers
        big = cm.worst_case_error(1601, 5, 0.9)["pN"]
        self.assertGreater(math.log2(0.99 / (2 * big)), er.log2_lower(5, 0.9))
        self.assertLess(math.log2(0.99 / (2 * big)), 5 * er.rate(0.9))
        self.assertIsNone(er.log2_lower(1, 0.5))                   # the bound is trivial there

    def test_noise_biased_toward_dephasing_acts_like_weaker_depolarizing_noise(self):
        # density matrix of the error-correcting reservoir (k = r + 2) under Pauli noise with p_X = p_Y < p_Z: a stored
        # bit decays exactly as under D_q with q = 1 - 4 p_X, although the noise is much stronger
        flip, pz = 0.025, 0.6
        q, X, Z = 1 - 4 * flip, np.array([[0, 1], [1, 0]], complex), np.diag([1.0, -1.0]).astype(complex)
        for r in (1, 3):
            n, k = 2 * r + 2, r + 2
            U = np.zeros((2 ** n, 2 ** n))
            for index in range(2 ** n):                            # |z, c, b, v> -> |v, c, b, z + F(v)>
                bits = [index >> (n - 1 - j) & 1 for j in range(n)]
                z, c, b, v = bits[:r], bits[r], bits[r + 1], bits[r + 2:]
                F = b if c else int(2 * sum(v) > r)
                U[int("".join(map(str, v + [c, b] + [a ^ F for a in z])), 2), index] = 1

            def step(state, c, b):
                injected = np.zeros((2 ** k, 2 ** k))
                injected[2 * c + b, 2 * c + b] = 1
                rest = state.reshape(2 ** k, 2 ** (n - k), 2 ** k, 2 ** (n - k)).trace(axis1=0, axis2=2)
                state = U @ np.kron(injected, rest) @ U.T
                for j in range(n):
                    ops = [np.kron(np.kron(np.eye(2 ** j), P), np.eye(2 ** (n - 1 - j))) for P in (X, X @ Z, Z)]
                    state = (1 - 2 * flip - pz) * state + sum(p * P @ state @ P.conj().T for p, P in zip((flip, flip, pz), ops))
                return state

            start = np.zeros((2 ** n, 2 ** n), complex)
            start[0, 0] = 1                                        # any state: storing overwrites the memory
            difference = step(start, 1, 0) - step(start, 1, 1)
            lam = 1 - 2 * cm.copies_pr(r, q)
            last = np.array([1 - 2 * (index & 1) for index in range(2 ** n)])
            for t in range(4):
                self.assertAlmostEqual(float((last * difference.diagonal().real).sum()) / 2, q * lam ** t, places=12)
                difference = step(difference, 0, 0)

    def test_shift_register_series(self):
        for q in (0.2, 0.9, 0.99):
            direct = sum(1 - er.h2((1 + q ** j) / 2) for j in range(1, 6000) if q ** j > 1e-7)
            self.assertAlmostEqual(er.shift_register(q) / direct, 1.0, places=6)
            self.assertLess(er.shift_register(q), q * q / (1 - q * q))

    def test_counterexample_to_a_rate_independent_of_k(self):
        c = er.fading_counterexample()
        self.assertEqual((c["n"], c["k"], c["first_violation"]), (8, 5, 15))
        lam = 1 - 2 * (3 * 0.05 ** 2 * 0.95 + 0.05 ** 3)           # exact response of three repaired copies
        for t, value in zip(c["t"], c["difference"]):
            start = 1 - 2 * (3 * 0.05 ** 2 * 0.95 + 0.05 ** 3)     # the first vote acts on copies with <Z> = +-0.9
            self.assertAlmostEqual(value, 2 * 0.9 * start * lam ** (t - 1), places=12)


if __name__ == "__main__":
    unittest.main()
