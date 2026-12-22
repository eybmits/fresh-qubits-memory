# Manuscript version 2, revised: 21 December 2026

> **Superseded on 22 December 2026** by an edition that merges these results into the title, structure, and text of version 1: see [manuscript-2026-12-22-v2.md](manuscript-2026-12-22-v2.md). The status and all numbers of theorems, equations, figures, and sections below refer to the revision of 21 December.

**Title:** *Fresh Qubits Set the Memory Limit under Depolarizing Noise* (12 December: *Fresh Qubits, Not Size, Set the Memory of Noisy Quantum Systems*).

**Status:** the current revision of version 2, on the `v2` branch, not submitted. It replaces the revision of 12 December 2026, which stays in the repository. The `main` branch keeps version 1, and the PRL submission of 19 October 2026 (temporary ID es2026oct16_693) and [arXiv:2610.26228](https://arxiv.org/abs/2610.26228) still carry version 1.

## Artifacts

- [Complete PDF](../paper/memory_limits_prl_2026-12-21-v2.pdf), 18 pages (12 December: 28):
  - pages 1–6: Letter and references;
  - pages S1–S12: Supplemental Material.
- [Frozen source snapshot](../paper/versions/2026-12-21-v2/canonical-source.zip), 51 files, and its [provenance](../paper/versions/2026-12-21-v2/provenance.json).
- The revision of 12 December: [PDF](../paper/memory_limits_prl_2026-12-12-v2.pdf), [snapshot and provenance](../paper/versions/2026-12-12-v2/).

## Where this revision comes from

The author supplied two reviews and asked to fix every point in them, to add the improvements they suggest, and to cut version 2 to at most 18 pages. The first review is about version 1 on arXiv and recommends rejection unless the results become sharper. The second lists five required changes.

Two earlier texts contain parts of the new results:

- `paper/backups/2026-10-20/weak_noise_memory_refinement.pdf`, a research draft that the author supplied on 20 October. It already follows a test backward through a block of steps and finds the series Λ, with the weaker upper bound log₂W ≤ 6kΛ + O(log(1/(1−q))) and a rank-compression memory. This settles the scaling at weak noise, but not the rate.
- The remote branch `claude/exact-rate-note` (commit `1df9d49`), a draft note from a parallel Claude session of 21 December, derives the same upper bound independently, and memory exponential in k for noisy circuits of constant depth without explicit constants. That branch was not changed or merged.

## New results

| Result | 12 December | Now |
|---|---|---|
| Doublings of the longest memory per fresh qubit, large k | between Λ(q²) and q²/(1−q²)²: 10.4 to 22.4 at q = 0.9 | exactly Λ(q²) = Σ_j q^{2j}/(1−q^{2j}): 10.4 at q = 0.9, 223 at q = 0.99 (Theorem 1) |
| Upper bound at small k (q = 0.9) | δ⁻¹ ≈ 2⁹⁵ for k = 1 and 2¹³⁷ for k = 2, from the old Eq. (S16) | W ≤ 2³⁴ and 2⁴⁹ at ε = 0.01, stated in the main text |
| Noisy gates | not covered | one layer of two-qubit gates per step, noise on every qubit: W ≥ exp[Ω(k/(1−q))] with n = O(k/(1−q)) qubits (Theorem 2), and an upper bound that matches up to a constant and a factor ln log₂[1/(1−q)] (Proposition S14). For 1−q > 1/2, such memories last at most O(log k) steps at every size (Sec. IV) |
| Size | "not size" | W ≤ ⌈(1−q)^{−(n−k)} ln(1/ε)⌉; the exact rate needs at least about kΛ(q²)/log₂[1/(1−q)] retained qubits (Eq. 5, Proposition S6) |
| Information about the past | Supplemental remark | at most kq²/(1−q²) bits, a law of its own in the Letter; a shift register holds 72% to 81% of it. The linear memory capacity of readouts from N_c copies is at most 2 ln 2 · N_c kq²/(1−q²) for unbiased input bits (Eq. 6, Sec. V) |
| Memories with arbitrary initial states | O(log n) + 2^{O(k)} rounds | k ≥ [1−o(1)] log₂T/Λ(q²) fresh qubits per round for T ≫ log n rounds without feedback (Corollary S5) |

How the upper bound became sharp: the earlier proof applied reverse hypercontractivity to one time step at a time. The new one follows the best measurement backward through a whole block of steps, so fresh qubits injected j steps before the end cost only kq^{2j}/(1−q^{2j}) bits. The matching memory is the collective memory of the earlier revision; its lower bound has not changed.

## The reviews, point by point

### Second review: "What must change"

| Point | What was done |
|---|---|
| 1. Noiseless gates | Theorem 2 and Sec. IV give a memory in which every gate is noisy, with a full proof and simulations (Fig. 3): at 1−q = 0.004, 40 qubits with k = 1 keep a bit for about 4450 layers, 3.9 times an idle qubit, and every further fresh qubit multiplies this by about four. The model section says that each step allows a perfect gate on all n qubits, which weakens the lower bounds. Sec. VI says that repaired copies need a perfect vote, and what this means for a reset experiment. The Letter no longer proposes to test repaired copies with mid-circuit resets; it proposes the noisy-gate memory instead. |
| 2. The title overreaches | Narrowed to depolarizing noise, as is the abstract. The section "Reach" says that under amplitude damping memory can grow exponentially with n at k = 2. |
| 3. The ceiling is numerically vacuous | The main text gives 2³⁴ and 2⁴⁹ steps at q = 0.9 for k = 1 and 2 and says that the bound does not exclude the 100-step task. The information law does constrain it: k ≥ 22. |
| 4. "Attaining the limit" is too strong | The rates now agree exactly at large k. The text claims this only to leading order in the exponent and only for ideal global gates. |
| 5. Missing credit | The old Eq. (S12) is no longer used. The two inequalities of Cubitt *et al.* that replace it are cited by number (Theorem 4 and Corollary 14). |

### First review, of version 1

| Point | What was done |
|---|---|
| Size matters below the ceiling | Eq. (5), the paragraph "Size", and Fig. 2(c), which plots lifetime against size at fixed k |
| Input streams obey a linear law | Eq. (6), the paragraph "How much", and Sec. V, which replace the exponential capacity bound |
| The bounds are far apart | Theorem 1, the exact rate |
| Conflict with Theorem 3 of Xiong *et al.* | Cited in the Letter. Sec. IX names the step of their proof (arXiv version 3) that holds relative to the completely mixed state but not for general pairs of states, and gives an explicit counterexample |
| The abstract overclaims | Limited to depolarizing noise without feedback, and it says that the exact rate assumes ideal global gates |
| Missing earlier limits | Added: Ganguli *et al.*, Toyoizumi, Bharti *et al.*, Fawzi *et al.*, Nayak *et al.*, Nelson *et al.*, Singh and Datta, and the classical work on memories from unreliable parts |
| Ising and Haar simulations | Moved to Sec. VIII; one sentence in the Letter |

The first review also suggests keeping the last s generations of copies and taking a weighted vote. This is not needed, because the collective memory already reaches the exact rate.

## What was cut

The Letter keeps 6 pages. The Supplemental Material shrank from 22 to 12 pages:

- **Replaced:** the s-norm proof of the old upper bound, the comparison of three rates, and the proof of the weaker entropy statements, because Theorem S4 is stronger.
- **Condensed:** the collective memory, repaired copies, the budget rule and the counterexamples, and the relation to earlier work.
- **Dropped:** the anisotropic-noise construction, the tables of half-lives and of simulation parameters, the washout figures, and the proposal of an experiment with resets.

All of this stays available in the revision of 12 December.

## Files and code

- **Figures:** three in the Letter and two in the Supplemental Material. File names and figure numbers now agree. Fig. 1 is the earlier Fig. 1 with small changes; Figs. 2, 3, S1 and S2 are new or redrawn.
- **New:** `sim/exact_rate.py`, `sim/noisy_gates.py` and their data; `checks/verify_inequalities.py`; `tests/test_exact_rate.py` and `tests/test_noisy_gates.py`.
- **Rewritten:** `checks/verify_constants.py`, `figures/figS.py`, `README.txt`.
- **Changed:** `sim/quoted_numbers.py` now asserts the statements about standard reservoirs; `sim/collective_memory.py` has updated theorem numbers; `scripts/reproduce_paper.py` runs the new checks, four at a time.
- **Removed:** `checks/verify_simple_proof.py` and `checks/verify_rates.py`, which tested the replaced proof, and the old figure sources. The snapshot of 12 December has them.
- **Data:** all simulations of standard reservoirs are unchanged. `sim/collective_memory.json` was regenerated with the updated script; every number agrees with the file of 12 December, and only run times and one label differ.
- **Half-lives of repaired copies** are now real numbers, ln 2/(−ln λ_r) = 6.6, 47, 1790 and 59 740 steps for k = 3, 5, 9 and 13. The earlier table listed the largest integer T with λ_r^T ≥ 1/2, so it had 6 and 59 739.

## Verification

- **Compilation:** built from a clean copy of the 51 source files, with no undefined references or citations and no overfull boxes. The Supplemental Material starts on page 7.
- **Length:** 18 pages. The Letter has 3628 of 3750 word-equivalents by `checks/aps_wordcount.py`, a local estimate, and the abstract has 596 of 600 characters.
- **Section numbers:** every Supplemental section number written out in the Letter matches the labels.
- **Unit tests:** 60 OK. Without mpmath: OK, 17 skipped. Without any third-party package: OK, 39 skipped.
- **`reproduce_paper.py check`:** success. It recomputes the numbers quoted in the text and tests the inequalities of the proofs on random instances.
- **`reproduce_paper.py build`:** success. All 5 figures are regenerated, the paper has 18 pages, and its text is identical to the final PDF.
- **Noisy-gate simulation:** the full run was done once for the final data (144 s on 8 cores). An exact enumeration for 3 data qubits and a direct simulation agree with it.
- **Two AI reviews of the proofs.** Two separate Claude sessions got only a frozen draft and were asked to break it.
  - Neither found an error in Theorem 1, Theorem 2, Eqs. (5) and (6), or a numbered statement.
  - They did find mistakes elsewhere, all corrected: the justification of the capacity bound, wrong attributions in the references, descriptions of earlier work that were too broad, the entropy cap for noise with an additional channel after it, and a simulated lifetime that was too high because the estimator was too crude (4540 layers for 28 qubits; the corrected value is about 3950).
  - They read a draft without the strong-noise bound of Sec. IV. That bound was checked by a second derivation and on random instances only.
- **Novelty:** a search of arXiv, OpenAlex and the web found no earlier work on the memory that a fresh qubit buys, apart from version 1. This is not proof that none exists.

## Open items

- **The authors have not yet reviewed the new proofs.** The most important ones are Proposition S3 and Theorem S4 (upper bound), Lemmas S10 and S11 (lower bound), and Lemmas S12 and S13 with the proof of Theorem 2 (noisy gates). The paper does not claim an author review.
- The Acknowledgments now say that Claude contributed the proofs of the upper bound in Theorem 1 and of Theorem 2. The authors have to confirm this wording.
- The statement about Theorem 3 of Xiong *et al.* concerns published work of others. It would be fair to contact those authors before submission.
- The title changed again, which matters for a PRL resubmission or revision and for the arXiv replacement.
- `scripts/prepare_arxiv.py`, `scripts/prepare_prl.py` and `scripts/prepare_prl_cover.py` were written for version 1. Check and update them before preparing a submission of version 2. `CITATION.cff` and the repository title also describe version 1.
- What the theory leaves open: how many qubits suffice for the exact rate, the doubly logarithmic gap for noisy gates, the rate for a logical qubit, and limits with feedback or non-Markovian noise.
