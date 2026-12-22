"""Random-instance tests of the operator inequalities behind the upper bounds (Supplemental Secs. II, III, VII, and IX).

Run from paper/prl-source/checks:  python3 verify_inequalities.py        (about half a minute)
scripts/reproduce_paper.py runs this file with runpy and asserts on the dict d["slack"].

Every entry of "slack" is the smallest value of (larger side) - (smaller side) over all instances, in bits unless
noted, so it must not be negative beyond rounding.  A violation would refute a step; the absence of violations is
numerical evidence, not a proof.  Instances: n = 1..4 qubits, random Haar unitaries, random input states of every
rank, positive operators G and tests M with spectra spread over up to 12 orders of magnitude, diagonal and
non-diagonal, and noise 0.05 <= q <= 0.99.  Precision: float64/complex128.  Randomness: NumPy PCG64, SEED below.
Here r = q^2, which the paper calls x.

  king         Eq. (S1)   |N G|_s <= |G|_{1+r(s-1)}, 1 < s <= 4
  reverse      Eq. (S2)   |N G|_a >= |G|_c, 1-c = r(1-a)
  two_function Eq. (S3)   tau[M N(G)] >= |M|_eta |G|_c, (1-eta)(1-c) = r
  budget_low   Lemma S1   tau(E G)^p >= 2^{-b(1-p)} tau G^p, 0 < p < 1, for injections and for amplitude damping
  budget_high  Lemma S1   tau(E G)^p <= 2^{b(p-1)} tau G^p, 1 <= p <= 2
  cap_purity   Lemma S2   n - S_2(rho_t) <= 2 r b/(1-r) + theta^t n along random trajectories from pure states
  cap_entropy  Lemma S2   n - S(rho_t) <= r b/(1-r) + r^t n along the same trajectories
  block        Prop. S3   tau[M Psi(G)] >= 2^{-1/eta - b Lambda} |G|_{p_m} with the factor |M|_eta instead of 2^{-1/eta}
  contraction  Thm. S4    D' <= (1 - delta) D after a common block, for pairs of states with |d rho|_2 <= P (absolute)
  size         Prop. S6   distance after L common steps <= (1-w)^L, w = (1-q)^{n-k}, and D_{t+5} <= (1-w)^4 D_t (absolute)
  strong_noise ---        not used in the current text: distance after L common layers of two-qubit gates <= [2 ln 2 (2q)^L k r/(1-r)]^(1/2) for q < 1/2,
                          any number of qubits (absolute; plus the transient r^t n of the entropy after t = 8 steps)
  information  Eq. (6)    I(last 5 inputs : rho_t) <= k r/(1-r) for independent, unbiased input bits
  capacity     Sec. VII   sum over delays of the largest squared correlation that any measurement on one copy reaches
                          <= 2 ln 2 k r/(1-r), for the same systems (absolute)
  choi         Sec. IX    T = [M - (1-q_M) D_0]/q_M has a Choi matrix >= 0 for random unital M (absolute)
  axis         ---        not used in the current text: largest singular value s_M of the action of M on Bloch vectors <= q_M (absolute)
  period       Sec. IX    Eqs. (S1)-(S3) and Prop. S3 for injections every P = 2..4 steps, with r^P in place of r
  bias         Sec. IX    Pauli noise with 0 < p_X = p_Y <= p_I, p_Z contains D_q with q = 1 - 4 p_X, and a bit in the
                          computational basis flips with probability (1-q)/2, as under D_q (absolute)
"""
import math

import numpy as np

SEED = 20261221
rng = np.random.default_rng(SEED)


def haar(d):
    Q, R = np.linalg.qr(rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d)))
    return Q * (np.diag(R) / abs(np.diag(R)))


def one_qubit_map(X, n, i, kraus):
    """Applies a one-qubit channel, given by Kraus operators, to qubit i of an operator on n qubits."""
    T = X.reshape([2] * (2 * n))
    out = np.zeros_like(T, dtype=complex)
    for K in kraus:
        Y = np.moveaxis(np.tensordot(K, T, axes=(1, i)), 0, i)
        out += np.moveaxis(np.tensordot(K.conj(), Y, axes=(1, n + i)), 0, n + i)
    return out.reshape(X.shape)


PAULI = [np.eye(2), np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1])]


def noise(X, q, n):
    kraus = [math.sqrt((1 + 3 * q) / 4) * PAULI[0]] + [math.sqrt((1 - q) / 4) * P for P in PAULI[1:]]
    for i in range(n):
        X = one_qubit_map(X, n, i, kraus)
    return X


