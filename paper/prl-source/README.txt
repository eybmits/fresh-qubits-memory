Fresh Qubits Set the Memory Limit under Depolarizing Noise -- source files of version 2, revision of December 21, 2026
Markus Baumann, Jonas Stein, and Claudia Linnhoff-Popien
Quantum Applications and Research Laboratory (QAR-Lab), Ludwig-Maximilians-Universitaet Muenchen
Project repository: https://github.com/eybmits/fresh-qubits-memory

Status: not submitted. The PRL submission of October 19, 2026 and arXiv:2610.26228 carry version 1, "The Fundamental
Memory Ceiling of Noisy Quantum Reservoirs". In the repository, docs/manuscript-2026-12-21-v2.md lists what changed,
how it was checked, and what the authors still have to review. Earlier versions, with their own README files, figures,
and checks, are preserved under paper/versions/ and in the git history.

Manuscript (REVTeX 4.2, prl option): one file with the Letter followed by the Supplemental Material
  pdflatex memory_limits_prl && bibtex memory_limits_prl && pdflatex memory_limits_prl && pdflatex memory_limits_prl
  memory_limits_prl.bbl is included for submission systems that do not run BibTeX.
  For a submission, the Letter alone is the file up to \bibliography{refs}; the Supplemental Material (pages S1, S2, ...)
  is uploaded as its own PDF. It cites the reference list of the Letter, which also contains the references cited only
  in the Supplemental Material, through the note of the Supplemental-Material reference.
  Length of the Letter:  python3 checks/aps_wordcount.py memory_limits_prl.tex . /tmp/memory-limits-wordcount
  (local estimate with the method of the APS length guide, limit 3750 words; not an editorial decision)

One command from the repository root checks all numbers, or rebuilds all figures and the paper in a separate folder:
  python scripts/reproduce_paper.py check --output-dir results/local/paper-check
  python scripts/reproduce_paper.py build --output-dir results/local/paper-build

Figures (final PDFs in this folder, sources in figures/; run the commands inside figures/)
  Fig. 1   fig1.pdf   python3 fig1a.py && pdflatex fig1.tex     the task and the model
  Fig. 2   fig2.pdf   python3 fig2.py                           exact rate, two laws, size versus supply
  Fig. 3   fig3.pdf   python3 fig3c.py && pdflatex fig3.tex     memory built from noisy gates
  Fig. S1  figS1.pdf  python3 figS.py                           the collective memory
  Fig. S2  figS2.pdf  (same script)                             standard reservoirs
  All figures are drawn at their printed size with 8 pt text; figures/figstyle.py and figures/tikzstyle.tex hold the
  shared style (blue = memory and lower bounds, red = noise and upper bounds, purple = input, greys = standard
  reservoirs). Matplotlib needs LaTeX with helvet and cm-super, and must not be version 3.11.0, which drops minus signs.

Numbers behind the theorems (Python 3 with numpy, scipy, mpmath); each script has a --check option
  sim/exact_rate.py         rate Lambda(q^2), explicit bounds and Table S1, size limit, information law, bound for noisy
                            gates, counterexample to a memory rate independent of k; writes exact_rate.json; --check also
                            asserts the numbers quoted in the text
  sim/collective_memory.py  exact bounds p_N for finite registers and their validation against the full register dynamics
                            for N <= 17; writes collective_memory.json (a few minutes)
  sim/noisy_gates.py        simulation of the memory of Theorem 2 for all register sizes with n <= 160, test of the
                            corruption rule under injected faults, constants of the proof; writes noisy_gates.json (two to
                            three minutes on 8 cores)

Tests of the proofs
  checks/verify_inequalities.py  every inequality of Supplemental Secs. I, II, V, and VII and the strong-noise
                                 bound of Sec. IV on random instances
  checks/verify_constants.py     closed formulas, lemmas on the collective memory, and constants on parameter grids
  These are numerical checks of stated steps, not proofs.

Standard reservoirs (Supplemental Sec. VIII)
  sim/qrc_sim.py            density-matrix simulator and estimator of the memory depth
  sim/campaign.py           all runs: python3 campaign.py main|cold|noise [ising|haar], python3 campaign.py tau
  sim/run_all.sh            the whole campaign (use scripts/run_prl_campaign.py of the repository for new runs)
  sim/test_sim.py           test of the simulator against the exact response of repaired copies
  sim/validate_pairs.py     test of the estimator against a much larger set of history pairs
  sim/quoted_numbers.py     prints the simulation numbers and asserts the statements of the text
  Data: results_main, results_cold, results_noise, results_tau, validate_pairs (JSON). results_<mode>_ising/haar are the
  raw outputs that merge.py combines. In the code, the transverse field is called h and the evolution time tau.
  sim/exact_numbers.* and sim/rep_curve.* belong to version 1; a check in paper/versions/ still reads them.
