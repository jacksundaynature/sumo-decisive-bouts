# Sumo: decisive bouts, promotion criteria and hometown tournaments

Three AI-produced statistical reports on professional sumo, 1960–2026, with their scripts, outputs and AI reviews.

## 1. When a bout decides something (AMR-2026-015)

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

## 2. Promotion to yokozuna and ozeki (AMR-2026-016)

The records that preceded promotion to the two highest ranks, how the observed promotion fractions changed over
time, results after promotion, and (from version 2) candidates with the same record and different decisions,
results by group of the promotion record, and age at promotion. Same status as above: written by an AI system,
recomputed by a separate Claude instance, reviewed by OpenAI Codex (once for version 1 and once for the additions
of version 2; each time it recomputed the main tables from the definitions), revised each time, and not reviewed
again after the revision. **Not peer reviewed. No human has checked any computation.** The report does not evaluate any
promotion or non-promotion decision or any body that makes them, recommends nothing, and names no wrestler; it is
not anonymous, because rare cells of its tables can be matched to public records.

| Path | Contents |
|---|---|
| `papers/promotion-criteria/paper.md`, `check_numbers.md` | the paper and the source of each number |
| `reviews/REQ-303.md`, `reviews/ANS-303.md`, `reviews/response_to_ANS-303.md` | version 1: request, report (on the draft), responses |
| `reviews/REQ-304.md`, `reviews/ANS-304.md`, `reviews/response_to_ANS-304.md` | version 2: request, report (on the draft of the additions), responses. In the published copy of the report, five tables of the reviewer's recomputation are withheld because they repeat values that the revised paper no longer prints |
| `scripts/promotion/`, `outputs/promotion/` | first implementation (`yokozuna.py`, `yokozuna2.py`, `ozeki.py`; version 2: `yokozuna3.py`, `yokozuna4.py`, `ozeki2.py`, `age.py`), additional checks (`extra2_*.py`, `extra3_*.py`) and outputs |
| `scripts/promotion_verify/`, `outputs/promotion_verify/` | independent implementation and its outputs |

```
python3 scripts/analysis/fetch.py            # data/      (rankings and records)
python3 scripts/promotion/fetch_basho.py     # data_basho/ (tournament winners)
cd scripts/promotion
python3 -W ignore yokozuna.py  > ../../outputs/promotion/result_yokozuna.txt   # uses scripts/analysis/analyze4.py for the Elo part
python3 -W ignore yokozuna2.py > ../../outputs/promotion/result_yokozuna2.txt
python3 -W ignore ozeki.py     > ../../outputs/promotion/result_ozeki.txt
for f in extra2_prior extra2_power extra2_era extra2_drop extra2_multi extra2_rev_sep extra2_rev_cluster \
         extra2_rev_boot extra2_rev_censor extra2_rev_excl extra2_rev_lit extra2_rev_multi extra2_rev_manifest; do
  python3 -W ignore $f.py > ../../outputs/promotion/$f.txt
done
cd ../promotion_verify
python3 indep.py > ../../outputs/promotion_verify/out.txt
python3 indep_fgh.py record > ../../outputs/promotion_verify/out_fgh_record.txt
python3 indep_fgh.py field  > ../../outputs/promotion_verify/out_fgh_field.txt
```

`-W ignore` hides floating-point warnings printed by the linear-algebra library on some machines; the coefficients
are unchanged. Re-run in this layout with identical output: `yokozuna.py`, `yokozuna2.py`, `ozeki.py`, `indep.py`,
`indep_fgh.py record` and ten of the `extra2_*` programs (listed in `reviews/response_to_ANS-303.md`, item 14).
The others were not re-run after the paths were changed.

### Version 2 (age, results by group, same-record decisions)

Version 2 adds the scripts below. Birth dates come from sumo-api.com through `fetch_rikishi.py`, which writes
`rikishi_info.json` at the repository root. That file is listed in `.gitignore` and is not published, because birth dates
are personal data. Its SHA-256 is printed in `outputs/promotion/extra3_age.txt`, so a rebuilt copy can be compared with
ours. The version-2 outputs print only group summaries; the disclosure rules are in §13 of the paper.

```
python3 scripts/promotion/fetch_rikishi.py   # rikishi_info.json at the root (not published)
cd scripts/promotion
for s in yokozuna3 yokozuna4 ozeki2 age; do
  python3 -W ignore $s.py > ../../outputs/promotion/result_$s.txt
done
python3 -W ignore ../promotion_verify/indep_ijk.py > ../../outputs/promotion_verify/out_ijk.txt
for s in mixed groups age; do
  python3 -W ignore extra3_$s.py > ../../outputs/promotion/extra3_$s.txt
done
python3 -W ignore extra3_multi.py > ../../outputs/promotion/extra3_multi.txt               # reads the three outputs above
python3 -W ignore extra3_rev_field.py > ../../outputs/promotion/extra3_rev_field.txt
python3 -W ignore extra3_rev_disclosure.py > ../../outputs/promotion/extra3_rev_disclosure.txt   # a few minutes
```

