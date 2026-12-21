#!/usr/bin/env python3
"""One bit kept by noisy two-qubit gates: simulation and tests of the memory of Theorem 2.

    python3 noisy_gates.py            scans the register sizes, repeats the best ones with more samples and writes
                                      noisy_gates.json (about two minutes on 8 cores)
    python3 noisy_gates.py --check    noiseless vote, corruption rule under injected faults, constants of Theorem 2,
                                      Markov chain against a direct simulation, and a re-run of one stored job

Model.  One time step = k qubits are reinitialized, ONE layer of two-qubit gates acts on disjoint pairs, and every
qubit (idle or not) undergoes depolarizing noise D_q, nu = 1 - q.  No measurement, no feedback.

Memory.  N data qubits hold the bit b, 2N slots collect fresh qubits, n = 3N + k.  One generation has
  tauA = ceil(2N/k) collection layers: k fresh qubits in |+> are swapped into slots, garbage leaves with the input register;
  7 gadget layers: new bit i owns two fresh qubits, which hold a counter c mod 4 in the Fourier basis,
      |c^> = (1/2) sum_z i^(c z) |z>, z = z0 + 2 z1; in round a = 1, 2, 3 the parent x = pi_a(i) adds itself to c by the
      controlled phases i^(x z0) and (-1)^(x z1) (two layers; the parent is only a control); the seventh layer is the
      inverse Fourier transform on the two counter qubits, one two-qubit gate.  The high bit of c is the majority of
      the three parents and becomes data bit i; the old data and the low bits are the garbage of the next generation.
The wiring pi_1, pi_2, pi_3 consists of uniformly random permutations, drawn anew for every generation.

Method.  The parents act only as controls of diagonal gates, so they can be measured in the computational basis
without changing anything: data qubits are classical bits that flip with probability nu/2 per layer.  Given the values
of its parents in the six reading layers, the noisy counter of bit i outputs 1 with a probability that we compute
exactly from the 4 x 4 density matrix of the counter, including the noise during its waiting time.
Averaged over the wiring, the number w of wrong data bits after each generation is a Markov chain.  `transitions`
samples its transition matrix, with an independent wiring in every sample; `depth` multiplies it out, starting from the
data as the store inputs leave them, and returns tau times the largest number of generations after which the bias of the
majority, P(right) - P(wrong), exceeds eps.  The bias bounds the trace distance of the two echo states from below, and
some wiring does at least as well as the average, so this is a lower bound on W(eps); its only errors are statistical.
They are estimated from the scatter of independent batches.  Randomness: NumPy SFC64, seeds stored with the data.
"""
import argparse
import json
import math
import time
from multiprocessing import get_context
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "noisy_gates.json"
EPS = 0.01
GADGET_LAYERS = 7
NMAX = 160                                     # largest number of qubits
POINTS = [(0.004, k) for k in range(1, 8)] + [(0.003, k) for k in range(1, 5)] + [(0.002, 1), (0.002, 2), (0.001, 1)]
SCAN, FINAL, BATCHES, KEEP = 20000, 400000, 10, 3       # samples per initial number w; sizes repeated with FINAL samples


# ================================================================================================ one noisy vote
def _dep(rho, q):
    """D_q on both qubits of a 4 x 4 density matrix (basis order z1 z0)."""
    r = rho.reshape(2, 2, 2, 2)
    e = np.eye(2)
    r = q * r + (1 - q) * np.einsum("ac,bd->abcd", 0.5 * e, np.einsum("abad->bd", r))
    r = q * r + (1 - q) * np.einsum("bd,ac->abcd", 0.5 * e, np.einsum("abcb->ac", r))
    return r.reshape(4, 4)


Z0 = np.array([0, 1, 0, 1])                    # z0 and z1 of the basis states z1 z0
Z1 = np.array([0, 0, 1, 1])
FOURIER = np.array([[1j ** (c * (z0 + 2 * z1)) / 2 for c in range(4)] for z0, z1 in zip(Z0, Z1)])


