# Manuscript version 2, merged edition: 22 December 2026

> **Superseded on the same day** by a second edition with a new introduction and conclusion and established terminology throughout: see [manuscript-2026-12-22-v2b.md](manuscript-2026-12-22-v2b.md). The theorems, proofs, and results below are unchanged there; the table of contradictions, the draft summary for the editor, and the open items still apply.

**Title:** *The Fundamental Memory Ceiling of Noisy Quantum Reservoirs*, the title of version 1 again (21 December: *Fresh Qubits Set the Memory Limit under Depolarizing Noise*).

**Status:** the current version 2, on the `v2` branch, not submitted. It replaces the revision of 21 December 2026, which stays in the repository. The `main` branch keeps version 1, and the PRL submission of 19 October 2026 (temporary ID es2026oct16_693) and [arXiv:2610.26228](https://arxiv.org/abs/2610.26228) still carry version 1.

## Artifacts

- [Complete PDF](../paper/memory_limits_prl_2026-12-22-v2.pdf), 23 pages:
  - pages 1–7: Letter, references, and End Matter;
  - pages S1–S16: Supplemental Material.
- [Frozen source snapshot](../paper/versions/2026-12-22-v2/canonical-source.zip), 59 files, and its [provenance](../paper/versions/2026-12-22-v2/provenance.json).
- The revision of 21 December: [PDF](../paper/memory_limits_prl_2026-12-21-v2.pdf), [snapshot and provenance](../paper/versions/2026-12-21-v2/), [notes](manuscript-2026-12-21-v2.md).

## Where this edition comes from

The author supplied a plan for merging the three existing versions: keep the title, the structure, and most of the text of version 1, and replace its scaling law by the exact rate of 21 December. The editor then sees the same paper, with the first two of its own four open problems solved. This edition carries out that plan.

| Section of version 1 | Kept | New or changed |
|---|---|---|
| Introduction | nearly all | the exact rate in Eq. (1); the memory limit also covers error-correcting codes |
| A reservoir with fresh qubits | all | U may depend on the time step and the input; every step allows a perfect gate, which is stated as an idealization |
| The memory limit | layout of the theorem, washout | the exact rate; numbers for finite k |
| Why no reservoir can remember longer | Step 1 and the argument of Step 2 | Step 2 states its inequality; Step 3 is new and replaces the shrinking distance V |
| A reservoir that attains the limit | the error-correcting reservoir, shortened | the collective memory, why the bounds agree, and the limit set by size, Eq. (4) |
| – | | **Noisy gates**: Theorem 2 and its upper bound |
| – | | **How much a reservoir can hold**: Eq. (6); the task of Fig. 1(a) needs k ≥ 22 |
| Standard reservoirs | the main numbers | cut by half |
| Beyond reservoirs | nearly all | corrections listed below; noise biased toward dephasing |
| Conclusion | first sentence and "necessary but insufficient" | new middle and new open problems |
| – | | **End Matter**: short proof of the upper bound, and the memory built from noisy gates with Fig. 4 |

About half of the Letter of version 1 survives word for word. The plan aimed at three quarters; the difference is mostly shortening, which the new results made necessary.

## Summary of changes for the editor (draft)

> The question, the model, Step 1 and the argument of Step 2 of the proof, the error-correcting reservoir, the simulations, and the entropy budget are those of the submitted version. That version ended with four open problems, and the revision solves the first two. The exponents of our two bounds, 85.7 and 1.2 bits per fresh qubit at q = 0.9, are replaced by one exact rate of 10.4 for large k, which no quantum code can exceed. This required a new Step 3, so the main proof is new, and a new construction. Theorem 2 is also new: at weak noise, memory stays exponential in k even when every gate is noisy. AI tools contributed to these proofs, as the AI Use Disclosure describes.

## Two results that no earlier version had

Both started as sketches in the plan. They were proved anew for this edition and tested numerically.

- **Register size (Theorem S12).** The collective memory with N register qubits reaches log₂(1+W) ≥ kΛ(q²) − C(k²/N + log k) for k ≥ 4 and every odd N ≥ 16k/(1−q²). Every register that grows faster than k therefore attains the exact rate, which settles an open point of the revision of 21 December. The bound is slightly stronger than the sketch.
- **Noise biased toward dephasing (Sec. IX).** For Pauli noise with 0 < p_X = p_Y ≤ p_I, p_Z, all of Theorem 1 holds with q = 1 − 4p_X, however strong the dephasing is.

## Contradictions between the versions, and how they were resolved

| Point | Now |
|---|---|
| "Any Markovian noisy dynamics" in earlier abstracts | the abstract says depolarizing noise without feedback, and that energy relaxation raises the ceiling |
| U was called fixed | U may depend on the time step and the input, also in the legend of Fig. 1 |
| Ideal gates | Theorem 2 removes the idealization for the exponential scaling, not for the exact rate |
| Symbols | r counts copies; x = q² in the proofs |
| Memory with 6401 qubits and k = 13 | at least 2.8 × 10³⁰ steps, rounded down |
| Comparison at k = 5 | 1476 steps against 316, both for the full state |
| Memory capacity | only the bound that is linear in k |
| Measurements | outcomes may enter only the readout of the same time step |
| Xiong *et al.* | the wording of 21 December; the counterexample is in Sec. XI |
| AI statement | replaced by an AI Use Disclosure |

Left out, as planned: the distance V and the exponent β_q of version 1, the upper bound of 11 December, and the proposed test with mid-circuit resets.

Where this edition departs from the wording of the plan:

- Theorem 1(ii) bounds log₂(1+W) instead of log₂W, because W can be 0 for small k.
- The condition for biased noise also excludes the case that all four Pauli probabilities are equal, in which nothing survives a single step.
- Random layers of majority votes (Makur *et al.*) need logarithmic size only if each gate has a bounded number of inputs; the text says so.

## Supplemental Material

| Section | Origin |
|---|---|
| I. How the proof works | version 1, updated |
| II. Tools, III. Upper bounds | 21 December |
| IV. Error-correcting reservoir | version 1, shortened |
| V. Collective memory | 21 December, with Table S2 and Fig. S2(b) from 12 December; **register size is new** |
| VI. Noisy gates, VII. Information and memory capacity | 21 December |
| VIII. Washout | version 1 |
| IX. Entropy budget | version 1, with corrections; **biased noise is new** |
| X. Simulations | version 1, condensed; data unchanged |
| XI. Earlier work | 21 December, with additions on Nayak *et al.*, Singh and Datta, Tanabe, and Makur *et al.* |

## Files and code

- **Figures:** four in the Letter (Fig. 4 in the End Matter) and six in the Supplemental Material. File names and figure numbers agree.
- **New:** `figures/fig3bc.py`, `figures/fig4.tex`, `figures/fig4c.py`; functions for Theorem S12 in `sim/collective_memory.py`.
- **Extended:** `checks/verify_constants.py` tests every step of the proof of Theorem S12; `checks/verify_inequalities.py` tests the claims about unital and biased noise; `sim/quoted_numbers.py` asserts the numbers on simulations, washout, and the cooling reservoir; `tests/` has a density-matrix test for biased noise and a test for Theorem S12.
- **Data:** no simulation was rerun for this edition. `sim/exact_numbers.py` no longer computes the constants of the version-1 upper bound, and their entries were removed from `sim/exact_numbers.json`; the other entries and all other data files are unchanged.
- **Numbering:** statements, equations, sections, and figures have new numbers; comments in the code follow them.

## Verification

- **Unit tests:** 62 pass with NumPy, SciPy, and mpmath; without mpmath 19 of them are skipped, and without third-party packages 41.
- **Checks:** `python scripts/reproduce_paper.py check` passes on the final source. It tests the inequalities and constants of the proofs and asserts the numbers quoted in the text. Numerical checks of proof steps are not proofs.
- **Build:** `python scripts/reproduce_paper.py build` redraws all ten figures and compiles the paper; the text of the result is identical to the final PDF.
- **Limits:** about 3743 words (limit 3750) and 592 characters in the abstract (limit 600), by local counts. The End Matter ends on page 7.
- **AI reviews of a draft:** one separate Claude session was asked to break the proofs, a second one to read the whole paper critically. Both re-derived the numbered statements, including the two new results, and found no error in them. They did find:
  - two false explanatory sentences that had entered during the merge. A block of steps shrinks the difference between two echo states only while it exceeds ε, and the washout time has, besides O(log n), a part that does not depend on n but can be exponential in k;
  - bounds that were rounded inward; upper bounds are now rounded up and lower bounds down;
  - wording that was unclear or too strong, for example "no gain from size" for the standard reservoirs, which is now "little gain".

  The accepted points were corrected after the reviews; no separate session has read the corrected text. These reviews do not replace a check by the authors.

## Open items

- **The authors have not yet checked the new proofs line by line.** The most important ones are Proposition S3 and Theorem S4 (upper bound), Lemmas S10 and S11 (lower bound), Theorem S12 (register size), and Lemmas S13 and S14 with the proof of Theorem 2 (noisy gates). The paper does not claim an author review.
- **AI Use Disclosure.** The authors have to confirm that it describes their part correctly, and to name the assistant that wrote the two sketches; the paper calls it "an AI assistant".
- **Status at PRL.** Version 1 was submitted on 19 October. If it is still under review, write to the editor before sending anything. If there is a decision, PRL expects a summary of changes and a response to every criticism.
- **Xiong *et al.*** The paper says that one step in the proof of their Theorem 3 fails and gives a counterexample. It would be fair to write to those authors before a submission.
- **Length.** Run the APS length check on the final Letter; the count here is a local estimate.
- **arXiv.** Replace arXiv:2610.26228 instead of posting a new paper.
- `scripts/prepare_arxiv.py`, `scripts/prepare_prl.py`, and `scripts/prepare_prl_cover.py` were written for version 1. Check and update them before preparing a submission of version 2.
- What the theory leaves open: the optimal rate for noisy gates, the rate for a logical qubit, and limits with feedback or non-Markovian noise.
