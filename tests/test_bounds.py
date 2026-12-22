"""Checks of the calculator for the memory limit (src/fresh_qubits_memory/bounds.py).

Reference values are the numbers printed in Table S1 and in the Letter, independent formulas, and, if NumPy and SciPy are
installed, the paper's own script exact_rate.py."""

import contextlib
import importlib.util
import io
import json
import math
from pathlib import Path
import sys
import unittest

from fresh_qubits_memory import bounds

AVAILABLE = all(importlib.util.find_spec(name) is not None for name in ("numpy", "scipy"))

# Table S1 at eps = 0.01 and k = 1, 2, 5, 10, 100: upper bound, k Lambda, Theorem S7
TABLE = {0.5: ((7.5, 8.4, 10.9, 14.3, 62.5), (0.4, 0.8, 2.1, 4.2, 42.1), (None, None, None, 1.9, 39.4)),
         0.9: ((33.5, 48.8, 89.7, 153, 1168), (10.4, 20.8, 51.9, 104, 1038), (2.0, 8.8, 33.7, 80.3, 996)),
         0.99: ((402, 678, 1452, 2686, 23655), (223, 447, 1117, 2233, 22334), (72.2, 212, 746, 1750, 21469))}


class BoundsTests(unittest.TestCase):
    def test_table_s1(self):
        for q, (upper, leading, lower) in TABLE.items():
            for k, up, lead, low in zip((1, 2, 5, 10, 100), upper, leading, lower):
                with self.subTest(q=q, k=k):
                    scale = 10 if up < 100 else 1
                    self.assertEqual(math.ceil(bounds.log2_upper_bound(q, k, 0.01) * scale) / scale, up)
                    self.assertEqual(round(k * bounds.exact_rate(q), 1 if lead < 100 else 0), lead)
                    value = bounds.log2_lower_bound(q, k, 0.01)
                    if low is None:
                        self.assertIsNone(value)
                    else:
                        scale = 10 if low < 100 else 1
                        self.assertEqual(math.floor(value * scale) / scale, low)

    def test_rate_is_the_divisor_sum(self):
        for q in (0.3, 0.5, 0.9):
            series = math.fsum(sum(n % j == 0 for j in range(1, n + 1)) * q ** (2 * n) for n in range(1, 400))
            self.assertAlmostEqual(bounds.exact_rate(q) / series, 1.0, places=10)

    def test_every_free_parameter_gives_a_larger_bound(self):
        # Theorem S4 written out for single choices of m and eta: the calculator may not lie above any of them
        for q, k, eps in ((0.5, 1, 0.3), (0.9, 3, 0.01), (0.97, 20, 1e-4)):
            x, value = q * q, bounds.log2_upper_bound(q, k, eps)
            for m in (1, 2, 5, 20, 80):
                for eta in (0.05 * (1 - x), 0.3 * (1 - x), 0.8 * (1 - x)):
                    total = math.fsum(x**j / (1 - eta - x**j) for j in range(1, m + 1))
                    a = 2 * x**m / (1 - eta - x**m)
                    delta = 1 / eta + k * total + a * (k * x / (1 - x) + math.log2(1 / eps))
                    explicit = math.log2(m) + bounds._log2_ceil(delta + math.log2(math.log(1 / eps)))
                    self.assertLessEqual(value, explicit * (1 + 1e-9))

    def test_bounds_never_cross_and_approach_the_rate(self):
        for q in (0.05, 0.5, 0.9, 0.99):
            for eps in (1e-6, 0.01, 0.5, 0.99):
                for k in (1, 2, 7, 40):
                    result = bounds.memory_bounds(q, k, eps)
                    if result.log2_lower is not None:
                        self.assertLessEqual(result.log2_lower, result.log2_upper)
            wide, narrow = (bounds.log2_upper_bound(q, k, 0.01) / k - bounds.log2_lower_bound(q, k, 0.01) / k for k in (1000, 100_000))
            self.assertLess(narrow, wide)
            self.assertLess(narrow, 0.05 * bounds.exact_rate(q) + 1e-3)

    def test_gaussian_tail(self):
        self.assertAlmostEqual(bounds._gaussian_exponent(1), 0.6744897501960817**2 / 2, places=10)      # upper quartile
        for k in (4, 10, 600, 640, 660, 5000):                     # the formula for the tail changes at y = 30, near k = 655
            kappa = bounds._gaussian_exponent(k)                   # phi(y)/y (1 - 1/y^2) < tail < phi(y)/y with y^2 = 2 kappa
            formula = (k + 1) * math.log(2) - math.log(4 * math.pi * kappa) / 2
            self.assertLess(kappa, formula)
            self.assertGreater(kappa, formula + math.log1p(-1 / (2 * kappa)) - 1e-8)

    def test_idle_qubit_and_size(self):
        self.assertEqual(bounds.idle_qubit_depth(0.9, 0.01), 43)
        for q, eps in ((0.5, 0.25), (0.5, 0.2), (0.99, 0.01), (0.1, 0.5)):
            exact = max([0] + [L + 1 for L in range(2000) if q ** (L + 1) > eps])
            self.assertEqual(bounds.idle_qubit_depth(q, eps), exact)
        self.assertTrue(4.6e8 < 2 ** bounds.log2_size_limit(0.9, 8, 0.01) < 4.7e8)      # Sec. III: 4.7e8 steps
        self.assertEqual(round(2 ** bounds.log2_size_limit(0.9, 1, 0.01)), 47)          # Sec. III: 47 steps
        self.assertLess(bounds.memory_bounds(0.9, 5, 0.01, n=8).log2_upper_n, bounds.log2_upper_bound(0.9, 5, 0.01))
        self.assertAlmostEqual(bounds.information_limit(0.9, 1), 4.263, places=3)

    def test_no_claim_without_a_proof_and_outward_rounding(self):
        # at q = 0.05 the state holds 0.0025 bits, so W(0.5) = 0: the calculator may not state a lower bound
        self.assertIsNone(bounds.memory_bounds(0.05, 1, 0.5).log2_lower)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            bounds.main(["--q", "0.05", "--k", "1", "--eps", "0.5"])
        self.assertIn("any size  log2 W <= ", output.getvalue())
        # 8 ln(1/eps) = 37 + 4e-16, so the size limit is 38 steps, although it is 37 in double precision
        self.assertEqual(round(2 ** bounds.log2_size_limit(0.5, 3, 0.009803655035821828)), 38)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            bounds.main(["--q", "0.9", "--k", "1"])
        self.assertIn("at most 4.27 bits", output.getvalue())              # 4.263...

    def test_invalid_input(self):
        for q, k, eps, n in ((1.0, 1, 0.1, None), (0.0, 1, 0.1, None), (0.9, 0, 0.1, None), (0.9, 1, 0.0, None),
                             (0.9, 1, 1.0, None), (0.9, 1.5, 0.1, None), (0.9, 5, 0.1, 5), (0.999999, 1, 0.1, None),
                             (0.9, 10**400, 0.1, None), (0.9, 1, 1e-310, None)):
            with self.subTest(q=q, k=k, eps=eps, n=n), self.assertRaises(ValueError):
                bounds.memory_bounds(q, k, eps, n)

    def test_command_line(self):
        for arguments in (["--q", "0.9", "--k", "5"], ["--q", "0.9", "--k", "5", "--n", "8", "--json"]):
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(bounds.main(arguments), 0)
            if "--json" in arguments:
                self.assertEqual(json.loads(output.getvalue())["n"], 8)
            else:
                self.assertIn("33.7 <= log2 W <= 89.7", output.getvalue())

    @unittest.skipUnless(AVAILABLE, "optional NumPy/SciPy dependencies not installed")
    def test_agrees_with_the_script_of_the_paper(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "paper" / "prl-source" / "sim"))
        import exact_rate

        for q in (0.3, 0.9, 0.99):
            self.assertAlmostEqual(bounds.exact_rate(q) / exact_rate.rate(q), 1.0, places=11)
            for k in (1, 4, 50, 3000):
                stored = exact_rate.log2_ceiling(k, q, 0.01)[0]
                self.assertTrue(stored - 0.02 - 1e-3 * stored < bounds.log2_upper_bound(q, k, 0.01) < stored + 1e-6 * stored)
                lower = exact_rate.log2_lower(k, q, 0.01)
                if lower is not None and lower > 0:
                    self.assertAlmostEqual(bounds.log2_lower_bound(q, k, 0.01) / lower, 1.0, places=5)


if __name__ == "__main__":
    unittest.main()