def damping(X, gamma, n):
    kraus = [np.diag([1, math.sqrt(1 - gamma)]), np.array([[0, math.sqrt(gamma)], [0, 0]])]
    for i in range(n):
        X = one_qubit_map(X, n, i, kraus)
    return X


def spectrum(X):
    return np.clip(np.linalg.eigvalsh((X + X.conj().T) / 2), 0, None)


def nrm(X, p):
    return float(np.mean(spectrum(X) ** p) ** (1 / p))


def state(d, rank=None):
    r = rank or int(rng.integers(1, d + 1))
    A = rng.normal(size=(d, r)) + 1j * rng.normal(size=(d, r))
    A = A @ A.conj().T
    return A / np.trace(A).real


def positive(d):
    """Random G >= 0 with tau G = 1."""
    kind = rng.integers(3)
    if kind == 0:
        return d * state(d)
    w = np.exp(rng.normal(size=d) * rng.uniform(0, 7))
    V = haar(d) if kind == 1 else np.eye(d)
    G = (V * (w / w.mean())) @ V.conj().T
    return G


def test(d):
    """Random 0 <= M <= I with tau M >= 1/2."""
    w = rng.uniform(size=d) ** rng.uniform(0, 6)
    w = w / w.max() if rng.random() < 0.5 else np.round(w)
    w = 1 - w if w.mean() < 0.5 else w
    V = haar(d) if rng.random() < 0.5 else np.eye(d)
    return (V * w) @ V.conj().T


def injection(X, k, n, sigma=None, U=None):
    dk, dr = 2 ** k, 2 ** (n - k)
    red = np.einsum("aiaj->ij", X.reshape(dk, dr, dk, dr))
    U = haar(2 ** n) if U is None else U
    return U @ np.kron(state(dk) if sigma is None else sigma, red) @ U.conj().T


def distance(a, b):
    return 0.5 * float(np.abs(np.linalg.eigvalsh(a - b)).sum())


slack = {}


def record(name, value):
    slack[name] = min(slack.get(name, math.inf), float(value))


INSTANCES = 3000
for _ in range(INSTANCES):
    n = int(rng.integers(1, 5))
    k = int(rng.integers(1, n + 1))
    d, q = 2 ** n, rng.uniform(0.05, 0.99)
    r = q * q
    G, M = positive(d), test(d)
    NG = noise(G, q, n)
    s = 1 + rng.uniform(0, 1) ** 2 * 3
    record("king", math.log2(nrm(G, 1 + r * (s - 1)) / nrm(NG, s)))
    a = rng.uniform(0.03, 0.97)
    record("reverse", math.log2(nrm(NG, a) / nrm(G, 1 - r * (1 - a))))
    eta = rng.uniform(0.03, 0.97) * (1 - r)
    record("two_function", math.log2(np.trace(M @ NG).real / d / nrm(M, eta) / nrm(G, 1 - r / (1 - eta))))
    # budgets: an injection (b = k) and amplitude damping of all qubits (b = n log2(1 + gamma))
    gamma = rng.uniform(0, 1)
    for E, b in ((injection(G, k, n), k), (damping(G, gamma, n), n * math.log2(1 + gamma))):
        record("budget_low", math.log2(np.mean(spectrum(E) ** a) / np.mean(spectrum(G) ** a)) + b * (1 - a))
        p = 1 + rng.uniform(0, 1)
        record("budget_high", math.log2(np.mean(spectrum(G) ** p) / np.mean(spectrum(E) ** p)) + b * (p - 1))
    # a block of m steps
    m = int(rng.integers(1, 6))
    X = G
    for _step in range(m):
        X = noise(injection(X, k, n), q, n)
    lam = sum(r ** j / (1 - eta - r ** j) for j in range(1, m + 1))
    record("block", math.log2(np.trace(M @ X).real / d / nrm(M, eta) / nrm(G, 1 - r ** m / (1 - eta))) + k * lam)