def vote_table(q, w0, w1):
    """P(output bit = 1 | the parents' bits x_0 ... x_5 in the six reading layers), index = sum_l x_l 2^l.
    The counter qubits z0, z1 have waited w0, w1 layers (noise included) since their injection in |+>."""
    X = np.array([[0, 1], [1, 0]])
    start = np.kron((np.eye(2) + q ** w1 * X) / 2, (np.eye(2) + q ** w0 * X) / 2).astype(complex)
    out = np.zeros(64)
    high = np.array([0, 0, 1, 1])              # high bit of c = 0, 1, 2, 3
    for idx in range(64):
        rho = start
        for layer in range(6):
            if (idx >> layer) & 1:
                ph = 1j ** Z0 if layer % 2 == 0 else (-1.0) ** Z1
                rho = ph[:, None] * rho * ph.conj()[None, :]
            rho = _dep(rho, q)
        pc = np.real(np.diag(FOURIER.conj().T @ rho @ FOURIER))      # distribution of c after the inverse transform
        p1 = float(pc @ high)
        out[idx] = q * p1 + (1 - q) / 2        # noise after the seventh layer
    return out


# ================================================================================================ the memory
def register(nu, k, N):
    """Returns the generation length tau and a function that advances every row of x (one register of N bits each,
    every row with its own random wiring) by one generation."""
    q = 1 - nu
    tauA = math.ceil(2 * N / k)
    wait = tauA - np.arange(2 * N) // k         # layers of noise on slot j before the gadget phase
    votes = {}
    table = np.zeros((N, 64), np.float32)
    for i in range(N):
        key = (int(wait[2 * i]), int(wait[2 * i + 1]))
        if key not in votes:
            votes[key] = vote_table(q, *key)
        table[i] = votes[key]
    table = table.ravel()
    row = (np.arange(N) * 64)[None, :]
    store = (1 - q ** tauA) / 2

    def generation(x, rng):
        R = len(x)
        x = x ^ (rng.random((R, N), np.float32) < store)
        idx = np.zeros((R, N), np.int32)
        for a in range(3):
            x = rng.permuted(x, axis=1)                   # an independent permutation pi_a for every row
            for s in range(2):
                idx |= x.astype(np.int32) << (2 * a + s)
                m = rng.poisson(-0.5 * math.log1p(-nu) * R * N)      # noise after this layer: every bit is flipped a
                np.bitwise_xor.at(x.reshape(-1), rng.integers(0, R * N, m), 1)      # Poisson number of times
        return (rng.random((R, N), np.float32) < table[row + idx]).astype(np.uint8)
    return tauA + GADGET_LAYERS, generation


