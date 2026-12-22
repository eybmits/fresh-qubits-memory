"""Fast checks of the algorithmic-cooling reservoir of Theorems S7 and S10 (paper/prl-source/sim/collective_memory.py).

Exact small reference cases: the worst-case chain reproduces stored finite-register bounds, the true register dynamics
(all 2^N strings) agrees with an independent dense linear solve and never exceeds the worst-case bound, density matrices
of small reservoirs give the quoted memory depths, and Theorem S7 gives the quoted bounds. The checks need NumPy, SciPy
and mpmath (the paper extra) and are skipped without them."""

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


def wrong_bits(x, b, N):
    """Number of bits of the string x that differ from b."""
    ones = bin(x).count("1")
    return N - ones if b else ones


def compress(x, b, N, k):
    """Compression toward b, written from the text: the string at position j // 2^k and the number j mod 2^k."""
    order = sorted(range(1 << N), key=lambda v: (wrong_bits(v, b, N), v ^ (b * ((1 << N) - 1))))
    j = order.index(x)
    return order[j >> k], j % (1 << k)


def dense_true_error(N, k, q):
    """Independent reference: the full transition matrix of the register for a constant input (compression toward 0, then
    independent bit flips), its stationary distribution from a linear solve, and the probability of a wrong majority."""
    p, S = (1 - q) / 2, 1 << N
    order = sorted(range(S), key=lambda v: (wrong_bits(v, 0, N), v))
    image = [0] * S
    for j, x in enumerate(order):
        image[x] = order[j >> k]
    flips = np.array([[bin(x ^ y).count("1") for y in range(S)] for x in range(S)])
    P = (p ** flips * (1 - p) ** (N - flips))[image]         # row x: compress x, then apply noise
    A = P.T - np.eye(S)
    A[-1] = 1.0
    rhs = np.zeros(S)
    rhs[-1] = 1.0
    pi = np.linalg.solve(A, rhs)
    return float(sum(pi[x] for x in range(S) if 2 * wrong_bits(x, 0, N) > N))


def density_matrix_depth(N, k, q, eps, seed=0):
    """Independent reference: Eq. (2) of the Letter with density matrices of all n = N + k qubits (input qubits first), from
    a random pure state.  Number of blank steps until the echo states that stored 0 and 1 are within trace distance eps."""
    n, S, K = N + k, 1 << N, 1 << k
    unitary = {}
    for name in (0, 1, "blank"):
        U = np.zeros((S * K, S * K))
        for v in range(S):                                   # |0^k>|v> -> |j mod 2^k>|v'>
            b = name if name != "blank" else int(2 * bin(v).count("1") > N)
            image, rest = compress(v, b, N, k)
            U[rest * S + image, v] = 1
        free = [row for row in range(S * K) if not U[row].any()]
        for column, row in zip(range(S, S * K), free):       # any completion to a permutation
            U[row, column] = 1
        assert np.array_equal(U @ U.T, np.eye(S * K))
        unitary[name] = U
    fresh = np.zeros((K, K))
    fresh[0, 0] = 1

    def step(rho, name):
        kept = rho.reshape(K, S, K, S).trace(axis1=0, axis2=2)
        rho = unitary[name] @ np.kron(fresh, kept) @ unitary[name].T
        for i in range(n):                                   # rho -> q rho + (1 - q) I/2 (x) Tr_i rho
            t = rho.reshape(1 << i, 2, 1 << (n - 1 - i), 1 << i, 2, 1 << (n - 1 - i))
            mixed = np.einsum("aibcid,jl->ajbcld", t, np.eye(2) / 2)
            rho = (q * t + (1 - q) * mixed).reshape(S * K, S * K)
        return rho

    rng = np.random.default_rng(seed)
    psi = rng.normal(size=S * K) + 1j * rng.normal(size=S * K)
    start = np.outer(psi, psi.conj()) / np.vdot(psi, psi)
    echo = []
    for b in (0, 1):
        rho = start
        for _ in range(400):
            rho = step(rho, b)
        echo.append(rho)

    def distance():
        return 0.5 * float(np.abs(np.linalg.eigvalsh(echo[0] - echo[1])).sum())
    steps = 0
    while distance() > eps:
        echo = [step(rho, "blank") for rho in echo]
        steps += 1
    return steps


