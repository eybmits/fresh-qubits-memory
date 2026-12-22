# Manuscript version 2, seventh edition of 22 December 2026

**Title:** *The Fundamental Memory Ceiling of Noisy Quantum Reservoirs* (unchanged).

**Status:** superseded by the [eighth edition of the same day](manuscript-2026-12-22-v2h.md), which credits earlier work by Senge. Not submitted. It replaced the [sixth edition of the same day](manuscript-2026-12-22-v2f.md), which stays in the repository with its longer Supplement.

## Artifacts

- [Complete PDF](../paper/memory_limits_prl_2026-12-22-v2g.pdf), 18 pages: Letter (1–6) and Supplemental Material (S1–S12).
- [Frozen source snapshot](../paper/versions/2026-12-22-v2g/canonical-source.zip) and its [provenance](../paper/versions/2026-12-22-v2g/provenance.json).
- [Draft submission files](../paper/submission/version-2-draft/README.md).

## What changed

The author asked for a simpler Supplement and at most 18 pages in total. The Supplement went from 17 to 12 pages. **The Letter is unchanged** except for its pointers to the Supplement and its list of references.

**Kept:** every proof behind a claim of the Letter, both reservoirs, the noisy-gate memory with its simulation, the information limit, one row of simulation figures, other noise, earlier work, and the open problems.

**Cut or shortened.** The sixth edition still has all of it:

| Part | Now |
|---|---|
| Washout of initial states, own section and figure | a remark after Corollary S5 |
| Figures on the error-correcting and the algorithmic-cooling reservoir, washout, and amplitude damping | removed; their numbers that matter are in the text |
| Two figures on standard reservoirs | one figure with three panels (Fig. S3) |
| Table of correct and bounded error probabilities; table of processes that remove entropy | one sentence each |
| Half-lives, closed form of the upper bound, bound for strongly noisy gates, burst supply (29%), entropy removed by damping in detail, bound on a logical qubit at q ≤ 2/3 | removed; no claim of the Letter uses them |
| Overview, earlier work, open problems | shorter; five open problems instead of six |

**Two proofs are new and shorter:**

- **Theorem S10 (register size).** The size of the error term is unchanged, k²/N + log k. The proof now uses one binomial coefficient and a Taylor bound instead of Gaussian integrals, and it holds for k ≥ 2 instead of k ≥ 4. New is the statement that a number of register qubits proportional to k already attains a fixed fraction of the rate.
- **Proposition S13 (upper bound for noisy two-qubit gates).** The constant is twice as large as before, k/ν instead of k/(2ν) with ν = 1 − q. The Letter claims optimality only up to a large constant, so its text does not change.

**Clearer:** each symbol now has one meaning within a section, compression is defined through the index of a string, the proofs say what each step is for, and the match between the two bounds is explained at the start of Sec. V.

**New numbering:** Fig. S1 is rate and size (was S3), Fig. S2 noisy gates (was S4), Fig. S3 simulations (was S7 and S8). Simulations are Sec. VIII (was X), earlier work Sec. X (was XI), open problems Sec. XI (was XII).

## Verification

- **Unit tests:** 74 pass with NumPy, SciPy, and mpmath; without mpmath 21 of them are skipped, and without third-party packages 44.
- **Checks and build:** `python scripts/reproduce_paper.py check` and `build` pass; the build redraws all seven figures, and the text of the rebuilt paper is identical to the final PDF. The checks of Theorem S10, Proposition S13, and Theorem 1(i) were rewritten for the new proofs.
- **Limits:** about 3747 words (limit 3750) and 595 characters in the abstract (limit 600), by local counts.
- **AI review:** Five separate Claude sessions advised on what to cut, and eight others reviewed the result in three rounds. The first round (two proof checks, an audit of what was lost, a new reader, and a review of the selection) found no error in the theorems and no claim of the Letter without support. It did find a wrong word in the new proof of Theorem S10 ("smallest" instead of "smallest positive"), an incomplete definition of the noisy-gate circuit, a sentence on general noise that was false for the size limit, an overclaim on the memory capacity, and several unclear passages. The second round (one session that tried to refute every change, one copy editor) found small errors in five sentences, most of them written after the first round, among them a bound rounded down instead of up. All of these were corrected. The final check of the last edits required no changes; afterwards, two phrases were clarified (the Pauli error probabilities in Sec. IX and the bound of Xiong et al. in Sec. X), and no separate session has read these two. None of this replaces a check by the authors.
- Numerical checks of proof steps are not proofs.

## Open items

- **The authors have not yet checked the new proofs line by line.** In order of importance: Proposition S3 and Theorem S4 (upper bound), Theorem S7 (lower bound), Theorem 2 (Sec. VI), Theorem S10, Proposition S13. The last two are new in this edition.
- **Confirm the AI Use Disclosure before submission.** Its second sentence says that Markus Baumann reviewed the outputs.
- **Version 1 is under review at PRL.** This version is meant for a revision or another journal.
- **Xiong *et al.*:** the paper says that a step in the proof of their Theorem 3 fails. They should hear this from the authors first.
