# Manuscript version 2, ninth edition of 22 December 2026

**Title:** *The Fundamental Memory Ceiling of Noisy Quantum Reservoirs* (unchanged).

**Status:** the current version 2, for the `v2` branch, not submitted. It replaces the [eighth edition of the same day](manuscript-2026-12-22-v2h.md).

## Artifacts

- [Complete PDF](../paper/memory_limits_prl_2026-12-22-v2i.pdf), 18 pages: Letter (1–6) and Supplemental Material (S1–S12).
- [Frozen source snapshot](../paper/versions/2026-12-22-v2i/canonical-source.zip) and its [provenance](../paper/versions/2026-12-22-v2i/provenance.json).
- [Draft submission files](../paper/submission/version-2-draft/README.md).

## What changed

The edition answers a second review, which had read the [seventh edition](manuscript-2026-12-22-v2g.md). Title, structure, theorems, figures, and data are unchanged, and the paper is no longer than before.

| Point of the review | Check | Change |
|---|---|---|
| State the size crossover on page 1; drop "not size" from the abstract | numbers confirmed: 3.1, 34, and about 340 retained qubits per fresh one at q = 0.9, 0.99, and 0.999 | the introduction states the number of retained qubits needed and gives 3.1 and 34; the abstract starts "Fresh qubits set how long a large quantum system …"; the caption of Fig. 3 says that at q = 0.99 size would be the limit for reservoirs A and C |
| Present both limits together | the linear limit was stated only on page 4 | abstract and introduction now name it next to the exponential one |
| The limit rarely binds | true at weak noise with refreshing at every step: 2⁴⁰² steps for k = 1 at q = 0.99 | new, exact statement for rare refreshing: if the qubits are refreshed only every P steps, q^P replaces q. At q = 0.99 and P = 100, a memory of 10⁶ steps takes k ≥ 24 (ε = 0.01) |
| Say what others can build on | the PRL editorial of 7 December 2026 asks for a convincing case for future impact | new consequence for noisy circuits (only the last O(log n) + 2^(Λk) layers affect the final state) in the introduction; the conclusion says how later work can use the bound, the proof, and the rate, and names the main open questions |
| Noisy gates beat an idle qubit only for k ≥ 49, stated only in the Supplement | already in the Letter since the eighth edition | none |
| Move the core proof to End Matter | allowed by PRL, but not required | not done: the author had the End Matter removed in the sixth edition. The three steps of the proof are in the Letter, the full proof in Supplemental Secs. II and III |
| Expand the AI statement | correct: APS asks how the authors directed and verified the output | not done: only the authors can say this, see the open items |

**New statements.** Both follow from proofs that the paper already contained. *Rare refreshing* (Supplemental Sec. IX) replaces the paragraph on periodic supply of the eighth edition, whose general bound by the average supply is no longer in the paper. *Noisy circuits* (Supplemental Sec. III B) is Corollary S5 applied to the state before the last layers.

**Shortened to make room:** the second of the "two properties" in the introduction, the numbers 54 (qubits at q = 0.99 and k = 2) and 10⁶ (steps at k = 2) in the Letter, the last two sentences of the conclusion on what the limit does not cover, and some repetition.

## Verification

- **Unit tests:** 74 pass with NumPy, SciPy, and mpmath; without mpmath 21 of them are skipped, and without third-party packages 44.
- **Checks and build:** `python scripts/reproduce_paper.py check` and `build` pass; the text of the rebuilt paper is identical to the final PDF. `sim/exact_rate.py --check` asserts the new numbers, and `checks/verify_inequalities.py` tests the bound for rare refreshing on 1500 random instances of up to 3 qubits.
- **Limits:** about 3747 words (limit 3750) and 594 characters in the abstract (limit 600), by local counts.
- **Earlier work:** two web searches found no earlier statement of the consequence for noisy circuits. This is not a complete search.
- **AI review:** Separate Claude sessions read the new text in two rounds. In the first, a session that tried to refute the changes confirmed both new statements and their numbers, but found that the proof for rare refreshing, as worded, did not reach the stated number: the reverse inequality also has to be applied to the measurement. It also found a caption that claimed too much for reservoir B, a missing accuracy ε and a too broad word ("output") in the statement on circuits, an overclaim in the conclusion, and a wrong range of references. A session acting as a referee for PRL asked for a clearer case in the conclusion and named sentences that hid the assumption of ideal gates. All of these were corrected. In the second round, a session read only the corrected sentences, confirmed the closed gap in the proof, and asked for two changes of wording, which were made. Nobody has re-read these two, nor a phrase shortened in the abstract afterwards. None of this replaces a check by the authors.
- Numerical checks of proof steps are not proofs.

## Open items

- **The authors have not yet checked the new proofs line by line.** In order of importance: Proposition S3 and Theorem S4 (upper bound), Theorem S7 (lower bound), Theorem 2 (Sec. VI), Theorem S10, Proposition S13, and the paragraph on rare refreshing in Sec. IX.
- **AI Use Disclosure.** The policy of the American Physical Society asks for the tools, their use, and how the authors directed and verified the output. The present two sentences say little about the last point. The authors should add what they did once they have done it.
- **Relation to Senge's result:** the authors should confirm that the credit is right, and consider writing to Senge before a submission.
- **Version 1 is under review at PRL.** This version is meant for a revision or another journal.
- **Xiong *et al.*:** the paper says that a step in the proof of their Theorem 3 fails. They should hear this from the authors first.
