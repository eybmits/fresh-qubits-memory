# Manuscript version 2, eighth edition of 22 December 2026

**Title:** *The Fundamental Memory Ceiling of Noisy Quantum Reservoirs* (unchanged).

**Status:** superseded by the [ninth edition of the same day](manuscript-2026-12-22-v2i.md). Not submitted. It replaced the [seventh edition of the same day](manuscript-2026-12-22-v2g.md).

## Artifacts

- [Complete PDF](../paper/memory_limits_prl_2026-12-22-v2h.pdf), 18 pages: Letter (1–6) and Supplemental Material (S1–S12).
- [Frozen source snapshot](../paper/versions/2026-12-22-v2h/canonical-source.zip) and its [provenance](../paper/versions/2026-12-22-v2h/provenance.json).
- [Draft submission files](../paper/submission/version-2-draft/README.md).

## What changed

The edition answers a review with five objections. Title, structure, theorems, and data are unchanged, and the paper is no longer than before.

| Objection | Check | Change |
|---|---|---|
| Earlier work by Senge is not cited | correct, see below | cited in the introduction, in the construction of the Letter, and in Supplemental Secs. V and X; the claim of novelty is narrower |
| "Fresh qubits, not size" is too strong | correct: at q = 0.99, k = 2, and ε = 0.01, size is the limit for every n up to 54 | the abstract and the conclusion speak of large systems; the Letter gives this example and the size needed at weak noise, about 0.35k/(1 − q) |
| The headline law concerns one stored bit, not real tasks | correct: the task of Fig. 2(a) needs k ≥ 22 by Eq. (6), while k = 2 suffices to keep one repeatedly stored bit | the Letter states both numbers and says that the information limit can be the tighter one |
| Ideal gates; weak guarantee with noisy gates | correct: at 1 − q = 10⁻⁴, Eq. (5) beats an idle qubit only for k ≥ 49 | stated in the Letter, together with the simulation (40 qubits, k = 1, 1 − q = 0.004: 3.9 times an idle qubit) |
| Fig. 1 suggests an exact rate for logical qubits | correct | figure, caption, abstract, and text say that the exact rate is proven for a classical bit; for a logical qubit, only the upper bound is |

**Earlier work by Senge.** S. Senge, [arXiv:2612.01141](https://arxiv.org/abs/2612.01141) (1 December 2026), Sec. 10.30.29, with the [proof](https://github.com/ssenge/LAIF/tree/main/laif/noisy-reservoir-memory) dated 11 November 2026, addresses an open problem of version 1. The reservoir keeps many more copies than fresh qubits and uses the fresh qubits only to compress the error pattern by its index. This is the compression of our algorithmic-cooling reservoir. Senge proves the rate q²/(1 − q²), the first term of Λ(q²), and asks for the remaining factor to the upper bound of version 1. New in our version 2 are the other terms of the rate, the matching upper bound, the use of all k input qubits, the register size, and noisy gates. The first draft of version 2 is from 11 December 2026.

**Figures.** All four figures of the Letter keep the layout of version 1. Fig. 1: panel (c) names the classical bit, and the rows have more space. Fig. 3(a): clearer labels, and the band is marked W_{q,k} again, as in version 1.

**Shortened to make room:** the scale log₂W/[kΛ(q²)] for other designs, the Ising result for k = 2, and the comparison with the noise classes of Ben-Or, Gottesman, and Hassidim (now in Supplemental Sec. X) left the Letter. Supplemental Sec. I lost its bullet list.

## Verification

- **Unit tests:** 74 pass with NumPy, SciPy, and mpmath; without mpmath 21 of them are skipped, and without third-party packages 44.
- **Checks and build:** `python scripts/reproduce_paper.py check` and `build` pass; the build redraws all seven figures, and the text of the rebuilt paper is identical to the final PDF. `sim/exact_rate.py --check` now also asserts the numbers added in this edition.
- **Limits:** about 3747 words (limit 3750) and 591 characters in the abstract (limit 600), by local counts.
- **AI review:** Separate Claude sessions read the new text in two rounds. In the first, a session acting as a critical referee rated four of the five objections as resolved and the one on the reservoir setting as partly resolved, and named sentences and labels that could still mislead. A second session recomputed every new number and compared the text with Senge's proof; it found the credit fair, apart from one sentence that ignored the exact finite-size calculation there. These points were corrected. In the second round, a session read only the corrected text and found one false statement: a guarantee for 100 steps at k = 2 was given for a single random input, but it holds for a bit that is stored repeatedly (after one storing step, the error can be 8.6%). The sentence was corrected and the numbers were confirmed by a separate calculation. Nobody has re-read the last six changed phrases. None of this replaces a check by the authors.
- Numerical checks of proof steps are not proofs.

## Open items

- **The authors have not yet checked the new proofs line by line.** In order of importance: Proposition S3 and Theorem S4 (upper bound), Theorem S7 (lower bound), Theorem 2 (Sec. VI), Theorem S10, Proposition S13.
- **Relation to Senge's result:** the authors should confirm that the credit is right, and consider writing to Senge before a submission.
- **Confirm the AI Use Disclosure before submission.** Its second sentence says that Markus Baumann reviewed the outputs.
- **Version 1 is under review at PRL.** This version is meant for a revision or another journal.
- **Xiong *et al.*:** the paper says that a step in the proof of their Theorem 3 fails. They should hear this from the authors first.
