# Manuscript version 2, second edition of 22 December 2026

> **Superseded on the same day** by a third edition with a new Fig. 1 on page 1: see [manuscript-2026-12-22-v2c.md](manuscript-2026-12-22-v2c.md). The list of terms below still applies.

**Title:** *The Fundamental Memory Ceiling of Noisy Quantum Reservoirs* (unchanged).

**Status:** the current version 2, for the `v2` branch, not submitted. It replaces the [first edition of the same day](manuscript-2026-12-22-v2.md), which stays in the repository.

## Artifacts

- [Complete PDF](../paper/memory_limits_prl_2026-12-22-v2b.pdf), 23 pages: Letter with End Matter (1–7) and Supplemental Material (S1–S16).
- [Frozen source snapshot](../paper/versions/2026-12-22-v2b/canonical-source.zip), 59 files, and its [provenance](../paper/versions/2026-12-22-v2b/provenance.json).

## What changed

The author asked for a compelling case for the lasting impact of the work, a clear structure with a strong introduction and conclusion, and precise, accessible language that uses only established terms. **No theorem, proof, number, or data point changed in substance.**

- **Abstract:** opens with the question and states the conditions of the limit together with it. It keeps the remark that energy relaxation can raise the limit.
- **Introduction:** general question, role in quantum reservoir computing, what was open, the answer, and why it matters beyond reservoir computing (it is general, it is attained, and it identifies the decisive resource).
- **Conclusion:** compares the rate with a channel capacity, a sharp threshold set by the noise; states the consequences for experiments, theory, and methods; names the open problems; and ends with the principle that follows.
- **Reversible classical memories:** the conclusion says that the rate is also exact for them. This follows directly from Theorem 1, because the reservoir that attains the limit is classical; Supplemental Sec. XI gives the reason.
- **Lemma S1** now also states its consequence for every state: a channel with E(I) ≤ 2^b I lowers the Rényi entropies S_p with 0 < p ≤ 2 by at most b bits.
- **Shortened** to keep the length: the description of the error-correcting reservoir, parts of the proof sketch, and some side remarks. The comparison of 1476 and 316 steps at k = 5 is now only in the Supplemental Material.

## Terminology

| Earlier wording | Now |
|---|---|
| collective memory | algorithmic-cooling reservoir |
| entropy budget of b bits | removes at most b bits of entropy; defined by E(I) ≤ 2^b I, a bound on the max-relative entropy |
| entropy sink | process that removes entropy |
| memory ceiling | memory limit (only the title keeps "Ceiling") |
| price, cost of fresh qubits | factor by which fresh qubits lower the bound |
| test | measurement |
| cooling noise, frozen Pauli error, cold input qubits | amplitude damping, repeated Pauli error, input qubits reset to the state 0 |
| doublings per qubit | rate |

The code keeps its file and function names (`collective_memory.py`, `log2_ceiling`); comments explain them.

## Verification

- **Unit tests:** 62 pass with NumPy, SciPy, and mpmath; without mpmath 19 of them are skipped, and without third-party packages 41.
- **Checks and build:** `python scripts/reproduce_paper.py check` and `build` pass; the build redraws all ten figures, and the text of the rebuilt paper is identical to the final PDF.
- **Limits:** about 3744 words (limit 3750) and 581 characters in the abstract (limit 600), by local counts.
- **AI review:** a separate Claude session read a draft of this edition for overclaims, terminology, and structure, and checked Lemma S1 and the End Matter. It found no mathematical error. It found conditions missing from the new abstract and conclusion, an unsupported statement about experiments, and a comparison of systems of different size. These points were corrected; no separate session has read the corrected text. This does not replace a check by the authors.

## Open items

Those of the [first edition](manuscript-2026-12-22-v2.md#open-items) still apply, above all a line-by-line check of the new proofs by the authors.
