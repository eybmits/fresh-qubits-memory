# Manuscript version 2, fourth edition of 22 December 2026

> **Superseded on the same day** by a fifth edition with the opening and the first figure of version 1, a bound for entropy removal that varies in time, a list of open problems, and a calculator: see [manuscript-2026-12-22-v2e.md](manuscript-2026-12-22-v2e.md).

**Title:** *The Fundamental Memory Ceiling of Noisy Quantum Reservoirs* (unchanged).

**Status:** the current version 2, for the `v2` branch, not submitted. It replaces the [third edition of the same day](manuscript-2026-12-22-v2c.md), which stays in the repository.

## Artifacts

- [Complete PDF](../paper/memory_limits_prl_2026-12-22-v2d.pdf), 23 pages: Letter with End Matter (1–7) and Supplemental Material (S1–S16).
- [Frozen source snapshot](../paper/versions/2026-12-22-v2d/canonical-source.zip) and its [provenance](../paper/versions/2026-12-22-v2d/provenance.json).

## What changed

Title, structure, and argument are those of the third edition. The changes answer three points of a review.

### 1. A stronger lower bound

The reservoir that attains the limit used three of its k input qubits to signal whether a new bit should be stored, so only k − 3 removed entropy. The model lets the unitary depend on the input, so this is not necessary. Now all k input qubits remove entropy, and storing a bit is itself a compression, so nothing is lost there either.

| | Third edition | Now |
|---|---|---|
| Theorem 1(ii) | k ≥ 4 | every k ≥ 1 |
| Lower bound on log₂W at k = 5 (q = 0.9, ε = 0.01) | 20 | 50 (upper bound: 90) |
| Lower bound on log₂W at k = 100 | 966 | 996 (upper bound: 1168) |
| 6401 register qubits, k = 1 | no bound | at least 915 steps |
| 6401 register qubits, k = 2 | no bound | at least 1.0 × 10⁶ steps |
| 6401 register qubits, k = 5 | at least 1.0 × 10⁶ steps | at least 1.8 × 10¹⁵ steps |
| Share of kΛ(q²) reached by 6401 qubits | not stated | at least 94% for every k from 1 to 13 |

- **Proofs:** Supplemental Sec. V is rewritten. The new proof is shorter and no longer needs results on monotone Markov chains. Theorem S7 is the bound for large registers and Theorem S10 the bound on the register size. All later statement numbers fall by two.
- **Comparison with standard reservoirs:** Fig. 4(c) now compares reservoirs of the same size and with the same number of fresh qubits. At n = 8 and k = 1, algorithmic cooling reaches at least 680 steps and the Ising reservoirs 18 on average.
- **Data and figures:** Figs. 3, 4(b), 4(c), and S2 and Tables S1 and S2 use the new construction.

### 2. Hardware

The conclusion no longer says that better devices obey the same law. It says that the law need not hold on present hardware: noisy gates lower the attainable rate, and energy relaxation can raise the limit.

The section on other noise gives an example for 120 qubits with 1% amplitude damping. The review quoted 1.7 bits per time step and called this more than one fresh qubit removes. **That comparison is not in the paper, because 1.7 is only the bound b that enters the theorem.** The entropy that is actually removed is at most 0.49 bits per time step, about half a fresh qubit. Supplemental Sec. IX now states both numbers. It also says that the construction with a memory exponential in n needs about 18 000 qubits at q = 0.99 and 1% damping before its votes become reliable.

### 3. Practical reach

After Theorem 1, the Letter now says that the result is a scaling law and not a practical limit at small k. It gives the example that the upper bound for one fresh qubit is already 2⁴⁰² steps at q = 0.99.

### Shortened to make room

The remark that counting entropy alone does not give the rate, one half-sentence on improving standard reservoirs, the comparison with the error-correcting reservoir in the section on standard reservoirs, and a few phrases. The Letter has the same length as before.

## Verification

- **Unit tests:** 64 pass with NumPy, SciPy, and mpmath; without mpmath 21 of them are skipped, and without third-party packages 43.
- **Independent reference calculations:** density matrices of all qubits, started from a random pure state, give the same memory depths as the main code for n = 4, k = 1 (166 steps) and n = 5, k = 2 (315 steps).
- **Checks and build:** `python scripts/reproduce_paper.py check` and `build` pass; the build redraws all eleven figures, and the text of the rebuilt paper is identical to the final PDF.
- **Limits:** about 3746 words (limit 3750) and 581 characters in the abstract (limit 600), by local counts.
- **AI review:** A separate Claude session tried to break the new proofs. It re-derived Proposition S8, Lemma S9, and Theorems S7 and S10 with all constants, reproduced the quoted numbers with its own code, and found no error in the proofs. It did find one false descriptive sentence (that nearly all register qubits are equal), an unstated rule for breaking ties, a few steps without a reason, and statements in the Letter that were too strong, above all on energy relaxation and present hardware. The accepted points were checked again and corrected; no separate session has read the corrected text. This does not replace a check by the authors.

## Open items

- **The authors have not yet checked the new proofs line by line.** The most important ones are Proposition S3 and Theorem S4 (upper bound), Proposition S8, Lemma S9, and Theorem S7 (lower bound), Theorem S10 (register size), and Lemmas S11 and S12 with the proof of Theorem 2 (noisy gates).
- **Confirm the AI Use Disclosure before submission.** Its second sentence says that Markus Baumann reviewed the outputs. This includes the proofs named above.
- **Draft summary for the editor** in the notes of the [first edition](manuscript-2026-12-22-v2.md): it does not mention the stronger lower bound yet.
- The other open items of the [first edition](manuscript-2026-12-22-v2.md#open-items) still apply.
