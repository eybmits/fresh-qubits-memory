# Manuscript version 2: 11 December 2026

> **Superseded on 12 December 2026** by a shorter revision of version 2, 28 pages instead of 31: see [manuscript-2026-12-12-v2.md](manuscript-2026-12-12-v2.md). This file still describes the changes from version 1. Its page, figure and Supplemental section numbers refer to the revision of 11 December.

**Title:** *Fresh Qubits, Not Size, Set the Memory of Noisy Quantum Systems* (version 1: *The Fundamental Memory Ceiling of Noisy Quantum Reservoirs*).

**Status:** on the `v2` branch of the GitHub repository and not submitted; the `main` branch keeps version 1 unchanged. The Physical Review Letters submission of 19 October 2026 (temporary ID es2026oct16_693) and [arXiv:2610.26228](https://arxiv.org/abs/2610.26228) still carry version 1. Sending version 2 would need two author decisions:

- a PRL resubmission or revised submission, with a response letter;
- an arXiv replacement, which would also change the title.

The approved cover letter and the 100-word justification have not been updated for version 2. The repository title, `CITATION.cff`, `paper/manuscript.bib` and the submission records keep the version-1 title, because they describe what arXiv and PRL hold.

## Artifacts

- [Complete PDF](../paper/memory_limits_prl_2026-12-11-v2.pdf), 31 pages:
  - pages 1–6: Letter and references, the same length as version 1;
  - pages S1–S25: Supplemental Material.
- [Canonical source](../paper/prl-source/memory_limits_prl.tex).
- [Frozen source snapshot](../paper/versions/2026-12-11-v2/canonical-source.zip) and its [provenance](../paper/versions/2026-12-11-v2/provenance.json).
- Version 1 is preserved unchanged:
  - [submitted PDF](../paper/memory_limits_prl_2026-10-19-concise.pdf);
  - [snapshot and provenance](../paper/versions/2026-10-19-submitted/).
- Two superseded drafts of version 2 were never committed. Their PDFs, sources, snapshots and notes are kept outside Git:
  - `results/local/v2-draft1/`: the first draft, 34 pages, with an End Matter;
  - `results/local/v2-draft2/`: the second draft, 31 pages, with the version-1 title and abstract.

## Where version 2 comes from

1. **Rewrite plan.** The author supplied Part 1 of a rewrite plan: a new Theorem 1, replacement blocks for the main text, small edits, captions and new references. It was reviewed before it was applied; see "Deviations from the supplied plan". Parts 2–4 of the plan (End Matter and Supplemental proofs) were never supplied, so the new proofs were written in this session with Claude Opus 5.5 (Anthropic).
2. **First draft.** It added an End Matter and ran to 34 pages. The author judged the new results good but the draft too complicated, and asked for:
   - no End Matter, with its strong arguments moved to the Supplemental Material;
   - a simpler Theorem 1;
   - a shorter entropy section;
   - a big-picture conclusion;
   - the version-1 abstract and the readability of version 1;
   - few new pages.
3. **Second draft.** The Letter was rebuilt on the version-1 text, and the new results were added briefly.
4. **This version.** The author asked to focus the paper on four points, while keeping the clarity and readability of version 1, and proposed the new title:
   - a general no-go with a matching construction: Θ(log T) fresh qubits per step are necessary, not merely sufficient;
   - a transferable proof idea: the hybrid distance that lets hypercontractivity and reverse hypercontractivity work together, since entropy counting cannot work;
   - a strong construction: the collective memory, which runs algorithmic cooling against the noise, with rigorous finite-register bounds checked against the full register dynamics;
   - broad reach: the entropy-budget rule covers resets, amplitude damping and measurement-free error correction, and two counterexamples show that its assumptions are needed.

The main story is unchanged: fresh qubits, not size, set how long a noisy quantum system can remember.

## What changed relative to version 1

### Results

- **Theorem 1(i), sharper ceiling.**
  - The proof now runs in the Rényi order s ∈ (1,2], with a free parameter η of reverse hypercontractivity.
  - The Letter states log₂δ⁻¹ = kq²/(1−q²)² + O_q(√k) and keeps the simple form δ⁻¹ ≤ 2^{k/(1−q)²} for k ≥ 4.
  - The explicit rate is Corollary S6.
  - The version-1 proof is the case s = 2, η = 1−q. Every bound and figure of version 1 therefore stays valid, only looser.
- **Theorem 1(iii), new.** A collective memory with a large enough register has W(ε) ≥ (1−ε)e^{κ_kΛ(q²)} − 1.
  - Λ(x) = Σ_{m≥1} x^m/(1−x^m), and κ_k = k ln 2 − O(log k).
  - Sec. VI C gives κ_k explicitly: 0.23, 0.66, 1.18 and 5.44 for k = 4, 5, 6 and 13.
  - The Supplemental Material proves the slightly stronger form ⌈(1−ε)e^{κ_kΛ(q²)}⌉ − 1.
- **Rate bracket.** The Letter calls the asymptotic growth of log₂W_{q,k} per fresh qubit the *rate*: the number of times each additional fresh qubit doubles the longest memory.
  - It lies between Λ(q²) and q²/(1−q²)², which agree to order q⁴ at strong noise (Sec. III H).
  - At q = 0.9 the bounds are 10.4 and 22.4, and repaired copies reach 1.2.
- **Entropy cap (Corollary S3).** Every echo state, of any size, has n − S(ρ) ≤ kq²/(1−q²).
- **Information cap (Proposition S8).** One copy of an echo state holds at most kq²/{(1−q²)[1−h₂(ε)]} independent bits that can each be read with error ε. A weaker version covers expectation-value readouts. It is stated only in the Supplemental Material.
- **Measurement-free error correction (Sec. VII E).** With k fresh ancillas per round, a logical bit survives at most O_q(log n) + 2^{O_q(k)} rounds.

### Letter

- **Title.** *Fresh Qubits, Not Size, Set the Memory of Noisy Quantum Systems*. It is broader than "reservoirs", as the Beyond section is; the abstract and Fig. 1 state the scope: depolarizing noise, Markovian dynamics, no feedback.
- **Abstract.** Rewritten in the style of version 1, because its first sentence would have repeated the new title. It covers:
  - the exp[Θ(k)] law for any size, dynamics and encoding;
  - Θ(log T) fresh qubits per step as necessary, not merely sufficient;
  - explicit reversible circuits, the best of which runs algorithmic cooling against the noise;
  - the entropy budget, from resets to measurement-free error correction.

  It has 589 characters (version 1: 596).
- **No End Matter.** The Letter is 6 pages including references, as in version 1.
- **Introduction.** Version 1's first three paragraphs, the third slightly shortened, then one paragraph per point:
  - the necessity of Θ_q(log T) fresh qubits, with von Neumann's repetition code for sufficiency;
  - the proof idea: why counting entropy cannot work, and the hybrid distance that combines hypercontractivity with reverse hypercontractivity;
  - the rate bracket and the collective memory ("nearly half the upper rate at q = 0.9"), the reach of the budget rule with its counterexamples, and earlier limits (Fawzi et al., Nelson et al., Pastawski et al., Nayak et al., Singh and Datta).
- **Model section.** Version 1, without the sentence on which QRC protocols the model covers; the Beyond section covers resets.
- **Theorem 1.** Three parts, each with one displayed formula:
  - (i) the ceiling;
  - (ii) repaired copies, unchanged;
  - (iii) the collective memory.

  The paragraph after the theorem defines the rate and gives its bracket.
- **Proof steps.** Version 1's Steps 1–3, with the proof idea made explicit in Step 3:
  - neither measure of a difference shrinks on its own: copies pass a layer of noise almost intact, and fresh qubits can concentrate a difference further;
  - the hybrid distance V, defined in words, weighs one against the other and shrinks at every step.

  The information cap moved to Supplemental Sec. III G, and the k = 0 remark was dropped, to make room for the four points.
- **"Reservoirs that attain the limit."** Repaired copies as in version 1. The collective-memory paragraph:
  - uses the same rate unit as the theorem: 1.2 for copies, 10.4 for the collective memory;
  - describes the construction as algorithmic cooling run against the noise;
  - states that the finite-register bounds are rigorous and that the full dynamics of registers of up to 17 qubits confirms them;
  - quotes at least 1476 steps for a 17-qubit register at k = 5 (repaired copies: 309) and at least 2.9×10³⁰ steps for a 6401-qubit register at k = 13 (repaired copies: 3.9×10⁵).
- **Standard reservoirs.** The cold-qubit value is corrected to 6 (Ising).
- **"Beyond reservoirs: memory costs discarded entropy."** Resets, unital processes, the depolarizing component of generic unital noise, amplitude damping as a refrigerator, and the limit on measurement-free error correction. It now names both counterexamples:
  - pure dephasing, which has no depolarizing component, keeps a computational-basis bit forever;
  - Pauli errors drawn once and then repeated, which are non-Markovian although each step averages to depolarizing noise, never erase it.
- **Conclusion.** Big picture:
  - memory as an entropy budget;
  - Θ_q(log T) fresh qubits per step, necessary but not sufficient;
  - what this means for QRC;
  - the hybrid distance as a tool for other noisy processes;
  - the reset test, open problems, and the scope of the ceiling.
- **Captions.**
  - Fig. 1(b) names repaired copies and the collective memory.
  - Fig. 3(a) shows the two asymptotic rates.
  - Fig. 4 is renamed "Attaining the limit", and its panel (b) adds the collective memory.
- **Acknowledgments.** Disclose AI assistance. **The authors must confirm this wording.**

### Supplemental Material (25 pages; version 1: 19)

- **Sec. I, "How the proof works".** It now says why counting entropy cannot work, names the hybrid distance, and states that the noise enters the proof only through hypercontractivity and reverse hypercontractivity.
- **Secs. II–III: the upper bound in the s-norm.**
  - Explicit rate (Corollary S6).
  - Entropy cap.
  - The hybrid distance V of Eq. (S13), named as such in Sec. III D.
  - Memory bound and memory capacity.
  - Information cap (Sec. III G).
- **Sec. III H, "How tight are the bounds?".** It holds the arguments of the former End Matter:
  - the three rates, 1.2, 10.4 and 22.4 bits per fresh qubit at q = 0.9;
  - the ratio of the two bounds, 1.01, 1.06, 1.23 and 2.16 at q = 0.3, 0.5, 0.7 and 0.9;
  - the divisor-series argument for agreement to order q⁴;
  - the divergence of the ratio as q → 1;
  - a heuristic account of where the gap comes from.
- **Sec. V: repaired copies.** It includes the mid-circuit-reset test: half-lives of 34, 1162 and 35 182 steps at a 1% flip probability.
- **Sec. VI: the collective memory (new).**
  - Construction.
  - Domination by a worst-case chain.
  - Gaussian limit.
  - Compression and slow-descent lemmas.
  - Proof of Theorem 1(iii).
  - Finite registers and validation against the full register dynamics.
- **Sec. VII.**
  - Budget table.
  - General noise; Sec. VII C now has a label, because Sec. I refers to it.
  - Cooling noise.
  - Measurement-free error correction.
  - The two counterexamples (Sec. VII F).
- **Sec. IX.** Design lessons, relation to earlier work, and what the result does not say. "What is new" now also names the proof idea.
- **Numbering.**
  - Figures S1–S8; S5 is the collective memory.
  - Table S1: half-lives. Table S2: collective memory. Table S3: budget. Table S4: simulation parameters.

### Figures, code and data

- **Figures**, unchanged since the first draft:
  - Fig. 3(a): labels updated.
  - Fig. 4(b): the collective memory added.
  - Fig. S2: regenerated.
  - Fig. S5: new.
- **Code**, unchanged since the first draft:
  - `paper/prl-source/sim/collective_memory.py` and `collective_memory.json`;
  - `paper/prl-source/checks/verify_rates.py`;
  - `tests/test_collective_memory.py`;
  - updates to `scripts/reproduce_paper.py` and `docs/reproduction.md`.
- The bibliography is unchanged since the second draft.

## Changes in this revision, relative to the second draft

- **Title and abstract** as described above.
- **Introduction.** The end is reorganized into one paragraph per point. The sentence "Counting entropy alone does not give this ... the proof also tracks concentration" became a paragraph on the proof idea.
- **Theorem discussion.** "Rate" is defined once and used throughout the Letter, so that copies, the collective memory and the ceiling are compared in one unit.
- **Proof.** Step 3 names the hybrid distance and explains why it is needed. The information cap and the k = 0 remark left the Letter.
- **Collective memory.** Algorithmic cooling against the noise; rigorous finite-register bounds confirmed by the full dynamics; the same rate unit. The heuristic for why a slow descent is the cheapest crossing is kept in one sentence; the comparison with a one-step crossing is in Sec. III H.
- **Beyond reservoirs.** Both counterexamples are named.
- **Conclusion.** Adds the hybrid distance as a tool; the factor per fresh qubit is left to the theorem discussion.
- **Length.** The four points cost about 240 words. To stay within 3750, the revision also shortened the fading-memory paragraph, the Haar values for the input-qubit trend in the standard-reservoir section, and some repetitions.
- **Supplemental Material.** Secs. I, III D, VII C and IX B, as listed above.

## Deviations from the supplied plan

- **End Matter.** It is not used, at the authors' request. Its arguments are in Supplemental Sec. III H (rates), Sec. VI (proof of Theorem 1(iii)) and Sec. III G (information cap).
- **Theorem 1.**
  - Part (i) is stated in asymptotic form; the explicit rate is Corollary S6.
  - Part (iii) is stated with κ_k = k ln 2 − O(log k); the explicit κ_k is in Sec. VI C.
- **The rate display** of the first draft (Eq. (6)) is replaced by one sentence.
- **"Astronomical ceiling" paragraph.** It is left out of the Letter. Sec. III H gives the constants: about 2^245 time steps at k = 5, q = 0.9, ε = 0.01.
- **Information cap.** It is stated only in the Supplemental Material. Proposition S8(b) adds the caveat for expectation-value readouts. QRC readouts are expectation values, and the cap is then weaker by a factor of about 8 ln 2 (B/ε)².
- **Excessive claims removed.**
  - The collective memory meets the ceiling only to order q⁴, at strong noise.
  - Registers of 801 qubits reach about 90% of the exponent of 6401 qubits; the exact value is 89.7%.
- **References.**
  - The Xiong et al. scrambling paper has its own key, `Xiong2025scrambling`, because `Xiong2025` is a different paper.
  - Singh and Datta is cited as published: PRX Quantum 7 (2026), doi:10.1103/8rnj-667b.
  - Nayak et al. are discussed as the closest method: hypercontractivity with entropy dissipation.
  - The exp(n) times of Singh and Datta are reconciled with size independence: a global correction is non-unital, and its budget grows with n.
- **Stream construction.** As in the plan, the stream construction of the revised draft's Theorem 2 is left out.
- **Validation numbers.** The revised draft's validation table contained unconverged rates. Version 2 uses recomputed values: the largest ratio of bound to true rate is 24.9, not 12.
- **Half-lives.** The Letter's conclusion refers to the reset test of Sec. V instead of quoting the half-lives.

## Verification

- **Length.** 3747 word equivalents by the method of the APS length guide (limit 3750), counted with `checks/aps_wordcount.py`:
  - 2804 typeset words;
  - 96 for 6 displayed rows;
  - 847 for the figures.
  - The abstract has 589 characters (limit 600), measured on the PDF text.
  - This is a local estimate, not an APS eligibility decision.
- **Compilation.** pdflatex, bibtex, then pdflatex twice. 31 pages; the Supplemental Material starts on page 7. No undefined references or citations, no overfull boxes. Every hard-coded section number in the Letter matches the Supplemental labels.
- **Unit tests.** `PYTHONPATH=src python -m unittest discover -s tests -v`: 45 tests pass with the `paper` extra installed. The collective-memory tests need NumPy, SciPy and mpmath and are skipped without them, like the repository's other optional tests. This matches the two CI jobs that do not install the `paper` extra; it was checked with Python 3.11 and 3.13.
- **Pipeline.**
  - `python scripts/reproduce_paper.py check` succeeds (local manifest `results/local/paper-check-v2f/manifest.json`). It recomputes every quoted collective-memory number and runs `verify_rates.py`, `verify_constants.py` and `quoted_numbers.py`.
  - `python scripts/reproduce_paper.py build` succeeds (local manifest `results/local/paper-build-v2f/manifest.json`). It regenerates all 12 figures from the supplied data and compiles 31 pages, and its text layer is identical to that of the final PDF.
- **References.** No new entries since the first draft. There, the 14 new or updated entries resolved exactly against OpenAlex, by DOI or by title for the arXiv preprints.
- **Quoted numbers**, recomputed from the code:

| Quantity | Value |
|---|---|
| Rates at q = 0.9: copies, collective Λ(0.81), ceiling | 1.198, 10.378, 22.438 doublings per fresh qubit (collective ÷ ceiling = 0.46) |
| Ratio of the two bounds at q = 0.3, 0.5, 0.7, 0.9 | 1.01, 1.06, 1.23, 2.16 |
| Explicit ceiling at q = 0.9, k = 5 | log₂δ⁻¹ = 242.6 (leading term 112.2; version-1 rate 474.7) |
| Rényi-2 cap in the Letter, q = 0.9 | 8.53 pure qubits' worth per input qubit |
| Entropy cap and information cap at q = 0.9 (k = 5, ε = 0.01) | 4.263 bits per input qubit; 23.2 bits |
| κ_k for k = 4, 5, 6, 13 | 0.2275, 0.6617, 1.1768, 5.4357 |
| Theorem 1(iii) at q = 0.9, ε = 0.01 | W ≥ 10, 949, 199 204, 3.1×10²⁴ for k = 4, 5, 6, 13 (the Letter's form gives the same integers) |
| Collective memory, k = 5 | W ≥ 1476 (N = 17), 1 100 833 (N = 6401); repaired copies 309 |
| Collective memory, k = 13, N = 6401 | p_N = 1.73×10⁻³¹, W ≥ 2.86×10³⁰; repaired copies 3.9×10⁵ |
| Validation, 54 cases (q ∈ {0.5, 0.7, 0.9}, k ∈ {4, 5, 6}, N = 7–17) | bound ÷ true rate from 1.0 to 24.9; never below 1 |
| Half-lives at a 1% flip probability (q = 0.98), 1/3/5 copies | 34, 1162, 35 182 steps |

## Limits and open items

- **Proofs not independently reviewed.** The s-norm proof of Theorem 1(i) and the proof of Theorem 1(iii) are new and were written in this session. The authors have not yet reviewed them, so they need careful mathematical checking before submission.
  - `verify_rates.py` and the finite-register validation check stated steps numerically. They are not proofs.
  - King (2014, Corollary 2) and Cubitt et al. (2015, Corollary 14) are used within the ranges stated for them in version 1. Version 2 uses Cubitt et al. only with exponents in (0,1).
  - The account in Sec. III H of where the gap between the two rates comes from is heuristic. The paper labels it as such.
- **New claim in this revision: what the proof needs from the noise.** The Letter says that the proof "needs nothing else from the noise", and Supplemental Sec. I says that, apart from being a channel, the noise enters only through hypercontractivity and reverse hypercontractivity, so the argument carries over to any noise that obeys both with constants independent of n. This rests on reading the proof:
  - Lemma S2 uses only Eq. (S4), hypercontractivity;
  - Lemma S4 uses only Eq. (S5), reverse hypercontractivity, and that the noise is positive and trace preserving;
  - Proposition S5 combines them with the budget lemma, which concerns the injection step, not the noise.

  If the two inequalities hold with different constants, the last step of Proposition S5 may need δ replaced by min{δ, 1 − 2^{−(1−θ)}}, which is what "only the constants change" covers. No separate written proof was made for general noise. The authors should check this claim.
- **Title scope.** The title speaks of noisy quantum systems. The results hold for Markovian dynamics without feedback in which every qubit is depolarized at least as strongly as by D_q. The two counterexamples show that the limit fails otherwise. The abstract and Fig. 1 state this scope.
- **Open problems.** The optimal rate at weak noise and the memory for quantum information remain open, as the paper states.
- **AI disclosure.** The acknowledgment describes substantive AI assistance and says that Markus Baumann reviewed the outputs. The Code and data section says the same for the code. The authors must confirm the wording and complete that review before submission.
- **Figure environment.** The figures were built with matplotlib 3.11.2 (`/Users/superposition/Coding/qrc_memdim/.venv`). In this environment, the system matplotlib 3.11.0 dropped minus signs from axis labels.
- **Not part of this session.** Submission records, the cover letter, the justification, the arXiv package and the PRL handoff folders were not changed.
