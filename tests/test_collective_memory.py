"""Fast checks of the collective memory of Theorems S7 and S12 (paper/prl-source/sim/collective_memory.py).

Exact small reference cases: the worst-case chain reproduces stored finite-register
bounds, the true register dynamics (all 2^N strings) agrees with an independent dense linear solve and never
exceeds the worst-case bound, and Theorem S7 gives the quoted memory depths. The checks need NumPy, SciPy and mpmath (the paper extra)
and are skipped without them."""

import importlib.util
from itertools import product
import math
from pathlib import Path
import sys
import unittest

AVAILABLE = all(importlib.util.find_spec(name) is not None for name in ("numpy", "scipy", "mpmath"))
if AVAILABLE:
    import numpy as np
    from scipy.special import log_ndtr
    from scipy.optimize import brentq

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "paper" / "prl-source" / "sim"))
    import collective_memory as cm


def dense_true_rate(N, kp, q):
    """Independent reference: build the full transition matrix of the register (compression, then independent
    bit flips) by enumeration, solve for the stationary distribution, and return the crossing flux."""
    h, p, S = (N - 1) // 2, (1 - q) / 2, 1 << N
    weight = [bin(x).count("1") for x in range(S)]
    side = [w > h for w in weight]
    dist = [N - w if s else w for w, s in zip(weight, side)]
    image = [0] * S
    for s in (False, True):
        members = sorted((x for x in range(S) if side[x] == s), key=lambda x: (dist[x], x))
        for j, x in enumerate(members):
            image[x] = members[j >> kp]
    flips = np.array([[bin(x ^ y).count("1") for y in range(S)] for x in range(S)])
    noise = p ** flips * (1 - p) ** (N - flips)
    P = noise[image]                                    # row x: compress x, then apply noise
    cross = np.array([P[x][[y for y in range(S) if side[y] != side[x]]].sum() for x in range(S)])
    A = P.T - np.eye(S)
    A[-1] = 1.0
    b = np.zeros(S)
    b[-1] = 1.0
    pi = np.linalg.solve(A, b)
    return float(pi @ cross)


@unittest.skipUnless(AVAILABLE, "optional NumPy/SciPy/mpmath dependencies not installed")
class WorstCaseChainTests(unittest.TestCase):
    def test_table_s1_bounds(self):
        expected = {5: {7: 2.549e-3, 11: 1.292e-3, 15: 5.649e-4, 17: 3.353e-4},
                    6: {7: 3.018e-4, 11: 2.20e-4, 15: 4.814e-5, 17: 3.207e-5}}
        for k, rows in expected.items():
            for N, value in rows.items():
                with self.subTest(k=k, N=N):
                    r = cm.worst_case_rate(N, k - 3, 0.9)
                    self.assertTrue(r["converged"] and r["monotone"])
                    self.assertAlmostEqual(r["pN"] / value, 1.0, delta=1e-3)
        self.assertEqual(cm.depth_from_rate(cm.worst_case_rate(17, 2, 0.9)["pN"]), 1476)

    def test_worst_image_dominates_true_compression(self):
        for N, kp in ((7, 1), (9, 2), (11, 3)):
            c = cm.worst_image(N, kp)
            self.assertTrue(all(c[d] <= d for d in range(len(c))))
            self.assertTrue(all(c[d] <= c[d + 1] for d in range(len(c) - 1)))
            img, side, dist = cm.compression_map(N, kp)
            self.assertTrue(np.all(side[img] == side))               # compression never changes the side
            self.assertTrue(np.all(dist[img] <= np.array(c)[dist]))   # and lands within the worst image

    def test_disagreement_law_matches_enumeration(self):
        N, p = 5, 0.05
        for c in range(0, 3):
            law = cm.disagreement_law(N, c, p)
            ref = np.zeros(N + 1)
            for flips in product((0, 1), repeat=N):
                prob = math.prod(p if f else 1 - p for f in flips)
                nu = sum(1 - f for f in flips[:c]) + sum(flips[c:])   # first c bits disagree before noise
                ref[nu] += prob
            np.testing.assert_allclose(law, ref, rtol=1e-12, atol=1e-16)


@unittest.skipUnless(AVAILABLE, "optional NumPy/SciPy/mpmath dependencies not installed")
class TrueDynamicsTests(unittest.TestCase):
    def test_full_register_rate_matches_dense_solve(self):
        for q, k, N in ((0.9, 5, 7), (0.7, 5, 7), (0.5, 4, 7), (0.9, 6, 7), (0.9, 4, 5)):
            with self.subTest(q=q, k=k, N=N):
                self.assertAlmostEqual(cm.full_register_rate(N, k - 3, q)["rate"] / dense_true_rate(N, k - 3, q),
                                       1.0, delta=1e-10)

    def test_true_rate_never_exceeds_bound(self):
        for q in (0.5, 0.7, 0.9):
            for k in (4, 5, 6):
                for N in (7, 9, 11):
                    with self.subTest(q=q, k=k, N=N):
                        true = cm.full_register_rate(N, k - 3, q)
                        self.assertTrue(true["converged"])
                        self.assertLessEqual(true["rate"], cm.worst_case_rate(N, k - 3, q)["pN"] * (1 + 1e-9))


