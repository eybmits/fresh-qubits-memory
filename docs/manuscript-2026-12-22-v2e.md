# Manuscript version 2, fifth edition of 22 December 2026

**Title:** *The Fundamental Memory Ceiling of Noisy Quantum Reservoirs* (unchanged).

**Status:** the current version 2, for the `v2` branch, not submitted. It replaces the [fourth edition of the same day](manuscript-2026-12-22-v2d.md), which stays in the repository.

## Artifacts

- [Complete PDF](../paper/memory_limits_prl_2026-12-22-v2e.pdf), 23 pages: Letter with End Matter (1–7) and Supplemental Material (S1–S16).
- [Frozen source snapshot](../paper/versions/2026-12-22-v2e/canonical-source.zip) and its [provenance](../paper/versions/2026-12-22-v2e/provenance.json).
- [Calculator for the bounds](../src/fresh_qubits_memory/bounds.py), new in this edition.

## What stays the same

This is still version 2 of the original memory paper. Title, reservoir story, sections, theorems, and data figures are those of the fourth edition. Two things move closer to version 1:

- **Abstract:** it starts with the first sentence of version 1 again. "A noisy quantum system" is now "a quantum system under depolarizing noise", because energy relaxation is an exception.
- **Fig. 1:** the figure on page 1 has the three rows of version 1 again, with the sets 𝒩, 𝒬, and ℰ. The two rates that version 1 could not match are replaced by the exact rate, so the two lines in row (c) now have the same slope.

## What was added

The additions follow six suggestions supplied by the author. They give readers a bound to apply, a scale for comparison, and open problems to work on.

| Suggestion | In the paper |
|---|---|
| Opening of version 1 in the abstract | adopted, see above |
| A bound that others can use when entropy is removed unevenly in time | adopted and generalized. For every periodic supply, only the average number of removed bits per step enters at leading order, and a steady supply is best. Proof in Supplemental Sec. IX. Example: refreshing 2k qubits every second step lowers the rate by 29% at q = 0.9 |
| A scale for other designs | adopted: the error-correcting reservoir uses 12% of the exact rate at q = 0.9 and 1.3% at q = 0.99; at large k, log₂W/[kΛ(q²)] grades any design |
| Open problems with the best bounds known | adopted as Appendix C of the End Matter, with six problems. Three were corrected: a logical qubit cannot be recovered with fidelity above 5/6 for q ≤ 2/3 (no cloning), so its rate is zero there; under energy relaxation, the size limit of Eq. (4) holds as well; a measured bit that is as noisy as a qubit counts as at most one fresh qubit. The problem on small k was left out, because the Letter already gives the open range for k = 5 |
| The gap at small k | the stronger lower bound was already in the fourth edition. New is the comparison for k = 2: 13 steps for the Ising reservoir with n = 8, and 10⁶ for a large algorithmic-cooling reservoir |
| Energy relaxation and devices | adopted: the results extend two of the three noise classes of Ben-Or, Gottesman, and Hassidim to a finite supply of fresh qubits. The Letter says that memory **can** grow with n under noise that also cools, which is what the construction shows |

**Clearer wording:** the abstract now says that no reservoir remembers longer than 2^(Λk) steps, instead of that memory "grows as" 2^(Λk), because a reservoir of fixed size does not follow this law.

**Shortened to make room:** the introduction to the two properties of the limit, the sentence on Xiong *et al.*, the explanation why the two bounds match, Appendix B, two captions, and repeated wording in Supplemental Secs. VIII–XI. No theorem was changed, and no result was removed.

## The calculator

```bash
python -m fresh_qubits_memory.bounds --q 0.9 --k 5 --eps 0.01
```

It prints the exact rate, both bounds on the longest memory (Theorems S4 and S7), and the information limit, for any q, k, and ε; `--n` adds the limit set by the number of qubits, and `--json` prints a JSON record. It needs only the Python standard library. Its lower bound holds for large registers. At small k, the registers of Table S1 give better values, for example 50.7 instead of 33.7 at k = 5.

## What version 2 answers (drafts for later use)

Version 1 ended with four open problems. Version 2 solves the first two: the gap between the exponents, and whether a quantum code can beat the classical rate.

**arXiv comment (draft):**

> 23 pages, 11 figures. Version 2 answers two questions that version 1 left open: the upper and lower bounds now have the same exponent, and no quantum code can exceed the rate of the best classical reservoir. New results on noisy gates, reservoir size, and the total information a reservoir can hold.

**Cover letter (draft paragraph):**

> The submitted version ended with four open problems, and this revision solves the first two. First, the exponents of our upper and lower bounds, which differed by a factor of about 70 at q = 0.9, are replaced by one exact rate. Second, a classical reservoir attains this rate, and our upper bound holds for every quantum reservoir, so no quantum code can exceed it. The question, the model, and the reservoirs of the submitted version are unchanged; the last step of the upper-bound proof and the reservoir that attains the rate are new.

## Verification

- **Unit tests:** 74 pass with NumPy, SciPy, and mpmath; without mpmath 21 of them are skipped, and without third-party packages 44.
- **Checks and build:** `python scripts/reproduce_paper.py check` and `build` pass; the build redraws all eleven figures, and the text of the rebuilt paper is identical to the final PDF.
- **New numbers:** `sim/exact_rate.py --check` asserts 12%, 1.3%, 29%, the rate for noisy gates in Appendix C, and the bounds for unequal Pauli errors. It also tests the statement on periodic supplies for all small schedules with period three.
- **Calculator:** it agrees with the script behind Table S1 for 192 combinations of q, k, and ε, with a relative difference of at most 3 × 10⁻¹² for the upper bound and 3 × 10⁻⁹ for the lower bound.
- **Limits:** about 3736 words (limit 3750) and 595 characters in the abstract (limit 600), by local counts.
- **AI review:** A separate Claude session checked the new statements of a draft and tried to refute them. It re-derived the paragraph on reset schedules and found it correct. It did find one false sentence in the Supplement (that error correction can exceed the limit only if entropy is removed in another way, without the assumption on the noise), two open problems for which better bounds are known (a logical qubit, energy relaxation), an ambiguous sentence in the abstract, a caption that contradicted the definition of the set 𝒩, several unclear sentences, and three mistakes in the calculator, among them a lower bound that is false for very strong noise. All these points were checked again and corrected. No separate session has read the corrected text, including the two short arguments added to Sec. IX (a logical qubit for q ≤ 2/3, and feedback from a noisy record). This does not replace a check by the authors.

Numerical checks of proof steps are not proofs.

## Open items

- **The authors have not yet checked the new proofs line by line.** The most important ones are Proposition S3 and Theorem S4 (upper bound), Proposition S8, Lemma S9, and Theorem S7 (lower bound), Theorem S10 (register size), and Lemmas S11 and S12 with the proof of Theorem 2 (noisy gates). New in this edition are, in Sec. IX, the paragraph on reset schedules and the short arguments on a logical qubit and on feedback from a noisy record.
- **Confirm the AI Use Disclosure before submission.** Its second sentence says that Markus Baumann reviewed the outputs. This includes the proofs named above.
- The other open items of the [first edition](manuscript-2026-12-22-v2.md#open-items) still apply.
