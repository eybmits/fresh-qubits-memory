"""Fast checks of the noisy-gate memory of Theorem 2 (paper/prl-source/sim/noisy_gates.py).

The simulation treats data qubits as classical bits and the two fresh qubits of a vote as a 4 x 4 density matrix.  The
main test compares this with an independent density-matrix calculation of the complete vote: three parents and two fresh
qubits, seven layers of two-qubit gates, depolarizing noise on all five qubits after every layer.  The checks need NumPy
and are skipped without it."""

import importlib.util
from itertools import permutations, product
from pathlib import Path
import sys
import unittest

AVAILABLE = importlib.util.find_spec("numpy") is not None
if AVAILABLE:
    import numpy as np

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "paper" / "prl-source" / "sim"))
    import noisy_gates as ng

    X, Z = np.array([[0, 1], [1, 0]], complex), np.diag([1.0, -1.0]).astype(complex)


def on(op, qubits, n):
    """The operator op on the listed qubits (first qubit = most significant bit), identity elsewhere."""
    d, m = 2 ** n, len(qubits)
    out = np.zeros((d, d), complex)
    for col in range(d):
        bits = [(col >> (n - 1 - i)) & 1 for i in range(n)]
        a = int("".join(str(bits[i]) for i in qubits), 2)
        for b in range(2 ** m):
            new = list(bits)
            for j, i in enumerate(qubits):
                new[i] = (b >> (m - 1 - j)) & 1
            out[int("".join(map(str, new)), 2), col] += op[b, a]
    return out


def depolarize(rho, q, n, qubits):
    for i in qubits:
        paulis = [on(P, [i], n) for P in (X, 1j * X @ Z, Z)]
        rho = (1 + 3 * q) / 4 * rho + (1 - q) / 4 * sum(P @ rho @ P.conj().T for P in paulis)
    return rho


def exact_vote(parents, q, w0, w1):
    """Probability that the new data qubit is 1, from the density matrix of parents 0, 1, 2 and fresh qubits z1, z0 = 3, 4."""
    n = 5
    rho = np.array([[1.0 + 0j]])
    for b in parents:
        rho = np.kron(rho, np.diag([1.0 - b, b]))
    for w in (w1, w0):                                               # |+> after w layers of noise
        rho = np.kron(rho, (np.eye(2) + q ** w * X) / 2)
    F = np.array([[1j ** (c * z) / 2 for c in range(4)] for z in range(4)])          # |c^> = (1/2) sum_z i^(cz) |z>
    for a in range(3):
        for qubit, phase in ((4, 1j), (3, -1.0)):                    # i^(x z0), then (-1)^(x z1)
            G = on(np.diag([1, 1, 1, phase]).astype(complex), [a, qubit], n)
            rho = depolarize(G @ rho @ G.conj().T, q, n, range(n))
    G = on(F.conj().T, [3, 4], n)
    rho = depolarize(G @ rho @ G.conj().T, q, n, range(n))
    return float(np.real(np.trace(on(np.diag([0.0, 1.0]).astype(complex), [3], n) @ rho)))       # the high digit