@unittest.skipUnless(AVAILABLE, "optional NumPy/SciPy/mpmath dependencies not installed")
class WorstCaseChainTests(unittest.TestCase):
    def test_table_s2_bounds(self):
        expected = {2: {7: 2.5686e-3, 11: 1.2964e-3, 15: 5.9567e-4, 17: 3.5660e-4},
                    3: {7: 3.0797e-4, 11: 2.2006e-4, 15: 4.8175e-5, 17: 3.2405e-5}}
        for k, rows in expected.items():
            for N, value in rows.items():
                with self.subTest(k=k, N=N):
                    r = cm.worst_case_error(N, k, 0.9)
                    self.assertTrue(r["converged"] and r["monotone"])
                    self.assertAlmostEqual(r["pN"] / value, 1.0, delta=1e-3)
        self.assertEqual(cm.depth_from_error(cm.worst_case_error(17, 5, 0.9)["pN"]), 577966)

    def test_worst_image_dominates_true_compression(self):
        for N, k in ((7, 1), (9, 2), (11, 3)):
            c = cm.worst_image(N, k)
            self.assertTrue(all(a <= b for a, b in zip(c, c[1:])))
            self.assertLessEqual(max(c), (N - 1) // 2)               # every compression restores the majority
            maps, majority = cm.compression_maps(N, k)
            x = np.arange(1 << N)
            ones = np.array([bin(v).count("1") for v in x])
            for b, wrong in ((0, ones), (1, N - ones)):
                self.assertTrue(np.all(wrong[maps[b] >> k] <= np.array(c)[wrong]))
            self.assertTrue(np.all(majority[maps["blank"] >> k] == majority))
            for v in range(0, 1 << N, 37):                          # the maps agree with those written from the text
                for b in (0, 1):
                    image, rest = compress(v, b, N, k)
                    self.assertEqual(int(maps[b][v]), (image << k) + rest)

    def test_disagreement_law_matches_enumeration(self):
        N, p = 5, 0.05
        for a in range(0, N + 1):
            law = cm.disagreement_law(N, a, p)
            ref = np.zeros(N + 1)
            for flips in product((0, 1), repeat=N):
                prob = math.prod(p if f else 1 - p for f in flips)
                ref[sum(1 - f for f in flips[:a]) + sum(flips[a:])] += prob       # the first a bits are wrong before noise
            np.testing.assert_allclose(law, ref, rtol=1e-12, atol=1e-16)


@unittest.skipUnless(AVAILABLE, "optional NumPy/SciPy/mpmath dependencies not installed")
class TrueDynamicsTests(unittest.TestCase):
    def test_full_register_error_matches_dense_solve(self):
        for q, k, N in ((0.9, 1, 7), (0.9, 2, 7), (0.7, 2, 7), (0.5, 1, 7), (0.9, 3, 7), (0.9, 1, 5)):
            with self.subTest(q=q, k=k, N=N):
                self.assertAlmostEqual(cm.true_error(N, k, q)["error"] / dense_true_error(N, k, q), 1.0, delta=1e-10)

    def test_true_error_never_exceeds_bound(self):
        for q in (0.5, 0.7, 0.9):
            for k in (1, 2, 3):
                for N in (7, 9, 11):
                    with self.subTest(q=q, k=k, N=N):
                        true = cm.true_error(N, k, q)
                        self.assertTrue(true["converged"])
                        self.assertLessEqual(true["error"], cm.worst_case_error(N, k, q)["pN"] * (1 + 1e-9))

    def test_exact_depths_match_density_matrices(self):
        for N, k, depth in ((3, 1, 166), (3, 2, 315)):
            with self.subTest(N=N, k=k):
                self.assertEqual(cm.exact_depth(N, k, 0.9)["W"], depth)
                self.assertEqual(density_matrix_depth(N, k, 0.9, 0.01), depth)

    def test_exact_depths_exceed_the_guarantee(self):
        for N, k, depth in ((5, 1, 357), (5, 2, 928), (3, 3, 315)):
            with self.subTest(N=N, k=k):
                exact = cm.exact_depth(N, k, 0.9)["W"]
                self.assertEqual(exact, depth)
                self.assertGreaterEqual(exact, cm.depth_from_error(cm.worst_case_error(N, k, 0.9)["pN"]))
        self.assertEqual(cm.exact_depth(3, 2, 0.9, fixed_unitary=True)["W"], 302)       # one permutation for all inputs


@unittest.skipUnless(AVAILABLE, "optional NumPy/SciPy/mpmath dependencies not installed")
class TheoremTests(unittest.TestCase):
    def test_theorem_s7_values(self):
        for k, W in ((1, 5), (2, 474), (3, 99602), (5, 14092103432)):
            self.assertEqual(cm.theorem_bound(k, 0.9)["W"], W)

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
        """Theorem S10: the bound (S13) holds for every number of steps, needs a large enough register, and approaches the
        exact rate when the register grows faster than k."""
        for N, k, q in ((201, 4, 0.5), (401, 8, 0.5), (401, 13, 0.5), (301, 8, 0.7), (1001, 5, 0.9)):
            with self.subTest(N=N, k=k, q=q):
                exact = cm.error_probabilities(N, k, q, 40)
                self.assertTrue(np.all(np.log2(exact) <= cm.register_bounds(N, k, q, 40)))
                self.assertTrue(np.all(np.diff(exact) <= 1e-12 * exact[1:]))
                self.assertAlmostEqual(cm.error_probabilities(N, k, q, 400)[-1] / cm.worst_case_error(N, k, q)["pN"],
                                       1.0, delta=1e-9)
        for N, k, q in ((400, 4, 0.5), (15, 4, 0.5), (401, 1, 0.5)):
            with self.assertRaises(ValueError):
                cm.register_bounds(N, k, q, 5)
        for q in (0.5, 0.9):
            reached = []
            for k in (10 ** 4, 10 ** 5, 10 ** 6, 10 ** 7, 10 ** 8):         # N = 2 k^(3/2) + 1: the relative error falls to zero
                bound = -cm.register_bounds(2 * int(k ** 1.5) + 1, k, q, 300).min()
                reached.append(bound / (k * cm.lower_rate(q)))
            self.assertTrue(all(a < b < 1 for a, b in zip(reached, reached[1:])), reached)
            self.assertGreater(reached[-1], 0.98)

    def test_compression_inequality(self):
        """Lemma S9(i): T(y)^2 - y^2 >= T(0)^2 = 2 kappa_k, with PhiBar(T(y)) = 2^-k PhiBar(y), on a small grid."""
        for k in range(1, 6):
            def T(y):
                target = log_ndtr(-y) - k * math.log(2)
                return brentq(lambda z: log_ndtr(-z) - target, y, y + 20)
            two_kappa = T(0.0) ** 2
            self.assertAlmostEqual(two_kappa, 2 * cm.theorem_bound(k, 0.9)["kappa"], places=9)
            for y in np.linspace(0.0, 6.0, 61):
                self.assertGreaterEqual(T(y) ** 2 - y * y - two_kappa, -1e-9)


if __name__ == "__main__":
    unittest.main()
