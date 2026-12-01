# Sources

All sources were checked on 2026-12-01. Downloads sit in the shared cache at <workspace>/cache.

## Paper

- Tjuatja, Neubig, Linzen, Hao. "What Goes Into a LM Acceptability Judgment? Rethinking the Impact of Frequency and Length." NAACL 2025 main conference. https://arxiv.org/abs/2411.02528v3. Version: arXiv v3 (2025-06-03). License: CC BY-NC-SA 4.0, per the arXiv abstract page. PDF https://arxiv.org/pdf/2411.02528v3, 14 pages, sha256 cd1e3cb2a8888e987eded54fad78726b769abeaabdba48bf2e85a899b3eae55d. Used for: method, evaluation, limitations and reported numbers. Cached at cache/arxiv-2411.02528v3/paper.pdf.
- arXiv source bundle https://arxiv.org/e-print/2411.02528v3 (same version and license). Used for: section text, Tables 2 and 4, and rendering Figures 2, 3 and 4 from their source PDFs. Cached at cache/arxiv-2411.02528v3/src/.

## Code and data

- https://github.com/lindiatjuatja/morcela, commit 1897ab59c3c26c7e4de6d6614517d7d4cff2926f, shallow clone. License: none (no LICENSE file in the tree). Used for: reading the Pythia scoring and linking-function code path. Private use only; the mechanism will be reimplemented. Cached at cache/repos/morcela.
- data/linguistic_inquiry_data.csv in that repo. It holds 725 minimal pairs (1,450 sentences) with acceptability ratings collected by Sprouse, Schutze and Almeida (2013), "A comparison of informal and formal acceptability judgments using a random sample from Linguistic Inquiry 2001-2010", Lingua 134, pages 219-248 (citation taken from the paper's bibliography, custom.bib). License: not stated in the repo; original terms not found. Used for: the human judgments the linking functions are fit to. Private use only.
- data/pile_unigram_logprobs.json in that repo, with unigram log probabilities for 80,332 token strings, computed by the paper's authors from The Pile. License: not stated. Used for: the unigram term u for Pythia models. Private use only.

## Models

- EleutherAI Pythia checkpoints on Hugging Face: https://huggingface.co/EleutherAI/pythia-14m-deduped, https://huggingface.co/EleutherAI/pythia-70m, https://huggingface.co/EleutherAI/pythia-160m, https://huggingface.co/EleutherAI/pythia-410m. License: apache-2.0 (model card metadata from the Hugging Face API). Each has a model.safetensors file. Used for: the development-slice baseline (14M deduped and 70M) and the sealed run (all 4). Revisions pinned on 2026-12-01 from the Hugging Face API: 14M deduped 7386d9a4ae45aef494a6e704910394def3037fc5, 70M a39f36b100fe8a5377810d56c3f4789b9c53ac42, 160M 50f5173d932e8e61f858120bcb800b97af589f46, 410M 9879c9b5f8bea9051dcb0e68dff21493d67e9d4f. Cached at cache/models/EleutherAI (14M and 70M only).

## Works cited from the paper's bibliography

- Leong and Linzen (2023), "Language Models Can Learn Exceptions to Syntactic Rules", known only from its entry in the paper's bibliography file (cache/arxiv-2411.02528v3/src) and the paper's Section 6 description. Used for: the closest prior work in IDEAS.md. Not opened.
- Sprouse, Yankama, Indurkhya, Fong and Berwick (2018), "Colorless Green Ideas Do Sleep Furiously: Gradient Acceptability and the Nature of the Grammar", The Linguistic Review 35(3), 575-599, doi 10.1515/tlr-2018-0005, known only from its bibliography entry and abstract there. Used for: prior work in GAP.md. Not opened.

## Other shortlisted paper

- Hu, Petty, Shi, Merrill, Linzen. "Between Circuits and Chomsky: Pre-pretraining on Formal Languages Imparts Linguistic Biases." ACL 2025. https://arxiv.org/abs/2502.19249v2, arXiv v2 (2025-05-27). License: CC BY 4.0, per the arXiv abstract page. Used for: the selection gate, from the arXiv metadata and abstract only.

## Professor pages

- https://tallinzen.net/ (his home page, fetched directly). Used for: title, leave status, email, office addresses and the FAQ link.
- https://docs.google.com/document/d/1gA9NTvHUHUpioswkT7BJ-X9fg5cXd-mX1Krl9lwtHoc/edit (his FAQ, exported as text). Used for: quoted contact and admissions instructions.
- https://cds.nyu.edu/team/tal-linzen/ and https://cds.nyu.edu/joint-faculty/ (NYU Center for Data Science). A direct fetch returned HTTP 403, so they were read through the Exa search index; the crawl date is unknown. Used for: the official title.
- https://caplabnyu.github.io/ (lab page, read through the Exa index). Used for: department wording and email.
- https://research.google/people/tallinzen/ (read through the Exa index). Used for: Google role since 2021.
- https://as.nyu.edu/faculty/tal-linzen.html (NYU Linguistics). It returned a JavaScript bot check (HTTP 202) and was not read.
- arXiv API, https://export.arxiv.org/api/query?id_list=2411.02528,2502.19249. Used for: titles, authors, dates and comments for both candidates.