def transitions(nu, k, N, samples, rng):
    """Generation length and counts[w, w'] of the transitions from w wrong data bits to w', w = 0 ... (N - 1)/2.
    The other half of the matrix follows from the symmetry between 0 and 1."""
    tau, generation = register(nu, k, N)
    counts = np.zeros(((N + 1) // 2, N + 1), np.int64)
    for w in range(len(counts)):
        for start in range(0, samples, 100000):
            x = np.zeros((min(samples - start, 100000), N), np.uint8)
            x[:, :w] = 1
            counts[w] += np.bincount(generation(x, rng).sum(1), minlength=N + 1)
    return tau, counts


def folded(counts):
    """Transition matrix of the difference P(w) - P(N - w), w < N/2."""
    T = counts / counts.sum(1, keepdims=True)
    return T[:, :len(T)] - T[:, ::-1][:, :len(T)]


def stored(nu, k, N):
    """P(w) - P(N - w), w < N/2, when the first blank input arrives: the store inputs have overwritten the data qubits
    cyclically, k per step, so that data qubit j has passed 1 + floor(j/k) layers of noise."""
    P = np.array([1.0])
    for j in range(N):
        p = (1 - (1 - nu) ** (1 + j // k)) / 2
        P = np.convolve(P, [1 - p, p])
    return (P - P[::-1])[:(N + 1) // 2]


def depth(A, v, tau):
    """tau times the largest number of generations g with bias sum(v A^g) > EPS (binary search on powers of A)."""
    power = [A]
    while (v @ power[-1]).sum() > EPS:
        power.append(power[-1] @ power[-1])
    g = 0
    for j in reversed(range(len(power))):
        if (v @ power[j]).sum() > EPS:
            v, g = v @ power[j], g + 2 ** j
    return tau * g


def simulate(job):
    nu, k, N, samples, seed = job
    t0 = time.time()
    rng = np.random.Generator(np.random.SFC64(seed))
    v, total, W = stored(nu, k, N), 0, []
    for _ in range(BATCHES):
        tau, counts = transitions(nu, k, N, samples // BATCHES, rng)
        total = total + counts
        W.append(depth(folded(counts), v, tau))
    best = depth(folded(total), v, tau)
    return dict(nu=nu, k=k, N=N, n=3 * N + k, tau=tau, samples=samples, seed=seed, W=best,
                rel_err=float(np.std(W, ddof=1) / math.sqrt(BATCHES) / best), seconds=round(time.time() - t0, 1))


def direct_bias(nu, k, N, registers, generations, seed):
    """Bias of the majority after 1, 2, ... generations, from registers that are followed one by one."""
    rng = np.random.Generator(np.random.SFC64(seed))
    _, generation = register(nu, k, N)
    p = (1 - (1 - nu) ** (1 + np.arange(N) // k)) / 2
    x = (rng.random((registers, N)) < p).astype(np.uint8)
    bias = []
    for _ in range(generations):
        x = generation(x, rng)
        bias.append(float(np.mean(np.sign(N - 2.0 * x.sum(1, dtype=np.int32)))))
    return np.array(bias)


# ================================================================================================ constants of Theorem 2
def kl(a, b):
    return a * math.log(a / b) + (1 - a) * math.log((1 - a) / (1 - b))


ALPHA, BETA, GAMMA, FMAX = 0.12, 0.04, 0.08, 0.015          # the choice made in the proof
VARKAPPA = min(kl(BETA, FMAX), kl(GAMMA, 3 * ALPHA ** 2))   # exponent per data bit and generation


def theorem_exponent(nu, k):
    """Generation length, register size and exponent varkappa N of the proof, for nu <= 1e-4."""
    tau = math.floor((FMAX / nu - 6) / 3)
    N = k * (tau - GADGET_LAYERS) // 2
    assert (3 * tau + 6) * nu <= FMAX * (1 + 1e-12) and math.ceil(2 * N / k) <= tau - GADGET_LAYERS
    return tau, N, VARKAPPA * N


# ================================================================================================ tests
def fault_injection(trials=600, seed=11):
    """Runs the gadget phase of small registers as a state vector of all 3N qubits, with random faults (a qubit is
    replaced by I/2) and arbitrary, mutually entangled states of the corrupted parents.  Every data qubit that the rule
    of the proof calls uncorrupted must be exactly |b>.  Returns (healthy qubits checked, violations)."""
    rng = np.random.default_rng(seed)

    def two(psi, G, a, b, n):
        psi = np.moveaxis(psi.reshape([2] * n), (a, b), (0, 1)).reshape(4, -1)
        return np.moveaxis((G @ psi).reshape([2] * n), (0, 1), (a, b)).reshape(-1)

    def haar1():
        v = rng.normal(size=2) + 1j * rng.normal(size=2)
        return v / np.linalg.norm(v)

    def fault(psi, a, n):                       # measure and discard qubit a, insert a random pure state (average I/2)
        t = np.moveaxis(psi.reshape([2] * n), a, 0).reshape(2, -1)
        pr = np.sum(abs(t) ** 2, 1)
        o = int(rng.random() * pr.sum() < pr[1])
        return np.moveaxis(np.outer(haar1(), t[o] / np.sqrt(pr[o])).reshape([2] * n), 0, a).reshape(-1)

    cs, cz = np.diag([1, 1, 1, 1j]), np.diag([1, 1, 1, -1])
    inv = np.zeros((4, 4), complex)             # inverse transform on (z1, z0): c1 is written on z0, c0 on z1
    for c in range(4):
        inv[2 * (c & 1) + (c >> 1)] = FOURIER[:, c].conj()
    checked = bad = 0
    for trial in range(trials):
        N = (3, 4, 5)[trial % 3] if trial % 10 == 0 else (3, 4)[trial % 2]
        n, b = 3 * N, int(rng.integers(2))
        corr = set(rng.choice(N, int(rng.integers(0, 3)), replace=False).tolist())
        psi = np.array([1.0 + 0j])
        for i in range(N):
            psi = np.kron(psi, haar1() if i in corr else np.eye(2)[b])
        for _ in range(2 * N):
            psi = np.kron(psi, np.ones(2) / np.sqrt(2))
        if len(corr) == 2:                      # entangle the corrupted parents
            Q = np.linalg.qr(rng.normal(size=(4, 4)) + 1j * rng.normal(size=(4, 4)))[0]
            psi = two(psi, Q, *sorted(corr), n)
        pi = [rng.permutation(N) for _ in range(3)]
        F = {(int(j) // GADGET_LAYERS, int(j) % GADGET_LAYERS)
             for j in rng.choice(n * GADGET_LAYERS, int(rng.integers(0, 5)), replace=False)}
        z = lambda i, s: N + 2 * i + s
        for layer in range(GADGET_LAYERS):
            for i in range(N):
                if layer < 6:
                    psi = two(psi, cs if layer % 2 == 0 else cz, pi[layer // 2][i], z(i, layer % 2), n)
                else:
                    psi = two(psi, inv, z(i, 1), z(i, 0), n)
            for (qb, l) in F:
                if l == layer:
                    psi = fault(psi, qb, n)
        hit = lambda qb, ls: any((qb, l) in F for l in ls)
        S0 = corr | {j for j in range(N) if hit(j, range(GADGET_LAYERS))}
        S1 = {i for i in range(N)
              if hit(z(i, 0), range(GADGET_LAYERS)) or hit(z(i, 1), range(GADGET_LAYERS))
              or any(hit(pi[a][i], (2 * a, 2 * a + 1)) for a in range(3)) or sum(pi[a][i] in S0 for a in range(3)) >= 2}
        for qb in [z(i, 0) for i in range(N) if i not in S1] + [j for j in range(N) if j not in S0]:
            t = np.moveaxis(psi.reshape([2] * n), qb, 0).reshape(2, -1)
            checked += 1
            bad += abs(np.sum(abs(t[b]) ** 2) - 1) > 1e-9
    return checked, bad


def check():
    clean = vote_table(1.0, 5, 3)
    for idx in range(64):
        x = [(idx >> l) & 1 for l in range(6)]
        if x[0] == x[1] and x[2] == x[3] and x[4] == x[5]:
            assert abs(clean[idx] - (x[0] + x[2] + x[4] >= 2)) < 1e-12, "noiseless vote is not the majority"
    noisy = vote_table(0.99, 5, 3)              # exchanging 0 and 1 of all parents exchanges the outputs
    assert max(abs(noisy[idx] + noisy[63 - idx] - 1) for idx in range(64)) < 1e-12
    checked, bad = fault_injection()
    assert bad == 0, "an uncorrupted qubit is not |b>"
    for nu in (1e-4, 3e-5, 1e-5, 1e-6, 1e-7):
        for k in (1, 2, 3, 5, 8, 13, 100, 1001):
            tau, N, ex = theorem_exponent(nu, k)
            assert N >= 1 and ex >= 2.5e-5 * k / nu and 3 * N + k <= 0.0075 * k / nu
    weak = [(1 - EPS) / 4 * math.exp(2.5e-5 * k / 1e-4) - 1 for k in (48, 49)]        # Theorem 2 versus an idle qubit
    assert weak[0] < math.log(1 / EPS) / -math.log1p(-1e-4) < weak[1]
    D = json.load(open(OUT))
    r = min(D["runs"], key=lambda r: r["N"])
    s = simulate((r["nu"], r["k"], r["N"], r["samples"], r["seed"]))
    assert s["W"] == r["W"], "stored run not reproduced"
    nu, k, N, R, G = 0.004, 1, 9, 40000, 60     # chain against registers that are followed directly
    _, counts = transitions(nu, k, N, 200000, np.random.Generator(np.random.SFC64(5)))
    A, v, chain = folded(counts), stored(nu, k, N), []
    for _ in range(G):
        v = v @ A
        chain.append(v.sum())
    gap = np.abs(np.array(chain) - direct_bias(nu, k, N, R, G, 6)).max() * math.sqrt(R)
    assert gap < 5, gap
    best = {}                                   # numbers quoted in the Letter
    for r in D["runs"]:
        if r["nu"] == 0.004 and r["W"] > best.get(r["k"], dict(W=0))["W"]:
            best[r["k"]] = r
    first, idle = best[1], math.floor(math.log(1 / EPS) / -math.log1p(-0.004))
    ratio, growth = first["W"] / idle, (best[7]["W"] / first["W"]) ** (1 / 6)
    assert first["n"] == 40 and 4400 < first["W"] < 4500 and 3.8 < ratio < 3.95 and 3.9 < growth < 4.4
    assert max(r["n"] for r in D["runs"]) <= NMAX and max(r["rel_err"] for r in D["runs"]) <= 0.0205
    print(f"noisy gates: vote = majority; corruption rule: {checked} uncorrupted qubits checked, 0 violations; "
          f"constants of Theorem 2 hold (varkappa = {VARKAPPA:.5f}); stored run reproduced; Markov chain and direct\n"
          f"  simulation agree over {G} generations (largest difference {gap:.1f} standard errors); nu = 0.004: "
          f"{first['n']} qubits with k = 1 keep the bit for {first['W']} layers, {ratio:.2f} times an idle qubit; "
          f"factor per further fresh qubit {growth:.2f}")


def main():
    t0 = time.time()
    sizes = [(nu, k, N) for nu, k in POINTS for N in range(5, (NMAX - k) // 3 + 1, 2)]
    with get_context("spawn").Pool(8) as pool:
        jobs = [(*a, SCAN, 1000 + i) for i, a in enumerate(sizes)]
        scan = pool.map(simulate, jobs[::-1], chunksize=1)[::-1]
        best = []
        for nu, k in POINTS:
            r = sorted((r for r in scan if (r["nu"], r["k"]) == (nu, k)), key=lambda r: -r["W"])[:KEEP]
            best += sorted((nu, k, x["N"]) for x in r)
        jobs = sorted(((*a, FINAL, 5000 + i) for i, a in enumerate(best)), key=lambda j: -j[2])
        runs = pool.map(simulate, jobs, chunksize=1)
    order = {a: i for i, a in enumerate(best)}
    runs.sort(key=lambda r: order[(r["nu"], r["k"], r["N"])])
    meta = dict(script="paper/prl-source/sim/noisy_gates.py", eps=EPS, batches=BATCHES, numpy=np.__version__,
                bit_generator="SFC64", wall_seconds=round(time.time() - t0, 1))
    rows = lambda name, rs: f' "{name}": [\n' + ",\n".join("  " + json.dumps(r) for r in rs) + "\n ]"
    OUT.write_text('{\n "meta": ' + json.dumps(meta) + ",\n" + rows("runs", runs) + ",\n" + rows("scan", scan) + "\n}\n")
    for r in runs:
        print(f"nu={r['nu']:<6} k={r['k']} N={r['N']:3d} n={r['n']:4d} tau={r['tau']:3d}  "
              f"W={r['W']:.4g} +- {100 * r['rel_err']:.1f}%  ({r['seconds']} s)")
    print("wall time", meta["wall_seconds"], "s")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    check() if ap.parse_args().check else main()