@unittest.skipUnless(AVAILABLE, "optional NumPy dependency not installed")
class NoisyVoteTests(unittest.TestCase):
    def test_noiseless_vote_is_the_majority(self):
        for bits in product((0, 1), repeat=3):
            self.assertAlmostEqual(exact_vote(bits, 1.0, 3, 5), float(sum(bits) >= 2), places=12)

    def test_classical_treatment_of_the_parents_is_exact(self):
        for q, w0, w1 in ((0.95, 2, 3), (0.8, 1, 4)):
            table = ng.vote_table(q, w0, w1)
            for parents in ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 1, 1)):
                total = 0.0
                for flips in product((0, 1), repeat=6):              # bits of the parents in the six reading layers
                    prob, index = 1.0, 0
                    for a in range(3):
                        before = (1 - q ** (2 * a)) / 2              # flipped before the first reading
                        prob *= before if flips[2 * a] else 1 - before
                        between = (1 - q) / 2                        # flipped between the two readings
                        prob *= between if flips[2 * a + 1] else 1 - between
                        first = parents[a] ^ flips[2 * a]
                        index |= first << (2 * a) | (first ^ flips[2 * a + 1]) << (2 * a + 1)
                    total += prob * table[index]
                self.assertAlmostEqual(total, exact_vote(parents, q, w0, w1), places=12)

    def test_sampled_chain_against_exact_enumeration(self):
        # one generation of N = 3 data qubits, enumerated over all wirings and all flips of the data
        nu, k, N = 0.1, 2, 3
        q, tau_a = 1 - nu, 3                                         # tau_a = ceil(2N/k)
        table = np.array([ng.vote_table(q, tau_a - 2 * i // k, tau_a - (2 * i + 1) // k) for i in range(N)])
        bits = np.array(list(product((0, 1), repeat=N)))
        def flips(p):
            d = np.array([[np.sum(x != y) for y in bits] for x in bits])
            return p ** d * (1 - p) ** (N - d)
        layer = flips(nu / 2)
        # one round: register x before, z after; y = the pairs (first reading, second reading) of the three votes
        one = np.zeros((8, 8, 64))
        for pi in permutations(range(N)):
            for x in range(8):
                for m in range(8):
                    y = sum((bits[x][pi[i]] + 2 * bits[m][pi[i]]) * 4 ** i for i in range(N))
                    one[x, :, y] += layer[x, m] * layer[m] / 6
        pairs = np.einsum("wx,xya,yzb,zc->wabc", flips((1 - q ** tau_a) / 2), one, one, one.sum(1), optimize=True)
        digit = (np.arange(64)[:, None] // 4 ** np.arange(N)) % 4    # pair of vote i in y
        a, b, c = np.meshgrid(*[np.arange(64)] * 3, indexing="ij")
        ones = np.zeros((4, 64, 64, 64))
        ones[0] = 1.0
        for i in range(N):                                           # number of votes that return 1
            p = table[i][digit[a, i] + 4 * digit[b, i] + 16 * digit[c, i]]
            ones = ones * (1 - p) + np.concatenate([np.zeros((1, 64, 64, 64)), ones[:-1]]) * p
        exact = np.einsum("wabc,vabc->wv", pairs, ones)
        weight = bits.sum(1)
        for w in range(N + 1):                                       # the positions of the wrong bits do not matter
            rows = exact[weight == w]
            np.testing.assert_allclose(rows, np.broadcast_to(rows[0], rows.shape), atol=1e-12)
        samples = 200000
        tau, counts = ng.transitions(nu, k, N, samples, np.random.default_rng(3))
        self.assertEqual(tau, tau_a + 7)
        for w in range(2):
            p = exact[weight == w][0]
            self.assertLess(np.max(np.abs(counts[w] / samples - p) / np.sqrt(p * (1 - p) / samples)), 4.5)

    def test_corruption_rule_under_injected_faults(self):
        checked, violations = ng.fault_injection(trials=60, seed=5)
        self.assertGreater(checked, 100)
        self.assertEqual(violations, 0)

    def test_constants_of_theorem_2(self):
        self.assertGreater(ng.VARKAPPA, 0.0132)
        for nu in (1e-4, 7.3e-5, 1e-5, 3.1e-7):
            for k in (1, 2, 3, 7, 50):
                tau, N, exponent = ng.theorem_exponent(nu, k)
                self.assertGreaterEqual(tau, 48)
                self.assertGreaterEqual(exponent, 2.5e-5 * k / nu)
                self.assertLessEqual(3 * N + k, 0.0075 * k / nu)

    def test_random_wiring_bound(self):
        # Lemma on random wiring: for S of size alpha N, P(A inside T(S)) <= (3 alpha^2)^|A|; here |A| = 1 and 2 exactly
        N, s = 8, 3
        rng = np.random.default_rng(2)
        alpha, trials = s / N, 200000
        hit = np.zeros((trials, 2), int)
        for a in range(3):
            order = np.argsort(rng.random((trials, N)), axis=1)      # independent uniformly random permutations
            hit += order[:, :2] < s
        one, two = (hit[:, 0] >= 2).mean(), ((hit >= 2).all(1)).mean()
        self.assertLess(one, 3 * alpha ** 2)
        self.assertAlmostEqual(one, 3 * alpha ** 2 * (1 - alpha) + alpha ** 3, delta=0.005)
        self.assertLess(two, (3 * alpha ** 2) ** 2)


if __name__ == "__main__":
    unittest.main()