`extra3_multi.py` must run after `extra3_groups.py`, `extra3_age.py` and `indep_ijk.py`. `yokozuna3.py`, `yokozuna4.py`, `ozeki2.py`
and `age.py` use the repository layout (two folders up). `indep_ijk.py` and the `extra3_*` scripts look for `data/` and
`data_basho/` in the first folder above themselves that has them; set `SUMO_ROOT` to override this. All eleven outputs above
were regenerated in this layout and matched the published files byte for byte (Python 3.9.6, NumPy 2.0.2,
SciPy 1.13.1). The review of version 2 is `reviews/ANS-304.md`, and the responses are in
`reviews/response_to_ANS-304.md`.

## 3. Win rates at the hometown tournament (AMR-2026-017)

Whether wrestlers win more often than an Elo rating expects at the tournament held in or near their registered
birthplace. Same status as the other reports: written by an AI system, recomputed by a separate Claude instance,
checked once against a pre-review checklist by another Claude instance, and reviewed twice by OpenAI Codex.
**Not peer reviewed. No human has checked any computation.** The report claims no irregularity, recommends nothing
and names no wrestler.


Paper: `papers/hometown/paper.md`. Number check: `papers/hometown/check_numbers.md`. Reviews (OpenAI Codex, two rounds): requests `reviews/REQ-305.md` and `reviews/REQ-306.md`, reports `reviews/ANS-305.md` (MAJOR REVISION) and `reviews/ANS-306.md` (MINOR REVISION), responses `reviews/response_to_ANS-305.md` and `reviews/response_to_ANS-306.md`. The revision after the second review has not been re-reviewed.

The scripts read the Makuuchi and Juryo records in `data/` (and, for `extra_home_makushita.py`, the Makushita records) and the birthplaces in `rikishi_info.json` at the repository root. Neither is published. Build them first:

```
python3 scripts/analysis/fetch.py          # Makuuchi and Juryo, 1958–2026, into data/
python3 scripts/analysis/fetch_ms.py       # Makushita, into data/
python3 scripts/promotion/fetch_rikishi.py # rikishi_info.json at the root (not published)
```

Then, from the repository root:

```
mkdir -p outputs/hometown outputs/hometown_verify
cd scripts/hometown
python3 -W ignore hometown.py > ../../outputs/hometown/result_hometown.txt
for s in multi hetero exc semi stake mde comp makushita rev_calendar rev_carry rev_threshold rev_sim; do
  python3 -W ignore extra_home_$s.py > ../../outputs/hometown/extra_home_$s.txt
done
cd ../hometown_verify
python3 -W ignore indep_home.py > ../../outputs/hometown_verify/out_home.txt
```

`extra_home_rev_sim.py` takes about 4 minutes; the others take under a minute each.

| Script | Output | Contents |
|---|---|---|
| `scripts/hometown/hometown.py` | `outputs/hometown/result_hometown.txt` | first implementation |
| `scripts/hometown_verify/indep_home.py` | `outputs/hometown_verify/out_home.txt` | independent implementation (imports nothing from the other scripts) |
| `scripts/hometown/extra_home_common.py` | — | shared code for the `extra_home_*` scripts |
| `extra_home_multi.py` | `extra_home_multi.txt` | Holm adjustment over a selected family of 41 comparisons |
| `extra_home_hetero.py` | `extra_home_hetero.txt` | dispersion of the within-wrestler contrasts |
| `extra_home_exc.py` | `extra_home_exc.txt` | tournaments without spectators or away from the usual venue |
| `extra_home_semi.py` | `extra_home_semi.txt` | semi-home definition |
| `extra_home_stake.py` | `extra_home_stake.txt` | excluding bouts at seven wins or seven losses |
| `extra_home_mde.py` | `extra_home_mde.txt` | detectable differences, post hoc margins, power for 1 pp |
| `extra_home_comp.py` | `extra_home_comp.txt` | composition of pooled residuals |
| `extra_home_makushita.py` | `extra_home_makushita.txt` | Makushita; rows dropped by the complete-record filter |
| `extra_home_rev_calendar.py` | `extra_home_rev_calendar.txt` | calendar imbalance; calendar-matched contrast; spacing of the matched neighbours |
| `extra_home_rev_carry.py` | `extra_home_rev_carry.txt` | Elo that ignores home bouts when updating |
| `extra_home_rev_threshold.py` | `extra_home_rev_threshold.txt` | wrestlers added or removed by the bout minimum (groups only) |
| `extra_home_rev_sim.py` | `extra_home_rev_sim.txt` | simulation with known home effects on the actual schedule |

Paths:

- `hometown.py` executes the definitions in `scripts/analysis/analyze4.py`, then sets the data folder to `data/` two folders above itself.
- `extra_home_common.py` uses `SUMO_ROOT` if it is set. Otherwise it uses the first folder above itself that contains `data/` and `rikishi_info.json`, and it sets the loader's data folder to that root.
- `indep_home.py` reads `data/` and `rikishi_info.json` two folders above itself.

Random seeds are fixed. A rerun in this layout reproduced every output byte for byte (also checked by the second reviewer for the previous revision).

The outputs contain aggregates only. No cell with fewer than three wrestlers is shown. The outputs, the paper and the published review documents were checked jointly so that no residual, win or sign value of a group of fewer than three wrestlers can be obtained by subtracting published values; contributor counts that would identify such a group within nested cells are withheld ("wh." in `out_home.txt`). See `check_numbers.md` and `reviews/response_to_ANS-306.md`. This does not guarantee anonymity against every possible linkage with external records. The paper names no wrestler or stable.

## Contents (report 1)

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
