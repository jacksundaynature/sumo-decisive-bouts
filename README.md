# When a bout decides something

Win rates in professional sumo bouts with something at stake (the 7–7 mark on the last day, days 13–14,
an ozeki under demotion threat, the loss of Juryo status, a promotion run to ozeki), compared with the win
rates expected from an Elo rating, for the tournaments from January 1960 to November 2026.

**Read this first.** The paper was written by an AI system (Anthropic Claude). The computations were repeated
by a separate Claude instance with its own implementation, and the draft was reviewed once by a different AI
system (OpenAI Codex), which recomputed the main counts from the definitions. The revised text has not been
reviewed again. **Not peer reviewed. No human has checked any computation.** Novelty is not claimed beyond the
literature search described in the paper. The paper is a statistical description of published results: it does
not claim that any wrestler, bout or organisation was involved in any irregularity, the data cannot separate the
possible sources of an excess win rate, no wrestler is named, and nothing is recommended.

## Contents

| Path | Contents |
|---|---|
| `papers/decisive-bouts/paper.md` | the paper (AMR-2026-015) |
| `papers/decisive-bouts/check_numbers.md` | where each number in the paper comes from |
| `reviews/REQ-302.md`, `reviews/ANS-302.md` | the request to the AI reviewer and its report (on the draft) |
| `reviews/response_to_ANS-302.md` | the responses, item by item, including what was not done |
| `scripts/analysis/`, `outputs/analysis/` | first implementation and its outputs |
| `scripts/verify/`, `outputs/verify/` | independent implementation and its outputs |
| `scripts/paper/`, `outputs/paper/` | additional checks made for the paper |

Not included: the bout records themselves (rebuilt by the fetch scripts), the texts of the cited papers, and
the per-wrestler listing of the cross-check against a second source (it contains names; a summary of counts is
in `outputs/verify/src_check_summary.txt`). Comments in some scripts and the text of some outputs are in Japanese.

## Reproducing

Python 3 with numpy and scipy.

```
python3 scripts/analysis/fetch.py       # Makuuchi and Juryo, 1958–2026, into data/  (about one request per second)
python3 scripts/analysis/fetch_ms.py    # Makushita, into data/
cd scripts/analysis
python3 analyze.py  > ../../outputs/analysis/result_v1.txt    # Makuuchi + Juryo
python3 analyze2.py > ../../outputs/analysis/result_v2.txt    # Makuuchi + Juryo
python3 analyze3.py > ../../outputs/analysis/result_v3.txt    # three divisions
python3 analyze4.py > ../../outputs/analysis/result_v4.txt    # three divisions and two divisions, as stated in the output
python3 analyze5.py > ../../outputs/analysis/result_v5.txt    # three divisions
cd ../paper
for f in extra_5yr extra_watanabe extra_miyake extra_suzuki extra_missingdays extra_rev_records \
         extra_rev_ranks extra_rev_tables extra_rev_multiplicity extra_rev_makushita; do
  python3 $f.py > ../../outputs/paper/$f.txt
done
cd ../verify
python3 run_real.py        # writes out_real.txt and real_models.pkl next to the script
python3 run_sim.py         # needs real_models.pkl; see the header of each script for arguments
```

Division filters: `analyze.py`, `analyze2.py` and the loader of `scripts/verify/` (`common.load`) read only the
Makuuchi and Juryo files, even when Makushita files are present in `data/`. `analyze3.py`, `analyze4.py`,
`analyze5.py`, `scripts/verify/v3_lib.py` and `scripts/paper/extra_rev_makushita.py` request the third division
explicitly. The scripts in `scripts/verify/` write their outputs and intermediate `.pkl` files next to
themselves; the copies in `outputs/verify/` are the saved runs. The `v2_*` and `v3_*` scripts build on
`v2_base.py` and `v3_lib.py` and are run in the order given in the paper's §13 table.

What was re-run after the division filters were added: `analyze.py`, `analyze2.py`, `run_real.py`, and
`extra_5yr.py`, `extra_watanabe.py`, `extra_missingdays.py`, `extra_rev_ranks.py`; each output was identical to
the saved file. The other programs were not re-run after that change, and the simulation outputs were not
regenerated. `extra_srccheck.py` and `scripts/verify/src_check/` need pages downloaded by
`scripts/verify/src_check/fetch.sh`, which are not included.

The source of the records can change; the numbers in the paper are from a download made on 2026-12-20.

## Licence

Apache License 2.0 (see `LICENSE`).