@unittest.skipUnless(AVAILABLE, "optional NumPy/SciPy/mpmath dependencies not installed")
class TheoremTests(unittest.TestCase):
    def test_theorem_1_iii_values(self):
        self.assertEqual(cm.theorem_bound(4, 0.9)["W"], 10)
        self.assertEqual(cm.theorem_bound(5, 0.9)["W"], 949)
        self.assertEqual(cm.theorem_bound(6, 0.9)["W"], 199204)

    def test_rates(self):
        self.assertAlmostEqual(cm.lower_rate(0.9), 10.3777, places=4)
        self.assertAlmostEqual(cm.upper_rate(0.9), 22.4377, places=4)
        self.assertAlmostEqual(cm.copies_rate(0.9), 1.19796, places=5)
        for q in np.linspace(0.05, 0.95, 19):
            self.assertLessEqual(cm.copies_rate(q), cm.lower_rate(q))
            self.assertLessEqual(cm.lower_rate(q), cm.upper_rate(q))

    def test_ceiling_is_optimum_of_general_form_and_never_looser(self):
        for q in (0.3, 0.5, 0.7, 0.9):
            for k in (1, 2, 5, 13, 40):
                L = cm.log2_inv_delta(k, q)
                grid = min(cm.log2_inv_delta_general(k, q, s, e * (1 - q * q))
                           for s in np.linspace(1.001, 2.0, 400) for e in np.linspace(0.002, 0.998, 400))
                self.assertLessEqual(L, grid * (1 + 1e-12))
                self.assertLess(grid / L - 1, 1e-3)
                self.assertAlmostEqual(cm.log2_inv_delta_general(k, q, 2.0, 1 - q),
                                       (1 + 4 * q) / (1 - q) + q * (1 + q * q) / ((1 - q) * (1 - q * q)) * k)
                self.assertLessEqual(L, cm.log2_inv_delta_general(k, q, 2.0, 1 - q))

    def test_register_size_bound(self):
        """Theorem S12: the bound (S17) holds for every number of steps, needs a large enough register, and approaches the
        exact rate when the register grows faster than k."""
        for N, k, q in ((201, 4, 0.5), (401, 8, 0.5), (401, 13, 0.5), (301, 8, 0.7), (1001, 5, 0.9)):
            with self.subTest(N=N, k=k, q=q):
                exact = cm.crossing_probabilities(N, k - 3, q, 40)
                self.assertTrue(np.all(np.log2(exact) <= cm.register_bounds(N, k, q, 40)))
                self.assertTrue(np.all(np.diff(exact) <= 1e-12 * exact[1:]))
                self.assertAlmostEqual(cm.crossing_probabilities(N, k - 3, q, 400)[-1] / cm.worst_case_rate(N, k - 3, q)["pN"],
                                       1.0, delta=1e-9)
        for N, k, q in ((400, 4, 0.5), (15, 4, 0.5), (401, 3, 0.5)):
            with self.assertRaises(ValueError):
                cm.register_bounds(N, k, q, 5)
        for q in (0.5, 0.9):
            reached = []
            for k in (10 ** 4, 10 ** 5, 10 ** 6, 10 ** 7):         # N = 2 k^(3/2) + 1: the relative error falls to zero
                bound = -cm.register_bounds(2 * int(k ** 1.5) + 1, k, q, 300).min()
                reached.append(bound / (k * cm.lower_rate(q)))
            self.assertTrue(all(a < b < 1 for a, b in zip(reached, reached[1:])), reached)
            self.assertGreater(reached[-1], 0.98)

    def test_compression_inequality(self):
        """T(y)^2 - y^2 >= T(0)^2, with PhiBar(T(y)) = 2^-k' PhiBar(y), on a small grid."""
        for kp in range(1, 6):
            def T(y):
                target = log_ndtr(-y) - kp * math.log(2)
                return brentq(lambda z: log_ndtr(-z) - target, y, y + 20)
            T0 = T(0.0)
            for y in np.linspace(0.0, 6.0, 61):
                self.assertGreaterEqual(T(y) ** 2 - y * y - T0 ** 2, -1e-9)


if __name__ == "__main__":
    unittest.main()