# trajectories from pure states, and the contraction of pairs of states that already obey the cap on the purity
for _ in range(400):
    n = int(rng.integers(2, 5))
    k = int(rng.integers(1, n))
    d, q = 2 ** n, rng.uniform(0.2, 0.98)
    r = q * q
    theta = 2 * r / (1 + r)
    rho, rhp = state(d, 1), state(d, 1)
    for t in range(1, 13):
        U, sig = haar(d), state(2 ** k, int(rng.integers(1, 3)))
        rho = noise(injection(rho, k, n, sig, U), q, n)
        sig2 = sig if t > 6 else state(2 ** k, 1)            # different inputs first, then a common continuation
        rhp = noise(injection(rhp, k, n, sig2, U), q, n)
        w = spectrum(rho)
        w = w[w > 1e-300]
        record("cap_purity", 2 * r * k / (1 - r) + theta ** t * n - (n + math.log2(float((w ** 2).sum()))))
        record("cap_entropy", r * k / (1 - r) + r ** t * n - (n + float((w * np.log2(w)).sum())))
        if t == 7:
            D7 = distance(rho, rhp)                          # after the first common step
    w = (1 - q) ** (n - k)                                   # here L = 6 common steps, t = 7..12
    record("size", (1 - w) ** 6 - distance(rho, rhp))
    record("size", (1 - w) ** 4 - distance(rho, rhp) / max(D7, 1e-300))
    # contraction: a common block of m steps, optimal test, explicit delta with the actual purities of the two states
    m, eta = int(rng.integers(1, 5)), rng.uniform(0.05, 0.95) * (1 - r)
    r1, r2 = noise(injection(state(d, 1), k, n), q, n), noise(injection(state(d, 1), k, n), q, n)
    D, P = distance(r1, r2), max(nrm(d * r1, 2), nrm(d * r2, 2))
    a_m = 2 * r ** m / (1 - eta - r ** m)
    log2_inv = 1 / eta + k * sum(r ** j / (1 - eta - r ** j) for j in range(1, m + 1)) + a_m * math.log2(P / D)
    for _step in range(m):
        U, sig = haar(d), state(2 ** k)
        r1, r2 = noise(injection(r1, k, n, sig, U), q, n), noise(injection(r2, k, n, sig, U), q, n)
    record("contraction", (1 - 2.0 ** -log2_inv) - distance(r1, r2) / D)

