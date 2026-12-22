# Manuscript version 2, sixth edition of 22 December 2026

**Title:** *The Fundamental Memory Ceiling of Noisy Quantum Reservoirs* (unchanged).

**Status:** superseded by the [seventh edition of the same day](manuscript-2026-12-22-v2g.md), which shortens the Supplement. Not submitted. It replaced the [fifth edition of the same day](manuscript-2026-12-22-v2e.md), which stays in the repository.

## Artifacts

- [Complete PDF](../paper/memory_limits_prl_2026-12-22-v2f.pdf), 23 pages: Letter (1–6) and Supplemental Material (S1–S17).
- [Frozen source snapshot](../paper/versions/2026-12-22-v2f/canonical-source.zip) and its [provenance](../paper/versions/2026-12-22-v2f/provenance.json).

## What changed

The author asked for three things: no End Matter, the memory-limit plot of version 1 (its Fig. 3) back in the Letter, and the graph of version 1 back in Fig. 1(c). Title, structure, theorems, and data are unchanged.

**The plot of version 1 is Fig. 3 again, updated:**

- **Panel (a)** shows the proven bounds at q = 0.9 and ε = 0.01 instead of a sketch: the upper bound for every size, and the memory guaranteed by 6401 register qubits. The boxes give the form of the best bounds at large k, which have the same rate.
- **Panel (b)** compares reservoirs with 36, 100, and 36 qubits. The 10 qubits of version 1 no longer work: there, the size limit of Eq. (4) is tighter than the limit set by k, so "same bound" would be false.
- **Reservoir C** has k = 5 instead of 4. The proven ranges for k = 2 and k = 5 do not overlap (at most 10^14.7 against at least 10^15.2 steps), so "higher limit" is a proven statement. For k = 4, they overlap.
- **Labels:** "within reach" is now "within the limit", because a reservoir of this size need not reach the limit.

**Fig. 1(c) is the graph of version 1 again:** straight lines, a dashed line for the longest memory, and formulas at the line ends. The formulas now give the exact rate, and the two bounds are parallel because they have the same slope at large k. The graph is schematic: the true gap grows with k, but only as √k.

**The End Matter is gone:**

| Former part | Now |
|---|---|
| Appendix A, short proof of the upper bound | removed, because Supplemental Secs. I–III contain the full proof; the explanation why the bounds match is in Sec. I |
| Appendix B and Fig. 5, noisy gates | Supplemental Sec. VI and Fig. S4 |
| Appendix C, open problems | Supplemental Sec. XII |
| Fig. 3 of the fifth edition, rate and size | Fig. S3, unchanged |

The former Figs. S3–S6 are now Figs. S5–S8, with unchanged pictures.

**Shortened to make room in the Letter:** the example of a burst supply (29%, still in Supplemental Sec. IX), a sentence that announced the two noise inequalities, and a few phrases. The paragraph on code and data at the end of Supplemental Sec. XI was removed, because the Letter says the same.

## Verification

- **Unit tests:** 74 pass with NumPy, SciPy, and mpmath; without mpmath 21 of them are skipped, and without third-party packages 44.
- **Checks and build:** `python scripts/reproduce_paper.py check` and `build` pass; the build redraws all twelve figures, and the text of the rebuilt paper is identical to the final PDF.
- **Fig. 3:** its script asserts that the ranges for k = 2 and k = 5 do not overlap and that Eq. (4) is weaker than the upper bound for all three reservoirs.
- **Moved figures:** the eight renumbered or regenerated pictures are identical to those of the fifth edition, pixel by pixel.
- **Limits:** about 3747 words (limit 3750) and 595 characters in the abstract (limit 600), by local counts.
- **AI review:** a separate Claude session read a draft of the changes and recomputed the numbers of Fig. 3. It found no error in numbers, proofs, or references. It did find labels and captions of Fig. 3 that claimed too much, an open problem that no longer named the best known bound (energy relaxation), and unclear sentences. All of these were corrected; no separate session has read the corrected text or the new Fig. 1(c), which was drawn later. This does not replace a check by the authors.

## Open items

- **The authors have not yet checked the new proofs line by line.** The [fifth edition](manuscript-2026-12-22-v2e.md#open-items) lists them; this edition adds no new proof.
- **Confirm the AI Use Disclosure before submission.** Its second sentence says that Markus Baumann reviewed the outputs.
- The drafts of an arXiv comment and a cover-letter paragraph in the [fifth edition](manuscript-2026-12-22-v2e.md#what-version-2-answers-drafts-for-later-use) still apply; the paper now has 12 figures instead of 11.
