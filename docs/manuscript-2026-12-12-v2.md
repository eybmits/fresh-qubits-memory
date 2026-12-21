# Manuscript version 2, shortened: 12 December 2026

> **Superseded on 21 December 2026** by a revision with new results and 18 pages instead of 28: see [manuscript-2026-12-21-v2.md](manuscript-2026-12-21-v2.md). The status, theorem, figure and section numbers below refer to the revision of 12 December.

**Title:** *Fresh Qubits, Not Size, Set the Memory of Noisy Quantum Systems*.

**Status:** the current revision of version 2, on the `v2` branch, not submitted. It replaces the revision of 11 December 2026, which stays in the repository. The `main` branch keeps version 1, and the PRL submission and [arXiv:2610.26228](https://arxiv.org/abs/2610.26228) still carry version 1. The changes from version 1, and the decisions needed before submission, are in [manuscript-2026-12-11-v2.md](manuscript-2026-12-11-v2.md).

## Artifacts

- [Complete PDF](../paper/memory_limits_prl_2026-12-12-v2.pdf), 28 pages:
  - pages 1–6: Letter and references, unchanged in length;
  - pages S1–S22: Supplemental Material, 3 pages shorter than on 11 December.
- [Frozen source snapshot](../paper/versions/2026-12-12-v2/canonical-source.zip), 52 files, and its [provenance](../paper/versions/2026-12-12-v2/provenance.json).
- The revision of 11 December: [PDF](../paper/memory_limits_prl_2026-12-11-v2.pdf), 31 pages, and [snapshot and provenance](../paper/versions/2026-12-11-v2/).

## Amendment of 14 December 2026

Two sentences now say only what is true. The authors have not yet reviewed the new proofs and code, so version 2 no longer says they have:

| Where | Before | After |
|---|---|---|
| Acknowledgments | Markus Baumann reviewed the outputs and takes responsibility for the final content. | Markus Baumann takes responsibility for the final content. |
| Supplemental Sec. X | Markus Baumann reviewed the code using the checks of Secs. VI E and VIII and comparisons with the exact results of Secs. IV and V. | The code passes the checks of Secs. VI E and VIII. |

No automated check compares the simulator with the washout of Sec. IV, so the new Sec. X sentence names only the checks that run.

Nothing else changed: the PDF text differs from the earlier PDF only in these two sentences, and the paper still has 28 pages and 3613 words. The PDF and the source snapshot were replaced in place. The earlier files are in commit `3542b0d`, and the [provenance record](../paper/versions/2026-12-12-v2/provenance.json) lists the hashes of both. The reproduction check and the full rebuild were rerun and passed, and the rebuilt text is identical to the amended PDF.

## Where this revision comes from

The author supplied a plan to cut version 2 from 31 to about 22–23 pages and asked whether it served clarity and readability. Checked against the PDF and the source, the plan had two problems:

- **Some cuts saved almost no space.** Figs. S2, S5 and S7 are rows of three panels across the page. Removing panels leaves a row of the same height.
- **Some cuts removed content that the paper relies on**, for example the anisotropic-noise construction and the validation of the simulations.

The author agreed to a clarity-first variant. It keeps every theorem, proof, table and cited work, and drops figures whose numbers are already in the text.

## Changes

### Letter

- **Fig. 1 removed.** The schematic of the scope used notation (𝒩, 𝒬, ℰ) that appeared nowhere else, and its panel (c) repeated Fig. 3(a). The figures are now numbered 1–3.
- **Assumptions stated in the text.** The model section now says that the upper bound needs only Markovian depolarizing noise on every qubit, k fresh qubits per time step, and no classical feedback. Fig. 1 had listed these.
- **Information cap in Step 1.** Applied to the von Neumann entropy, the purity argument gives at most kq²/(1−q²) bits of information about past inputs in an echo state of any size, 4.3 per input qubit at q = 0.9 (Supplemental Sec. III G).
- **Citation.** "Sec. IX B" of the Supplemental Material is now "Sec. IX", because Sec. IX has no subsections.
- **Length.** 3613 of 3750 words, down from 3747. That leaves 137 words for changes requested in review. The abstract is unchanged.

### Supplemental Material

| Where | Change |
|---|---|
| Start | The table of contents is replaced by a roadmap paragraph. |
| Sec. I | The three steps of the proof are one numbered sentence; the roadmap moved to the start. |
| Sec. III G | Gains one sentence from the removed "Design lessons": keeping J bits needs about 0.22J input qubits per time step at q = 0.9 and ε = 0.01, whatever the size. |
| Sec. III H | Fig. S2 keeps only the rates panel, with the axis "Bits per fresh qubit" as in the text. Its other panels restated Eq. (S24) and the k = 5 numbers given in the text. |
| Sec. IV | Fig. S3 removed. Both bounds are kept, and the exact washout times are added: 44, 75 and 91 time steps for m = 1, 1000 and 31 623, against 44, 77 and 93 for the upper bound (q = 0.9, ε = 0.01). |
| Sec. V | Fig. S4 removed; Table S1 has the half-lives. |
| Sec. VII C | Gains the anisotropic-noise construction from Sec. V, as "A matching construction". New sentence: s_M ≤ q_M by the factorization, and s_M = q_M = 0.96 for the Pauli example, so there the upper and lower bounds hold with the same noise parameter. |
| Sec. VII D | Fig. S6 removed; the proof is unchanged. |
| Sec. VIII | Fig. S8 removed; its numbers are in the text. Table S4, the validation, and Fig. S7 (now Fig. S4) are unchanged. |
| Sec. IX | Now only "Relation to earlier work". "Design lessons" and the parts of "What the result does not say" that repeated the Letter are removed. The caveats the Letter lacks are kept as the last paragraph. The exponential-concentration citations moved into the paragraph on quantum reservoir computing. |
| Sec. X | The file inventory is left to the source README; the AI-disclosure sentence is kept. |

The Supplemental figures are now S1 (noise caps the purity), S2 (the three rates), S3 (the collective memory) and S4 (simulations of standard reservoirs).

### Files and code

- **Removed:** `fig1.pdf`, `figures/fig1.tex`, `figS3.pdf`, `figS4.pdf`, `figS6.pdf`, `figS8.pdf`.
- **Changed:**
  - `figS2.pdf` and `figures/figS.py`: only the four printed Supplemental figures are made.
  - `README.txt`: describes the current figures.
  - `scripts/reproduce_paper.py`: new figure list, and a new check that recomputes the washout times quoted in Sec. IV and compares them with `sim/exact_numbers.json`.
- **File names are kept**, so `fig2.pdf`–`fig4.pdf` print as Figs. 1–3, and `figS1.pdf`, `figS2.pdf`, `figS5.pdf` and `figS7.pdf` print as Figs. S1–S4. `README.txt` lists the mapping.
- **Data are unchanged.** `sim/exact_numbers.json` and `sim/results_cold*.json` still back numbers in the text.

## Verification

- **Compilation:** built from a clean copy of the 52 tracked source files, with no undefined references or citations and no overfull boxes. The Supplemental Material starts on page 7, and the bibliography is unchanged.
- **Section numbers:** every Supplemental section number written out in the Letter matches the labels.
- **Length:** 3613 word-equivalents with `checks/aps_wordcount.py`: 2795 typeset words, 96 for 6 display rows, and 722 for the figures.
- **Unit tests:** 45 OK. Without NumPy, SciPy and mpmath (Python 3.11): OK, 25 skipped.
- **`reproduce_paper.py check`:** success, including the new washout check.
- **`reproduce_paper.py build`:** success. All 7 figures are regenerated, the paper has 28 pages, and its text is identical to the final PDF.
- **Content:** the rewritten Supplemental paragraphs were compared with the revision of 11 December. The validation of Sec. VIII C and the numbers of Sec. VII D keep their committed wording.

## Open items

These are unchanged from [11 December](manuscript-2026-12-11-v2.md):

- The authors still have to review the new proofs: the s-norm proof of Theorem 1(i), the proof of Theorem 1(iii), and the statement that the proof uses the noise only through the two inequalities.
- The new sentence on s_M ≤ q_M in Sec. VII C should be checked too.
- Once that review has happened, it should be stated again in the Acknowledgments and in Supplemental Sec. X, which no longer claim it (see the amendment above). The authors also have to confirm the wording of the AI disclosure.
- Sending version 2 needs a PRL resubmission or revision with a response letter, and an arXiv replacement.
