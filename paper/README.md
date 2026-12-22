# The two versions of the paper

| | Status | Paper | Source |
|---|---|---|---|
| **Version 2** | finished draft, not submitted; on hold until the journal decides on version 1 | [18 pages, 22 December 2026](memory_limits_prl_2026-12-22-v2i.pdf) | [prl-source/](prl-source/) |
| **Version 1** | submitted to PRL; [arXiv:2610.26228](https://arxiv.org/abs/2610.26228) | [25 pages, 19 October 2026](memory_limits_prl_2026-10-19-concise.pdf) | [frozen snapshot](versions/2026-10-19-submitted/canonical-source.zip) |

All other PDFs in this folder are earlier drafts, kept as records: those of version 2 are listed below, and the [preparation history](history.md) covers those from before the submission.

## Version 2: 22 December 2026, ninth edition (not submitted)

**The Fundamental Memory Ceiling of Noisy Quantum Reservoirs**, by Markus Baumann, Jonas Stein, and Claudia Linnhoff-Popien. This edition keeps the title, the structure, and most of the results of version 1 and replaces its scaling law by an exact rate.

On the `v2` branch, [`prl-source/`](prl-source/) holds version 2; the `main` branch keeps version 1 unchanged, and the tag `prl-submission-2026-10-19` marks the submitted state. Version 2 has not been submitted: the PRL submission and arXiv:2610.26228 below still carry version 1.

The paper has 18 pages: a Letter of 6 pages and 12 pages of Supplemental Material. Its results hold for depolarizing noise without feedback:

- **How long: an exact rate** (Theorem 1). With k fresh qubits per step, one bit survives 2^(kΛ) steps to leading order in the exponent, and no longer, whatever the size, dynamics, and encoding. Λ = Σ_j q^(2j)/(1−q^(2j)) is 10.4 at q = 0.9. Classical cooling with ideal global gates attains it. Senge ([arXiv:2612.01141](https://arxiv.org/abs/2612.01141)) earlier proved the first term, q²/(1−q²), with the same compression; the other terms and the matching upper bound are new.
- **Noisy gates** (Theorem 2). With one layer of two-qubit gates per step and noise on every qubit, memory is still exponential in k/(1−q), and this exponent is optimal up to a constant and a doubly logarithmic factor.
- **Size.** Too few qubits limit the memory as well: the exact rate needs at least about 3.1k retained qubits at q = 0.9 and 0.35k/(1−q) at weak noise, and every register that grows faster than k attains it (Theorem S10).
- **How much.** The state holds at most kq²/(1−q²) bits about its entire past, and a shift register holds at least 72% of this.
- **Rare refreshing.** If the k qubits are refreshed only every P steps, Λ(q^(2P)) replaces Λ(q²), again exactly. At q = 0.99, P = 100, and ε = 0.01, a memory of 10⁶ steps takes k ≥ 24.
- **Noisy circuits.** With k resets per layer and no feedback, only the last O_q(log n) + 2^([1+o(1)]Λk) layers affect the final state.
- **Other noise.** Every further process that removes entropy adds to k. Noise biased toward dephasing leaves Theorem 1 unchanged, with q = 1 − 4p_X.
- **Open problems.** Supplemental Sec. XI lists five, each with the best bounds known so far.

Files:

- [Complete PDF, 18 pages](memory_limits_prl_2026-12-22-v2i.pdf): Letter and Supplemental Material.
- [Frozen source snapshot](versions/2026-12-22-v2i/canonical-source.zip) and [provenance](versions/2026-12-22-v2i/provenance.json).
- [Changes, verification, and open items](../docs/manuscript-2026-12-22-v2i.md).
- [Draft submission files](submission/version-2-draft/README.md): Letter and Supplement as separate PDFs, source archive, and draft texts. Not submitted.
- [Calculator for the bounds](../src/fresh_qubits_memory/bounds.py).

<details>
<summary>Earlier editions of version 2 (11), kept as records</summary>

- 22 December, eighth edition, 18 pages: [PDF](memory_limits_prl_2026-12-22-v2h.pdf), [snapshot and provenance](versions/2026-12-22-v2h/), [notes with the credit to Senge](../docs/manuscript-2026-12-22-v2h.md);
- 22 December, seventh edition, 18 pages: [PDF](memory_limits_prl_2026-12-22-v2g.pdf), [snapshot and provenance](versions/2026-12-22-v2g/), [notes with the list of cuts](../docs/manuscript-2026-12-22-v2g.md);
- 22 December, sixth edition, 23 pages, with the longer Supplement: [PDF](memory_limits_prl_2026-12-22-v2f.pdf), [snapshot and provenance](versions/2026-12-22-v2f/), [notes](../docs/manuscript-2026-12-22-v2f.md);
- 22 December, fifth edition, 23 pages: [PDF](memory_limits_prl_2026-12-22-v2e.pdf), [snapshot and provenance](versions/2026-12-22-v2e/), [notes with the answers to version 1's open problems](../docs/manuscript-2026-12-22-v2e.md);
- 22 December, fourth edition, 23 pages: [PDF](memory_limits_prl_2026-12-22-v2d.pdf), [snapshot and provenance](versions/2026-12-22-v2d/), [notes](../docs/manuscript-2026-12-22-v2d.md);
- 22 December, third edition, 23 pages: [PDF](memory_limits_prl_2026-12-22-v2c.pdf), [snapshot and provenance](versions/2026-12-22-v2c/), [notes](../docs/manuscript-2026-12-22-v2c.md);
- 22 December, second edition, 23 pages: [PDF](memory_limits_prl_2026-12-22-v2b.pdf), [snapshot and provenance](versions/2026-12-22-v2b/), [notes with the list of terms](../docs/manuscript-2026-12-22-v2b.md);
- 22 December, first edition, 23 pages: [PDF](memory_limits_prl_2026-12-22-v2.pdf), [snapshot and provenance](versions/2026-12-22-v2/), [notes with a draft of the summary for the editor](../docs/manuscript-2026-12-22-v2.md);
- 21 December, 18 pages, *Fresh Qubits Set the Memory Limit under Depolarizing Noise*: [PDF](memory_limits_prl_2026-12-21-v2.pdf), [snapshot and provenance](versions/2026-12-21-v2/), [notes with answers to two reviews](../docs/manuscript-2026-12-21-v2.md);
- 12 December, 28 pages: [PDF](memory_limits_prl_2026-12-12-v2.pdf), [snapshot and provenance](versions/2026-12-12-v2/), [notes](../docs/manuscript-2026-12-12-v2.md);
- 11 December, 31 pages: [PDF](memory_limits_prl_2026-12-11-v2.pdf), [snapshot and provenance](versions/2026-12-11-v2/), [notes](../docs/manuscript-2026-12-11-v2.md).

</details>

Before submission, the authors still need to:

- check the new proofs line by line;
- confirm the AI Use Disclosure, which says that Markus Baumann reviewed the outputs;
- check the status of version 1 at PRL and decide how to send the revision, and replace the arXiv version.

## Version 1: PRL submission of 19 October 2026

**The Fundamental Memory Ceiling of Noisy Quantum Reservoirs**, by Markus Baumann, Jonas Stein, and Claudia Linnhoff-Popien.

The author-provided [APS confirmation](submission-records/prl-2026-10-19/README.md) shows **Submitted**, temporary ID **es2026oct16_693**, at 07:43 EDT on 19 October 2026. This is a submission, not an acceptance. The same paper is public as [arXiv:2610.26228](https://arxiv.org/abs/2610.26228).

![Figure 4 of version 1: an error-correcting reservoir uses fresh qubits to sustain memory; the simulated standard reservoirs stay far below it.](../docs/assets/memory-scaling.png)

*Figure 4 of version 1, with q = 0.9 and ε = 0.01.*

- [Complete manuscript, 25 pages](memory_limits_prl_2026-10-19-concise.pdf): Letter and Supplemental Material.
- [Files sent to PRL](submission/prl-2026-10-19-submitted/README.md): Letter (6 pages), Supplemental Material (19 pages), code and data, and cover letter.
- [arXiv source archive](submission/arxiv-2026-10-19-submitted/arxiv-source.zip), [build guide](submission/arxiv-2026-10-19-submitted/README.md), and [verification](submission/arxiv-2026-10-19-submitted/verification.json).
- [Editable source on `main`](https://github.com/eybmits/fresh-qubits-memory/tree/main/paper/prl-source), [frozen source snapshot](versions/2026-10-19-submitted/canonical-source.zip), and [provenance](versions/2026-10-19-submitted/provenance.json).
- [Scope and checks](../docs/manuscript-2026-10-19-submitted.md), [validation of the submitted files](versions/2026-10-19-submitted/local-artifact-verification.json), and [record of the arXiv upload](submission-records/arxiv-2026-10-19/README.md), written before the preprint was public.

## Earlier manuscripts

The [preparation history](history.md) describes all drafts from 15 to 19 October 2026. The very first manuscript, [fresh_qubits_pra.pdf](fresh_qubits_pra.pdf), is preserved unchanged.
