# Paper selection: Tal Linzen, NYU


## Candidate 1: Between Circuits and Chomsky: Pre-pretraining on Formal Languages Imparts Linguistic Biases

- Venue and year: ACL 2025 (arXiv comment "ACL 2025 Camera Ready"); arXiv 2502.19249v2, updated 2025-05-27.
- Authors (arXiv metadata): Michael Y. Hu, Jackson Petty, Chuan Shi, William Merrill, Tal Linzen. Linzen is last author, 5 of 5. Affiliations were not checked: the arXiv API returned none and the PDF was not opened.
- Open access: https://arxiv.org/abs/2502.19249v2, CC BY 4.0 (arXiv abstract page).
- Code and license: not checked, because the compute gate failed first.
- Data and license: not checked, same reason.
- Feasibility gate: authorship pass; access pass; artifact not checked; data not checked; compute fit FAIL; scale FAIL. The method trains transformers on formal languages and then on natural language. The abstract's headline result uses "a 1B-parameter language model trained on roughly 1.6B tokens of natural language". Pretraining from scratch at a size where the transfer effect shows cannot fit in 30 minutes on this CPU. No smaller scale with a documented effect was found in the abstract, and the body was not read.
- Substance scores: not scored, because the paper failed the gate.

## Candidate 2: What Goes Into a LM Acceptability Judgment? Rethinking the Impact of Frequency and Length

- Venue and year: NAACL 2025 main conference (arXiv comment "Accepted to NAACL 2025 (Main Conference)"); arXiv 2411.02528v3, updated 2025-06-03; v1 2024-11-04.
- Authors and affiliations (author block of the arXiv v3 source): Lindia Tjuatja (Carnegie Mellon University), Graham Neubig (Carnegie Mellon University), Tal Linzen (New York University), Sophie Hao (New York University). Linzen is author 3 of 4.
- Open access: https://arxiv.org/abs/2411.02528v3, CC BY-NC-SA 4.0 (arXiv abstract page). PDF sha256 cd1e3cb2a8888e987eded54fad78726b769abeaabdba48bf2e85a899b3eae55d, 14 pages.
- Code: https://github.com/lindiatjuatja/morcela (linked in the paper's abstract footnote), commit 1897ab59c3c26c7e4de6d6614517d7d4cff2926f. No LICENSE file: the shallow clone holds only README.md, data/ (2 files) and src/ (6 Python files). The code therefore stays in private/ and the mechanism gets reimplemented. Stack per the README: torch, transformers, datasets, scikit-learn, scipy, pandas, all installed with pip. Nothing compiles from source.
- Data: data/linguistic_inquiry_data.csv in the repo holds 725 minimal pairs (1,450 sentences) from Sprouse, Schütze and Almeida (2013), with z-scored Likert, magnitude estimation and forced-choice columns. data/pile_unigram_logprobs.json holds Pile unigram log probabilities for 80,332 token strings. Neither file states a license, so the raw sentences stay in private/ and public files carry only aggregate statistics.
- Models: EleutherAI Pythia 14M (deduped), 70M, 160M and 410M on Hugging Face. All 4 have model.safetensors, and the model card metadata gives the license as apache-2.0. No API key, no trust_remote_code.
- Feasibility gate:
  - authorship: pass
  - access: pass
  - artifact: pass, with two limits. The code is private-only, and a reading of the released scripts found path and argument mismatches (listed in READ_COVERAGE.json open_questions; none were run). The mechanism is small: per-token log probabilities from a causal LM, then a 4-term linear regression scored with 5-fold cross-validation.
  - data: pass, private-only.
  - compute fit: pass by estimate, unrun. The job is 1,450 short sentences times 4 models of at most 410M parameters, forward passes only, so it should fit well under 30 minutes on CPU. No timing was measured.
  - scale: pass. The effect shows at the smallest sizes. MORCELA r with human ratings rises 0.375 (14M), 0.457 (70M), 0.569 (160M), 0.613 (410M) in Table 2. SLOR read off Figure 2 is about 0.31, 0.37, 0.44 and 0.47 at the same 4 sizes. The fitted beta falls from 0.892 to 0.756 and gamma rises from 8.211 to 10.987 over these 4 sizes (Table 2).
- Substance scores (100 points):
  - scientific value: 21 of 30. A two-parameter linking function changes how LM probabilities are compared with human acceptability ratings and shows SLOR's fixed corrections are too large. It is a method for evaluation, not a new model.
  - centrality: 18 of 25. LM evaluation against human judgments is his stated area, and his lab studies acceptability and psycholinguistics. He is a middle author, not first or last.
  - headroom: 14 of 20. The fit is per model on one English dataset (n = 1,450). Cross-validation is unseeded, per-phenomenon behaviour is not reported, and the released code has inconsistencies to check.
  - scale invariance: 13 of 15. The MORCELA over SLOR gap and the beta trend both appear between 14M and 410M. The largest gains (+0.17 r over SLOR) are reported at 6.9B and 12B, which this laptop will not run.
  - application and fit: 9 of 10. Computational linguistics and LM evaluation with small CPU models and no paid API matches Harsh's stated area.
  - total: 75 of 100.

## Chosen paper

Chosen paper: What Goes Into a LM Acceptability Judgment? Rethinking the Impact of Frequency and Length (Tjuatja, Neubig, Linzen, Hao; NAACL 2025; arXiv 2411.02528v3).

Why it won: it is the first of the 2 shortlisted papers to pass the gate, and the only one that does. Its primary result (Figure 2, Pythia panel, with the Figure 3 ablations and the Table 2 parameters) needs only inference with small public checkpoints and a small regression on data that ships with the code. The reproduction targets Pythia 14M to 410M, the 4 smallest of the 9 sizes the paper reports. Results at 1B and above stay unrun.
