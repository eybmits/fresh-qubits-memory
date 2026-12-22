# Manuscript version 2, third edition of 22 December 2026

> **Superseded on the same day** by a fourth edition with a stronger lower bound and corrected statements on hardware: see [manuscript-2026-12-22-v2d.md](manuscript-2026-12-22-v2d.md).

**Title:** *The Fundamental Memory Ceiling of Noisy Quantum Reservoirs* (unchanged).

**Status:** the current version 2, for the `v2` branch, not submitted. It replaces the [second edition of the same day](manuscript-2026-12-22-v2b.md), which stays in the repository.

## Artifacts

- [Complete PDF](../paper/memory_limits_prl_2026-12-22-v2c.pdf), 23 pages: Letter with End Matter (1–7) and Supplemental Material (S1–S16).
- [Frozen source snapshot](../paper/versions/2026-12-22-v2c/canonical-source.zip) and its [provenance](../paper/versions/2026-12-22-v2c/provenance.json).

## What changed

**No theorem, proof, number, or data point changed.**

- **Fig. 1 is new.** It brings back the page 1 figure of version 1 in an updated form. Panel (a) shows the systems that the limit covers, with quantum reservoirs and measurement-free error correction as overlapping subsets. Panel (b) shows that the upper bound, valid for every system, and the lower bound, attained by one system, have the same slope Λ(q²) at large k. Version 1 could show only that both bounds are exponential in k. The figure is a schematic, not a plot of data.
- **Figure numbers:** Figs. 1–4 of the second edition are now Figs. 2–5, and their source files are renamed to match.
- **AI Use Disclosure:** reduced to the two sentences of version 1. The only additions are "derivations and proofs" and the second model version, because the proofs of the new theorems were developed with these tools.
- **Shortened** to stay within the length limit; the Supplemental Material still has the details:
  - simulations: the sentences on the Haar reservoirs and on the idle qubit;
  - other noise: the remarks on crosstalk and on generic unital noise;
  - the sentence on the washout of the initial state, now a reference to Supplemental Sec. VIII;
  - the captions of Figs. 2 and 4, and parts of the conclusion.

## Verification

- **Unit tests:** 62 pass with NumPy, SciPy, and mpmath; without mpmath 19 of them are skipped, and without third-party packages 41.
- **Checks and build:** `python scripts/reproduce_paper.py check` and `build` pass; the build redraws all eleven figures, and the text of the rebuilt paper is identical to the final PDF.
- **Limits:** about 3738 words (limit 3750) and 581 characters in the abstract (limit 600), by local counts.
- No separate reviewer has read this edition.

## Open items

- **Confirm the AI Use Disclosure before submission.** Its second sentence, restored from version 1, says that Markus Baumann reviewed the outputs. For this version, that includes the new proofs (Proposition S3, Theorems S4 and S12, and Theorem 2).
- The other open items of the [first edition](manuscript-2026-12-22-v2.md#open-items) still apply.