# strong noise: layers of random two-qubit gates on random disjoint pairs, different pasts, then L common steps
def gate_layer(n):
    U = np.eye(1)
    for size in [2] * (n // 2) + [1] * (n % 2):
        U = np.kron(U, haar(2 ** size))
    order, x = rng.permutation(n), np.arange(2 ** n)
    y = sum(((x >> int(order[i])) & 1) << i for i in range(n))
    return U[np.ix_(y, y)]


for _ in range(300):
    n = int(rng.integers(2, 5))
    k = int(rng.integers(1, n))
    q = rng.uniform(0.1, 0.49)
    r = q * q
    pair = [state(2 ** n, 1), state(2 ** n, 1)]
    for _step in range(8):
        pair = [noise(injection(X, k, n, state(2 ** k, 1), gate_layer(n)), q, n) for X in pair]
    for L in range(1, 5):
        U, sig = gate_layer(n), state(2 ** k, 1)
        pair = [noise(injection(X, k, n, sig, U), q, n) for X in pair]
        deficit = r * k / (1 - r) + r ** 8 * n
        record("strong_noise", math.sqrt(2 * math.log(2) * (2 * q) ** L * deficit) - distance(*pair))

# information and linear capacity for independent, unbiased input bits: random systems and shift registers.  With
# delta = (E[rho_t|u=1] - E[rho_t|u=0])/2 in the eigenbasis of the mean state, eigenvalues w, the best measurement on one
# copy has the squared correlation sum_ij 2 |delta_ij|^2/(w_i + w_j) with the input (symmetric logarithmic derivative).
tight = {"information": 0.0, "capacity": 0.0}               # largest ratio to the bound; the tests can fail only if it is O(1)
for trial in range(60):
    shift = trial < 6
    n = 4 if shift else int(rng.integers(2, 5))
    k = 1 if shift else int(rng.integers(1, n))
    d, q = 2 ** n, [0.05, 0.2, 0.35, 0.5, 0.6, 0.7][trial] if shift else rng.uniform(0.2, 0.9)
    cap = k * q * q / (1 - q * q)
    if shift:                                                # qubit i moves to i + 1, the last one leaves with the input
        U = [np.eye(d)[[int(np.binary_repr(x, n)[1:] + np.binary_repr(x, n)[0], 2) for x in range(d)]]] * 2
        sig = [np.diag([1.0, 0.0]), np.diag([0.0, 1.0])]
    else:
        U = [haar(d), haar(d)] if rng.random() < 0.5 else [haar(d)] * 2
        sig = [state(2 ** k, 1), state(2 ** k, 1)]
    step = lambda X, u: noise(injection(X, k, n, sig[u], U[u]), q, n)
    mean = np.eye(d) / d
    for _step in range(400):
        new = (step(mean, 0) + step(mean, 1)) / 2
        if np.abs(new - mean).max() < 1e-14:
            break
        mean = new
    w, V = np.linalg.eigh(mean)
    delta, capacity = (step(mean, 1) - step(mean, 0)) / 2, 0.0
    while True:
        gain = float((2 * np.abs(V.conj().T @ delta @ V) ** 2 / (w[:, None] + w)).sum())
        capacity += gain
        if gain < 1e-10:
            break
        delta = (step(delta, 0) + step(delta, 1)) / 2        # traceless, so the noise acts linearly
    record("capacity", 2 * math.log(2) * cap - capacity)
    states = [mean]
    for _step in range(5):
        states = [step(X, u) for X in states for u in (0, 1)]
    entropy = lambda X: -float(sum(x * math.log2(x) for x in spectrum(X) if x > 1e-300))
    info = entropy(mean) - float(np.mean([entropy(X) for X in states]))
    record("information", cap - info)
    tight = {"information": max(tight["information"], info / cap),
             "capacity": max(tight["capacity"], capacity / (2 * math.log(2) * cap))}

# factorization of unital qubit channels with a positive definite Choi matrix
for _ in range(2000):
    p = rng.dirichlet(np.ones(4))
    A, B = haar(2), haar(2)
    kraus = [math.sqrt(x) * A @ P @ B for x, P in zip(p, PAULI)]             # every unital qubit channel has this form
    omega = sum(np.outer(K.reshape(-1), K.reshape(-1).conj()) for K in kraus)
    qM = 1 - 2 * np.linalg.eigvalsh(omega)[0]
    record("choi", np.linalg.eigvalsh((omega - (1 - qM) * np.eye(4) / 2) / qM)[0])
    record("choi", 1e-12 - abs((1 - qM) - 4 * p.min()))                     # 1 - q_M = 4 min p for Pauli noise
    bloch = [[np.trace(P @ sum(K @ Q @ K.conj().T for K in kraus)).real / 2 for Q in PAULI[1:]] for P in PAULI[1:]]
    record("axis", qM - np.linalg.svd(np.array(bloch), compute_uv=False)[0])
    # noise biased toward dephasing
    flip = rng.uniform(1e-3, 0.2499)
    pz = rng.uniform(flip, 1 - 3 * flip)
    kraus = [math.sqrt(x) * P for x, P in zip((1 - 2 * flip - pz, flip, flip, pz), PAULI)]
    omega, qb = sum(np.outer(K.reshape(-1), K.reshape(-1).conj()) for K in kraus), 1 - 4 * flip
    record("bias", np.linalg.eigvalsh((omega - (1 - qb) * np.eye(4) / 2) / qb)[0])
    record("bias", 1e-12 - abs(sum(K @ np.diag([1, 0]) @ K.conj().T for K in kraus)[1, 1].real - (1 - qb) / 2))

# rare refreshing: P layers of noise with random unitaries in between obey the inequalities with r^P in place of r
rng = np.random.default_rng(SEED + 1)                        # new generator, so that the instances above stay the same
for _ in range(1500):
    n, P = int(rng.integers(1, 4)), int(rng.integers(2, 5))
    k, m = int(rng.integers(1, n + 1)), int(rng.integers(1, 4))
    d, q = 2 ** n, rng.uniform(0.3, 0.98)
    rP = q ** (2 * P)
    G, M, s, a = positive(d), test(d), 1 + 3 * rng.uniform(0, 1) ** 2, rng.uniform(0.03, 0.97)
    eta = rng.uniform(0.03, 0.97) * (1 - rP)

    def period(X):
        for step_ in range(P):
            U = haar(d) if step_ else np.eye(d)              # the injection already contains the first unitary
            X = noise(U @ X @ U.conj().T, q, n)
        return X
    NG = period(G)
    record("period", math.log2(nrm(G, 1 + rP * (s - 1)) / nrm(NG, s)))
    record("period", math.log2(nrm(NG, a) / nrm(G, 1 - rP * (1 - a))))
    record("period", math.log2(np.trace(M @ NG).real / d / nrm(M, eta) / nrm(G, 1 - rP / (1 - eta))))
    X = G
    for _period in range(m):
        X = period(injection(X, k, n))
    lam = sum(rP ** j / (1 - eta - rP ** j) for j in range(1, m + 1))
    record("period", math.log2(np.trace(M @ X).real / d / nrm(M, eta) / nrm(G, 1 - rP ** m / (1 - eta))) + k * lam)

d = dict(slack=slack, seed=SEED, instances=INSTANCES, largest_ratio_to_bound=tight)
if __name__ == "__main__":
    print("smallest slack over all random instances (must not be negative beyond rounding):")
    for name, value in slack.items():
        print(f"  {name:13s} {value: .3e}")
    print("largest ratio to the bound:", {name: round(value, 3) for name, value in tight.items()})
    assert min(slack.values()) > -1e-9, "an inequality is violated"
