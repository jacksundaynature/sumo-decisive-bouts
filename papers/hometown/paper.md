# Win rates at the hometown tournament in top-division sumo, 1960–2026

2026-12-20 (version 1)

> **Status.** This paper was written by an AI system (Anthropic Claude). The computations were done twice: by a *first implementation* (`scripts/hometown/hometown.py`; output `outputs/hometown/result_hometown.txt`) and by a separate Claude instance that was not shown the first implementation or its numbers and wrote an *independent implementation* (`scripts/hometown_verify/indep_home.py`; output `outputs/hometown_verify/out_home.txt`).
>
> The additional computations for this paper (`scripts/hometown/extra_home_*.py`) were written by the author of this draft. They use the bouts and Elo expectations of the first implementation and were not recomputed by the independent implementation, except where stated. The two implementations do not use identical specifications; the differences are listed in §2.5.
>
> *Review.* The paper received two reviews by OpenAI Codex.
>
> 1. *First review* (`reviews/ANS-305.md`, MAJOR REVISION). Working from the raw data with a program that did not import ours, the reviewer reproduced:
>    - all 378,898 Elo expectations of the first implementation exactly, and the counts of bouts, tournaments and wrestlers (189,449; 400; 862, of whom 780 have a Japanese prefecture);
>    - every count, mean, standard error, positive count and weighted mean of Table 3, and all 30 counts and means of Table 4 (bootstrap intervals within Monte Carlo error);
>    - the frozen-rating, 20- and 50-bout, stake-exclusion, semi-home and Makushita contrasts, the win-count and absence checks, the composition values and both fake-mapping values;
>    - the heterogeneity statistics of Table 6, the region-level results for the unusual tournaments, the multiplicity counts and the detectable differences.
>
>    The reviewer also found a cell recoverable by subtraction and a path dependency of the first implementation. The paper was revised (`reviews/response_to_ANS-305.md`).
> 2. *Second review* (`reviews/ANS-306.md`, MINOR REVISION). The reviewer judged 9 of the 13 required changes resolved and the other 4 partly resolved. They reproduced, again from the raw data, the forecasts of all 196,964 matched bouts (maximum difference zero), the calendar, carry-over and threshold computations of §5 at the published precision, and the simulation of §5.3 with fresh draws (1,000 replications per setting). Running the published scripts in the repository layout, they regenerated all 14 outputs byte for byte. The remaining items (suppression of counts across the release, the calendar specification, the reading of the simulation ratios, the significance level, one source pointer) were addressed (`reviews/response_to_ANS-306.md`).
>
> *Internal check.* After the second review, another Claude instance checked the paper against the outputs with a checklist (about 150 numbers; no mismatch) and listed wording and specification issues, which were addressed.
>
> **The revision after the second review has not been re-reviewed.** The paper is not peer reviewed, and **no human has checked any computation.**
>
> We do not claim novelty for any statement. Where we say that we did not locate earlier work, this refers only to the sources we searched, as listed in §9.
>
> This paper is a statistical description of published bout results and of the birthplaces published for wrestlers.
>
> - It does not claim that any wrestler, bout or organisation was involved in any irregularity.
> - It cannot separate the possible sources of a difference (crowd support, travel, familiarity, motivation, scheduling).
> - No wrestler or stable is named, and nothing is recommended.
> - The material is not anonymous: birthplace is a public attribute, and small groups could be matched to public records. No cell with fewer than three wrestlers is shown. The published outputs and documents were checked jointly so that no residual, win or sign value of a group of fewer than three wrestlers can be obtained by subtraction, and contributor counts that would identify such a group within nested cells are withheld (§11). This does not guarantee anonymity against every possible linkage with external records.
>
> Labels:
>
> - **[known]** stated in a cited source.
> - **[computed]** deterministic computation from the data.
> - **[bootstrap]** 95% percentile interval from resampling; the unit and the number of replicates are given at each place.
> - **[permutation]** two-sided sign-flip test of a mean of within-wrestler contrasts, $p=(b+1)/(B+1)$; its exact interpretation needs assumptions stated in §3.
> - **[simulated]** simulation with a fixed seed.
> - **[verified]**, or **†** after a table cell: this count, mean or standard error was obtained at the displayed precision by both implementations, with the same definition and selection.
>
> Intervals, $p$-values and simulation results are never labelled [verified].

## Abstract

**Data.** We describe whether wrestlers in the top two divisions of professional sumo win more often than an Elo rating expects at the tournament held in or near their registered birthplace. Of the six annual tournaments, three are held in Tokyo and one each in Osaka, Nagoya and Fukuoka. The data are the 189,449 recorded bouts between Makuuchi and Juryo wrestlers in the 400 tournaments from January 1960 to November 2026. The outcome is the *residual*: the result minus the Elo-expected win probability, in percentage points (pp). "Home" is defined by prefecture (the venue's prefecture equals the birthplace) or by region (the venue and the birthplace are in the same one of four regions).

**Primary contrast.** The primary quantity is a within-wrestler Elo-residual contrast: a wrestler's mean residual at the home regional tournament minus the same wrestler's mean residual at the other two regional tournaments. It uses bouts against opponents who are not at home, for wrestlers with at least 30 such bouts on each side. These are 176 of the 250 wrestlers with home bouts at a regional tournament under the region definition (54 of 79 under the prefecture definition); the results do not describe the other wrestlers.

- Region: the estimated mean contrast is +0.07 pp (176 wrestlers; SE 0.54 **[verified]**). Its nominal normal 95% interval, using SD($d$)/$\sqrt n$, is −0.99 to +1.14 pp.
- Prefecture: the contrast is +0.54 pp (54 wrestlers; SE 1.07 **[verified]**; interval −1.55 to +2.63).
- With the Tokyo tournaments as comparison, the contrasts are +0.26 and +0.39 pp.

These are intervals for the selected wrestlers' residual contrasts under stated sampling assumptions. They do not establish a corresponding bound on a causal home advantage.

**Simulations and calendar-matched contrast.** We simulated the actual schedule with Elo updating, taking the true strengths from the real rating trajectories. Under that model, the mean estimate was 80–97% of an injected direct home effect of 1 or 2 pp; this ratio includes a small negative mean at zero effect, and the response to the injected effect itself was close to one. The standard error was approximately calibrated under that model. A calendar-matched version of the contrast, added after the first review, compares each home tournament with the nearest earlier and later other regional tournaments. It gives +0.96 pp for the region definition (163 wrestlers; SE 0.57; interval −0.16 to +2.09; sign-flip $p$ = 0.094, the smallest $p$ among the within-wrestler contrasts reported) and +1.50 pp for the prefecture definition (52 wrestlers; SE 1.11; interval −0.68 to +3.68). The values therefore depend on how the comparison is matched in time and on the observations and wrestlers that the matching retains.

**Sensitivity checks.** No primary or sensitivity mean contrast rejects zero at the nominal two-sided 5% level under the reported reference tests. These include ratings that ignore home bouts, ratings frozen at each tournament's start, a wider "semi-home" definition, exclusion of bouts at seven wins or losses, and other bout minimums. Point estimates nevertheless depend on cohort selection and specification, particularly under the prefecture definition: lowering the minimum from 30 to 20 bouts adds eight wrestlers with a mean contrast of +10.4 pp and moves the estimate to +1.81 pp.

**Pooled comparisons.** Pooled comparisons of all bouts of home wrestlers are secondary. Residuals vary with career stage (+2.4 pp in a wrestler's first six tournaments, −3.0 pp in tournaments 49–96) and with origin (+1.28 pp for wrestlers born outside Japan, −0.16 pp for those born in Japan). The pooled region value of −0.64 pp is accompanied by −0.27 pp for the same wrestlers away from home.

**Other analyses.**

- No comparison in a selected family of 41 survives a Holm adjustment.
- The dispersion of the contrasts between wrestlers exceeds an exchangeable-residual reference, but this cannot be interpreted as calibrated evidence for or against differences between wrestlers.
- The few tournaments held without spectators or away from their usual venue allow no statement.

**Earlier work.** In the sources we searched, we did not locate an earlier multi-wrestler comparison of home and away tournaments against an opponent-adjusted expectation.

## 1 Introduction

**Background.** Professional sumo holds six 15-day tournaments (basho) a year: in January, May and September in Tokyo, in March in Osaka, in July in Nagoya (Aichi prefecture) and in November in Fukuoka. Each wrestler's birthplace (shusshin) is printed on the ranking sheet and announced before every bout **[known]** (ABEMA TIMES 2019). At the regional tournaments, wrestlers from the host area are called local (*go-tōchi*) wrestlers, and a press report describes neighbouring prefectures as "semi-local" for the Nagoya tournament **[known]** (news website article, 2024). Home advantages have been reported in individual sports such as judo and tennis; for these studies we saw search summaries only, so the statement is not labelled [known] (§9).

**Approach.** We describe win rates relative to an Elo expectation. The main design compares each wrestler with themselves: residuals at the home regional tournament against those at the other regional tournaments. This removes a constant wrestler-specific offset; it does not by itself remove career drift, calendar patterns, changes in opponents, selection into continued participation or feedback through the ratings (§5).

**Questions.**

1. *Is the within-wrestler residual contrast at the home regional tournament different from zero?* (§3) Neither primary contrast rejects zero at the nominal two-sided 5% level under the stated reference calculations. Intervals are given, with their assumptions.
2. *How does the contrast relate to a direct home effect?* (§5) Under one simulation model, its mean responds to an injected effect with a slope close to one, with a small negative mean at zero effect. A calendar-matched version is larger. The quantity is a residual contrast, not a causal effect.
3. *Why are pooled comparisons secondary?* (§4) Residuals vary with career stage and origin, so zero is not an automatic reference for a pooled group.
4. *Do the contrasts vary between wrestlers?* (§6) Their dispersion exceeds an exchangeable reference, but this is not calibrated evidence.
5. *What happened in the tournaments without spectators or away from the usual venue?* (§7) Too few bouts for any statement.
6. *How many comparisons were made, and how large a contrast could have been detected?* (§8)

§9 lists earlier work and how much of each source we read. Limitations are in §10 and files in §11.

## 2 Data and definitions

### 2.1 Bouts and Elo

**Source.** The bout records are the day-by-day tournament records of Makuuchi and Juryo published by sumo-api.com, as in the first paper of this series (AMR-2026-015).

**Complete-record filter.** We retain roster rows only when the record array contains exactly 15 entries. This filter is applied before bouts and rating histories are constructed. It discards 20 Makuuchi and 64 Juryo rows over 1958/01–2026/11 (`extra_home_makushita.txt`; `out_home.txt` line 4).

**Bouts.** A bout is used if both wrestlers' retained records name each other on that day and give one win and one loss. Walkovers and absences are not bouts. From 1960/01 to 2026/11 there are 189,449 such bouts, or 378,898 *bout-sides* (each bout counted once for each wrestler) **[verified]** (`result_hometown.txt` line 1; `out_home.txt` line 6), in 400 tournaments (first implementation, `result_hometown.txt` line 1). Three tournament files have no roster: 1958/01, which was held but has no roster in the data source, and 2011/03 and 2020/05, which were cancelled (`out_home.txt` line 3).

**Elo.** Each wrestler has an Elo rating that starts at 1600 at a first appearance in Makuuchi and 1500 in Juryo. Before each bout the expected win probability is $p=1/(1+10^{(E_B-E_A)/400})$; after it both ratings move by $K(\text{result}-p)$ with $K=12$. Ratings are updated bout by bout within a day and carried across tournaments; the first tournament with records is 1958/03. Only bouts from 1960/01 are analysed. The *residual* of a bout-side is the result (1 or 0) minus $p$, in pp. Over all bout-sides it is zero by construction (`out_home.txt` line 6).

### 2.2 Birthplace and the definitions of home

**Birthplace.** Birthplaces are the `shusshin` field of the wrestler list of sumo-api.com, read from `rikishi_info.json`. `scripts/promotion/fetch_rikishi.py` builds that file at the repository root; it is not published. The prefecture is the part of the field before the first comma. All 862 wrestlers with bouts from 1960 have an entry, and 780 have a Japanese prefecture (`out_home.txt` line 7; the first implementation reports no missing birthplace, `result_hometown.txt` line 2). The field is the registered birthplace, which need not be where a wrestler grew up.

**Definitions of home.**

- *Prefecture definition:* a wrestler is at home when the venue's prefecture (Tokyo, Osaka, Aichi or Fukuoka) equals the birthplace.
- *Region definition:* a wrestler is at home when venue and birthplace are in the same region:
  - Kanto (Tokyo, Kanagawa, Saitama, Chiba, Ibaraki, Tochigi, Gunma) for the Tokyo tournaments;
  - Kinki (Osaka, Hyogo, Kyoto, Nara, Wakayama, Shiga) for Osaka;
  - Tokai (Aichi, Gifu, Mie, Shizuoka) for Nagoya;
  - Kyushu (Fukuoka, Saga, Nagasaki, Kumamoto, Oita, Miyazaki, Kagoshima) for Fukuoka.
- *Semi-home definition* (a sensitivity check, §5):
  - Osaka and the prefectures bordering it (Hyogo, Kyoto, Nara, Wakayama);
  - for Nagoya, Aichi, Mie and Gifu plus the prefectures named as "semi-local" in a press report (Shizuoka, Nagano, Toyama, Ishikawa, Fukui) **[known]**;
  - Fukuoka and the prefectures bordering it (Saga, Kumamoto, Oita);
  - for the Tokyo tournaments, the Kanto region as in the region definition. This matters for the Tokyo comparison and for excluding opponents who are at home.

Wrestlers born outside Japan have no home tournament under any definition.

### 2.3 Venues and exceptions

**Venues.** January, May and September are Tokyo; March is Osaka; July is Nagoya; November is Fukuoka.

**Exceptions after 1958** **[known]** (Wikipedia, "Honbasho" and "本場所"):

- 2011/03 was cancelled.
- 2020/03 was held in Osaka without spectators.
- 2020/05 was cancelled.
- 2020/07, 2020/11 and 2021/03 were held in Tokyo instead of Nagoya, Fukuoka and Osaka.

Both implementations treat the three relocated tournaments as Tokyo tournaments. 2020/03 counts as Osaka. 2011/05, a "technical examination" tournament in Tokyo, counts as Tokyo. Changes of hall within the same city are not distinguished.

### 2.4 Estimands

**Primary.** For each wrestler with a home regional tournament (Osaka, Nagoya or Fukuoka), take bout-sides against opponents who are not at home in that tournament under the same definition. The within-wrestler Elo-residual contrast $d_i$ is the mean residual at the home regional tournament minus the mean residual at the comparison tournaments. The comparison is either the other two regional tournaments or the Tokyo tournaments. Wrestlers need at least 30 such bout-sides on each side. This selects 176 of the 250 wrestlers with home bouts at a regional tournament under the region definition, and 54 of 79 under the prefecture definition (Table 4, "Regional tournaments"). The results describe these wrestlers, not the others. We report:

- the unweighted mean of $d_i$, its standard error SD($d$)/$\sqrt n$ and the nominal normal 95% interval;
- the number of positive $d_i$;
- a two-sided sign-flip test **[permutation]**;
- from the independent implementation, a weighted mean with weights $n_h n_c/(n_h+n_c)$.

Bouts between two wrestlers who are both at home are excluded from the contrast; their two residuals cancel exactly (393 such bouts under the prefecture definition, 4,712 under the region definition; `out_home.txt` lines 117–118).

**Secondary.** The pooled residual of home wrestlers in bouts against opponents who are not at home, with intervals resampling tournaments or wrestlers **[bootstrap]**.

### 2.5 The two implementations

**Shared choices.** The two implementations share the complete-record filter, the bout definition, the Elo specification, the venues and exceptions, the definitions of home, the 30-bout minimum and the exclusion of opponents who are at home.

**Differences.**

- *Pooled breakdowns.* The first implementation prints the breakdowns by period, division and days for the regional tournaments only. The independent implementation prints them over all tournaments and, for periods, also for the regional tournaments.
- *Fake mapping (§5).* The first implementation excludes opponents who are at home under either the fake or the real prefecture definition; the independent implementation excludes only those at home under the fake mapping.
- *Random draws.* The bootstrap intervals use different random draws (2,000 replicates each).
- *Checks in the independent implementation only:* the permutation tests, weighted means, frozen-rating contrasts, 20- and 50-bout minimums, detectable differences, win counts without Elo, the within-wrestler absence comparison and the composition checks.

## 3 Within-wrestler contrasts

Table 3. Within-wrestler Elo-residual contrast, home regional tournament minus comparison tournaments, opponents not at home, at least 30 bout-sides on each side (pp) **[computed] [permutation]** (`result_hometown.txt` lines 24 and 46; `out_home.txt` lines 74–77; permutation and weighted columns from the independent implementation, 20,000 flips).

| Definition | Comparison | Wrestlers | Bout-sides, home / comparison | Mean | SE | Nominal 95% interval | Positive | Permutation $p$ | Weighted mean |
|---|---|---|---|---|---|---|---|---|---|
| Prefecture | other regional | 54† | 5,706 / 11,318 | +0.54† | 1.07† | −1.55 to +2.63 | 29† | 0.61 | +0.26 |
| Prefecture | Tokyo | 54 | 5,706 / 17,177 | +0.39 | 0.84 | −1.26 to +2.04 | 25 | 0.65 | +0.31 |
| Region | other regional | 176† | 16,918 / 33,939 | +0.07† | 0.54† | −0.99 to +1.14 | 94† | 0.89 | −0.05 |
| Region | Tokyo | 176 | 16,918 / 47,882 | +0.26 | 0.51 | −0.73 to +1.26 | 86 | 0.60 | −0.24 |

**Reading the table.** None of the four contrasts rejects zero at the nominal two-sided 5% level under these reference calculations. The weighted means are smaller than the unweighted ones and change sign for the region definition. For the region definition, the estimated mean within-wrestler Elo-residual contrast is +0.07 pp. Its nominal normal 95% interval is −0.99 to +1.14 pp, using SD($d$)/$\sqrt n$. This is an interval for the selected wrestlers' residual contrast under the stated sampling assumptions; it does not establish a corresponding bound on a causal home advantage (§5).

**Assumptions behind the standard errors and tests.** The SE treats wrestler-level contrasts as independent. Sign-flip $p$-values additionally require a sign-symmetry assumption for their exact interpretation. These assumptions have not been established for the dependent observational contrasts: different wrestlers' contrasts share bouts, opponents, tournaments and rating histories. The simulation of §5.3 gives one model-based check; under its model, the spread of the estimate across replications was close to the mean reported SE, and nominal 95% intervals covered the injected value in 91–98.5% of replications.

**Equivalence.** No equivalence margin was fixed in advance, so no equivalence is claimed. The post hoc symmetric margins needed to contain the nominal 90% intervals are approximately 0.97 pp (region, other regional) and 2.29 pp (prefecture, other regional). These are descriptive interval summaries, not equivalence findings (`extra_home_mde.txt`).

**Pooled over bouts.** Wrestlers with a home regional tournament show the following pooled residuals:

- Prefecture definition: −0.40 pp at the other regional tournaments and −0.20 pp at Tokyo, against +0.01 pp at home (`result_hometown.txt` lines 6, 22–23).
- Region definition: −0.57 and −0.38 pp, against −0.60 pp at home (lines 28, 44–45).

## 4 Pooled comparisons and why they are secondary

Table 4. Pooled residual of home wrestlers in bouts against opponents not at home (pp), with 95% intervals resampling wrestlers (2,000 replicates) **[computed] [bootstrap]** (`result_hometown.txt` lines 5–20 and 27–42; `out_home.txt` lines 13–32 and 36–55). † = the same count and mean in the independent implementation. Periods, divisions and days refer to the regional tournaments.

| Selection | Prefecture: bout-sides (wrestlers) | Mean | Interval | Region: bout-sides (wrestlers) | Mean | Interval |
|---|---|---|---|---|---|---|
| All tournaments | 16,075 (133)† | −0.10† | −1.07 to +0.81 | 45,472 (405)† | −0.64† | −1.13 to −0.15 |
| Regional tournaments | 6,153 (79)† | +0.01† | −1.43 to +1.27 | 18,133 (250)† | −0.60† | −1.35 to +0.14 |
| Tokyo tournaments | 9,922 (54)† | −0.17† | −1.49 to +1.00 | 27,339 (155)† | −0.66† | −1.26 to −0.05 |
| Osaka | 1,977 (27)† | +0.09† | −2.35 to +2.43 | 5,349 (74)† | −0.30† | −1.56 to +0.96 |
| Nagoya | 1,992 (25)† | −1.47† | −3.28 to +0.21 | 3,903 (48)† | −0.77† | −2.36 to +0.82 |
| Fukuoka | 2,184 (27)† | +1.29† | −1.69 to +3.60 | 8,881 (128)† | −0.70† | −1.82 to +0.38 |
| 1960–79 | 1,792 (29)† | +0.11† | −1.95 to +1.84 | 5,607 (99)† | −0.82† | −2.10 to +0.52 |
| 1980–99 | 2,256 (30)† | −0.53† | −2.69 to +1.57 | 6,108 (91)† | +0.02† | −1.21 to +1.20 |
| 2000–11 | 1,136 (21)† | +1.29† | −1.89 to +4.51 | 3,097 (63)† | +0.14† | −1.87 to +2.11 |
| 2012–26 | 969 (18)† | −0.44† | −4.51 to +4.09 | 3,321 (56)† | −2.05† | −3.78 to −0.11 |
| Makuuchi | 3,284 (46) | +0.14 | −1.92 to +2.02 | 9,779 (154) | −1.14 | −2.05 to −0.20 |
| Juryo | 2,869 (72) | −0.14 | −2.30 to +1.74 | 8,354 (229) | +0.03 | −1.06 to +1.10 |
| Days 1–5 | 2,081 (79) | −0.28 | −2.46 to +1.95 | 6,135 (250) | −0.75 | −1.96 to +0.47 |
| Days 6–10 | 2,050 (79) | −0.91 | −2.94 to +1.07 | 6,062 (250) | −0.95 | −2.23 to +0.35 |
| Days 11–15 | 2,022 (79) | +1.24 | −1.44 to +3.81 | 5,936 (250) | −0.07 | −1.44 to +1.32 |

**Pooled values.** The prefecture point estimates range from −1.47 to +1.29 pp, and every prefecture interval contains zero. The region values are negative in most rows, and some intervals exclude zero (all tournaments, Tokyo, Makuuchi, 2012–26). The independent implementation's intervals, from different draws, differ in the endpoints by up to 0.6 pp, the largest differences being in the small period cells.

**Why zero is not an automatic reference.** An Elo rating adjusts slowly. Residuals vary with the number of tournaments since a wrestler's first tournament in Makuuchi or Juryo (`extra_home_comp.txt`; counted from 1958/01):

| Tournaments since first | Mean residual |
|---|---|
| 1–6 | +2.38 pp |
| 7–12 | +2.69 pp |
| 13–24 | +1.09 pp |
| 25–48 | −0.78 pp |
| 49–96 | −3.03 pp |

Wrestlers born outside Japan, who are never at home, have a mean residual of +1.28 pp; wrestlers born in a Japanese prefecture, −0.16 pp **[verified]** (`out_home.txt` line 128; `extra_home_comp.txt`). The Japanese-born aggregate has a negative observed residual mean. A particular birthplace subgroup need not share that mean, so zero is not automatically an appropriate pooled reference. The career-stage pattern is consistent with an Elo lag but does not isolate it as the cause of the pooled home values.

**The same wrestlers away from home.** Under the region definition, the wrestlers who ever fight at home have −0.27 pp in bouts away from home, against −0.64 pp at home. Under the prefecture definition the values are −0.13 and −0.10 pp **[verified]** (`out_home.txt` lines 125–126; `extra_home_comp.txt`).

**Expected win probabilities.** The mean expected win probability of home wrestlers is 49.86% (prefecture), against 49.69% for other bout-sides of Japanese-born wrestlers. Under the region definition the values are 49.17% and 49.78% (`out_home.txt` lines 119–120).

**Non-home means are not a calibration check.** The mean residual of wrestlers not at home at each venue is close to zero: within 0.05 pp under the prefecture definition (`out_home.txt` lines 121–124), and up to +0.12 pp under the region definition (Tokyo +0.115, Fukuoka +0.119; `extra_home_comp.txt`). This is mechanically constrained. All residuals at a venue sum to zero, and home–home bouts cancel, so the non-home sum is minus the home-versus-non-home sum spread over a denominator of about 60,000 to 180,000 bout-sides per venue.

## 5 Sensitivity and the relation to a home effect

### 5.1 Specification checks

**Frozen ratings.** With expectations from ratings frozen at each tournament's first day, the within-wrestler contrasts become +0.53 pp (prefecture, SE 1.15) and +0.01 pp (region, SE 0.58). The pooled values change by at most 0.04 pp (`out_home.txt` lines 79–80, 108–116). The frozen-rating check removes within-tournament feedback but retains effects carried into starting ratings. Neither specification guarantees a one-for-one mapping from a direct home probability effect to the residual contrast.

**Ratings that ignore home bouts.** We recomputed the ratings so that bouts at a regional tournament in which either wrestler is at home do not update any rating; their expectations are still computed. A home result then cannot move later expectations. The contrasts against the other regional tournaments and Tokyo become:

- prefecture: +0.40 pp (SE 1.07) and +0.31 pp (SE 0.85);
- region: −0.04 pp (SE 0.55) and +0.14 pp (SE 0.52).

(`extra_home_rev_carry.txt`)

**Bout minimum: a change of population.** The minimum of 30 bout-sides per side has no documented prospective justification.

- *Prefecture definition.* With a minimum of 20, the contrast is +1.81 pp (62 wrestlers, SE 1.18, permutation $p$ = 0.14); with 50, +0.44 pp (48 wrestlers, SE 1.17) (`out_home.txt` lines 81–82). Lowering the minimum from 30 to 20 adds eight wrestlers whose mean contrast is +10.37 pp; raising it to 50 removes six wrestlers averaging +1.32 pp (`extra_home_rev_threshold.txt`).
- *Region definition.* The values are +0.24 pp (minimum 20; 27 wrestlers added, mean +1.36) and −0.02 pp (minimum 50; 29 removed, mean +0.56) (`extra_home_multi.txt`; `extra_home_rev_threshold.txt`).

These are aggregate decompositions of different populations, not subgroup effects. No primary or threshold-sensitivity mean contrast rejects zero at the nominal two-sided 5% level under the reported reference tests. Point estimates nevertheless depend on cohort selection, particularly under the prefecture definition.

**Bouts that decide a winning record.** Wrestlers entering a bout with exactly seven wins or seven losses win more often than the Elo expectation (AMR-2026-015). Excluding every bout in which either wrestler had seven wins or seven losses (306,920 of 378,898 bout-sides remain), the contrasts are as follows. The exclusion changes the bouts of every wrestler and the set of wrestlers who reach the 30-bout minimum:

- prefecture: +0.18 pp (SE 1.19; 53 wrestlers) against the other regional tournaments and +0.31 pp (0.91; 54) against Tokyo;
- region: −0.16 pp (0.62; 166 wrestlers) and −0.02 pp (0.57; 167).

(`extra_home_stake.txt`)

**Semi-home definition.** The contrast is +0.03 pp against the other regional tournaments (157 wrestlers, SE 0.57) and +0.29 pp against Tokyo (SE 0.54). With minimums of 20 and 50 the values range from −0.02 to +0.58 pp (`extra_home_semi.txt`).

**Fake mapping.** Osaka-born wrestlers were assigned to Nagoya, Aichi-born to Fukuoka and Fukuoka-born to Osaka, placing the same wrestlers at a regional tournament that is not their home. The pooled residual is −0.17 pp (5,993 bout-sides, 80 wrestlers; first implementation) or −0.38 pp (6,214 bout-sides; independent implementation, which excludes fewer opponents; §2.5), against +0.01 pp at their real home (`result_hometown.txt` line 49; `out_home.txt` lines 62, 70).

### 5.2 Calendar

**Why the calendar matters.** If the baseline residual of the selected observations contained a time trend $bt$, its contribution to the estimator would be $b\,\frac1n\sum_i(\bar t_{ih}-\bar t_{ic})$. Tournament alternation does not force this to vanish. For the selected wrestlers, the mean home-minus-comparison difference in calendar time is −2.56 months (prefecture, other regional), −2.24 (prefecture, Tokyo), −0.88 (region, other regional) and −0.77 (region, Tokyo). The month-of-year differences are −0.22, +1.82, +1.29 and +2.80 (`extra_home_rev_calendar.txt`, part a). These coefficients multiply hypothetical trends; they are not estimates that such trends exist.

**A calendar-matched contrast.** This sensitivity specification was added after the first review. For each wrestler, we retain home regional tournaments having both an earlier and a later other-regional tournament with eligible bout-sides (opponents not at home). We use the nearest such tournament on each side and subtract the equally weighted mean of their tournament residual means from the home tournament mean. We average these differences equally within wrestlers, retain wrestlers with at least 30 eligible home bout-sides across the retained home tournaments, and average equally across retained wrestlers. No separate comparison-side minimum is imposed in this sensitivity calculation. The retained wrestlers are therefore not necessarily a subset of the primary cohort. The sign-flip test uses 20,000 flips.

A linear drift cancels for a home tournament whose two neighbours are equally far away. Of the 364 matched home tournaments under the prefecture definition, 34 have unequally spaced neighbours (95 of 1,178 under the region definition). The average coefficient left on a linear time trend is +0.179 months (prefecture) and +0.009 months (region) (`extra_home_rev_calendar.txt`, part d), so the cancellation is close to, but not exactly, complete in the actual sample. Results:

- prefecture: +1.50 pp (52 wrestlers, SE 1.11, interval −0.68 to +3.68, sign-flip $p$ = 0.19);
- region: +0.96 pp (163 wrestlers, SE 0.57, interval −0.16 to +2.09, $p$ = 0.094).

(`extra_home_rev_calendar.txt`, part b)

Neither nominal 95% interval excludes zero. The positive estimates are imprecise and specific to this specification.

**Weighting versus calendar matching.** Equal tournament weighting without temporal matching gives +0.40 pp for prefecture and +0.19 pp for region in the primary cohorts (part c). The matched analysis also changes the retained observations and cohort, so this comparison does not isolate calendar balancing alone. Home tournaments lacking either eligible neighbour are excluded; first and last home tournaments are not automatically excluded. Season (month of year) cannot be balanced by any contrast with a fixed home month.

### 5.3 How a direct home effect would appear: simulation

**Design.** On the actual schedule from 1958/01, we drew every bout's outcome with probability equal to the real Elo expectation (so the true strengths follow the real rating trajectories), plus a direct home effect $\delta$ for a wrestler at home against an opponent who is not. We then computed a fresh Elo rating from the simulated outcomes exactly as in the paper, and the primary contrasts from the simulated residuals. Settings: $\delta$ = 0 (200 replications), +1 and +2 pp (100 each) **[simulated]** (`extra_home_rev_sim.txt`).

Table 5.3. Simulated behaviour of the primary contrasts (pp).

| Definition / comparison | Mean estimate at $\delta$=0 | SD over replications / mean reported SE ($\delta$=0) | Recovery at $\delta$=+1 | Recovery at $\delta$=+2 | Coverage of nominal 95% intervals |
|---|---|---|---|---|---|
| Prefecture / other regional | −0.13 | 0.93 / 0.90 | 0.81 | 0.94 | 92–97% |
| Prefecture / Tokyo | −0.16 | 0.85 / 0.85 | 0.80 | 0.97 | 93–96% |
| Region / other regional | −0.01 | 0.50 / 0.53 | 0.91 | 0.93 | 96–97% |
| Region / Tokyo | −0.15 | 0.45 / 0.50 | 0.88 | 0.93 | 91–98.5% |

Recovery is the mean estimate divided by $\delta$; with 100 replications its Monte Carlo standard error is about 0.05 (region) to 0.10 (prefecture) at $\delta$=+1, and half that at $\delta$=+2. The reported recovery ratios include the estimator's nonzero mean at δ=0 and Monte Carlo error. They are ratios of mean estimates to injected effects, not estimates of a common attenuation slope: writing $m(\delta)$ for the mean estimate, $m(\delta)/\delta = m(0)/\delta + (m(\delta)-m(0))/\delta$.

**Results.** Under this model, the mean estimate has a small negative value at zero effect (about −0.15 pp in three of four contrasts). The response to the injected effect, $(m(2)-m(0))/2$, is close to one:

- from the published replications: 1.00, 1.05, 0.93 and 1.01 in the table's order (arithmetic from `extra_home_rev_sim.txt`; the δ=0 and δ=2 runs use independent draws, so each value has a Monte Carlo SE of roughly 0.03–0.05);
- from the second reviewer's paired simulations with 1,000 replications per setting: 0.976, 1.000, 0.978 and 1.051 (`reviews/ANS-306.md`; not recomputed by us).

The reported SE is close to the spread over replications. This simulation describes the estimator under one data-generating model. We do not convert the observed residual-contrast interval into a confidence bound on a direct home effect.

**Limitations of the model.** The model takes the real rating trajectories as the truth. It therefore omits lags of the real ratings behind real changes in strength beyond those of the model, home effects that vary between wrestlers, and dependence beyond that created by the schedule and the ratings. For comparison, the first reviewer's linearised calculation on the same schedule gave response multipliers of 0.98–1.05 for live ratings and 1.09–1.17 for frozen starting ratings (`reviews/ANS-305.md`). These are close to the offset-corrected responses above. A direct probability effect need not enter the residual contrast with coefficient one in other models or specifications. The observed coverage range is specific to this model and these replications, not a general coverage guarantee.

### 5.4 Other outcomes and populations

These checks change the outcome or the population and are supporting descriptions, not replications of the primary estimand.

**Win counts without Elo.** For wrestler-years with full attendance at the home regional tournament and at least one other regional tournament:

- prefecture: the home tournament gives +0.069 wins (382 wrestler-years, 73 wrestlers; wrestler-cluster SE 0.164), or +0.037 wins (+0.25 pp of 15 bouts, SE 0.93) after adjustment for the ranking position;
- region: −0.073 wins and −0.33 pp (SE 0.46).

(`out_home.txt` lines 96–97; independent implementation only.)

**Days without a bout.** At their home regional tournament, wrestlers with a home regional tournament had no bout on 3.72% of days (prefecture; 448 wrestler-tournaments), against 3.05% at the other regional tournaments (894). Under the region definition the shares are 3.65% (1,455) and 3.45% (2,904) **[verified]** (`result_hometown.txt` lines 52–53; `out_home.txt` lines 100–101). Within wrestlers, the differences are +1.74 pp (SE 1.52, 78 wrestlers) and +0.79 pp (SE 0.71, 245 wrestlers).

**Makushita.** We recomputed ratings including Makushita bouts. Under the complete-record filter, 20,996 of the 52,952 Makushita roster rows of 1958/01–2026/11 are discarded (`extra_home_makushita.txt`). The Makushita results therefore describe the retained records rather than a complete census of that division. The contrasts for Makushita bout-sides are:

- 30-bout minimum: −0.04 pp (prefecture, other regional; 53 wrestlers, SE 1.21) and +0.74 pp (region; 132 wrestlers, SE 0.90);
- 14-bout minimum: −0.11 and −0.49 pp.

## 6 Dispersion of the contrasts between wrestlers

**Why look.** A mean near zero is compatible with positive contrasts for some wrestlers and negative ones for others.

**Statistics.** For each wrestler, $d_i$ is given a sampling variance $v_i = s_h^2/n_h + s_c^2/n_c$ from the wrestler's residual variances. This omits serial covariance and covariance between home and comparison bouts. We compute:

- Cochran's $Q=\sum (d_i-\bar d_w)^2/v_i$, compared with $\chi^2_{k-1}$;
- the DerSimonian–Laird SD $\tau$;
- the ratio of the observed variance of $d_i$ to the mean $v_i$.

**Reference distributions.** Two references are used:

- (a) a permutation of home and comparison labels among each wrestler's bout-sides (2,000 times), which treats residuals as exchangeable within wrestlers and breaks career order;
- (b) a placebo, the difference between the two regional tournaments that are not the wrestler's home. The placebo contains no direct home observations, but it may contain carry-over of home results through the ratings, and its cohort differs (53 rather than 54 wrestlers, 171 rather than 176).

Table 6. Dispersion of the within-wrestler contrasts (at least 30 bout-sides per side) **[computed]** (`extra_home_hetero.txt`).

| Definition | Comparison | Wrestlers | SD of $d_i$ / root mean $v_i$ (pp) | $Q$ (df) | $\chi^2$ $p$ | Permutation $p$ | $\tau$ (pp) |
|---|---|---|---|---|---|---|---|
| Prefecture | other regional | 54 | 7.83 / 6.70 | 86.9 (53) | 0.002 | 0.005 | 4.68 |
| Prefecture | Tokyo | 54 | 6.18 / 6.29 | 60.5 (53) | 0.22 | 0.25 | 2.07 |
| Prefecture | placebo | 53 | 8.91 / 7.61 | 62.1 (52) | 0.16 | 0.17 | 2.96 |
| Region | other regional | 176 | 7.22 / 7.01 | 214.8 (175) | 0.022 | 0.032 | 2.92 |
| Region | Tokyo | 176 | 6.74 / 6.64 | 203.1 (175) | 0.072 | 0.097 | 2.33 |
| Region | placebo | 171 | 8.41 / 7.91 | 196.1 (170) | 0.083 | 0.12 | 2.73 |

**Interpretation.** Observed dispersion exceeds the reference obtained by treating residuals as exchangeable within wrestlers. The placebo has a similar descriptive variance ratio, but uses a different contrast and selected cohort. Temporal dependence, cross-wrestler dependence and possible Elo carry-over prevent interpreting these comparisons as calibrated evidence for or against home-effect heterogeneity. We neither establish nor exclude differences between wrestlers. These six tests are outside the family of §8.

## 7 Tournaments without spectators or away from the usual venue

**Tournaments.** The 2020/03 tournament was held in Osaka without spectators. The tournaments of 2020/07, 2020/11 and 2021/03 were held in Tokyo instead of Nagoya, Fukuoka and Osaka.

**Results.** For wrestlers at home under the usual venue ("nominal home"), in bouts against opponents not at home under it (`extra_home_exc.txt`):

*Region definition:*

| Tournament | Mean residual | Bout-sides | Wrestlers | Wrestler-cluster SE |
|---|---|---|---|---|
| 2020/03 | −9.07 pp | 84 | 6 | 6.50 |
| 2020/07 | −4.35 pp | 43 | 3 | 5.59 |
| 2020/11 | −4.02 pp | 97 | 9 | 3.94 |
| 2021/03 | +1.52 pp | 84 | 6 | 3.65 |
| Three relocated together | −2.01 pp | 224 | 18 | 2.36 |

*Prefecture definition:* each tournament has fewer than three wrestlers, and no cell is shown, including the combined cell of the three relocated tournaments (printed together with "each fewer than three", its size would narrow down the group sizes).

**Disclosure correction.** The former regular-regional reference, combined with the published regional total, exposed a suppressed exceptional-tournament cell. That reference and the numerical reconstruction are omitted from the public materials. The regional totals of Table 4 include 2020/03.

**Interpretation.** Their detectable differences (2.80 × SE) are about 6.6–18 pp, against 1.4–3.0 pp for the primary contrasts (§8); the wrestlers differ in composition, and the pooled values carry the offsets of §4. We draw no conclusion from these tournaments.

## 8 Multiplicity and detectable differences

**Multiplicity.** We formed a selected family of 41 comparisons: the 4 primary contrasts, 6 sensitivity contrasts (minimums of 20 and 50, semi-home) and 31 pooled comparisons (`extra_home_multi.txt`). Within-wrestler contrasts use sign-flip $p$-values (20,000 flips; seed different from the independent implementation's). Pooled residuals use a normal approximation with a wrestler-cluster standard error.

- *The four primary contrasts:* none has $p$ below 0.05 (nominal two-sided 5% level).
- *The whole family:* four pooled region values have nominal $p$ below 0.05: all tournaments, −0.64 pp, $p$ = 0.008; regional Makuuchi, −1.14 pp, 0.019; regional 2012–26, −2.05 pp, 0.035; Tokyo, −0.66 pp, 0.036. None survives Holm's adjustment (smallest adjusted value 0.35). The pooled $p$-values test a pooled residual of zero, which is not an appropriate reference (§4).
- *Not in the family:* the frozen-rating, win-count and absence checks; the stake exclusion; Makushita; the dispersion statistics; the unusual tournaments; the calendar, carry-over and simulation results.

Holm's arithmetic accommodates dependence between valid $p$-values. It does not repair nominal reference distributions whose assumptions are not established, or outcome-informed selection that is not documented.

**Detectable differences.** For each primary contrast, $2.80\times$SE is the contrast detectable with 80% power by a two-sided test at 5%, in a normal working model with the observed SE held fixed. These are post hoc values computed from the observed standard errors, not a design calculation made before the analysis:

| Contrast | Detectable contrast | Approximate power for a 1-pp contrast |
|---|---|---|
| Prefecture, other regional | 2.98 pp | 15.5% |
| Prefecture, Tokyo | 2.36 pp | 22.1% |
| Region, other regional | 1.52 pp | 45.1% |
| Region, Tokyo | 1.42 pp | 50.4% |

(`out_home.txt` lines 87–90; `extra_home_mde.txt`.) These are not power calculations for the sign-flip procedure or for a causal home effect. For scale, a Bernoulli bout with winning probability 0.5 has a standard deviation of 50 pp; with independent bouts, a wrestler with 100 bout-sides on each side has a sampling SD of about 7 pp for $d_i$. A 1-pp residual contrast under the prefecture definition would usually go undetected with these data.

## 9 Earlier work

**Search.** In December 2026 we searched J-STAGE, CiNii Research, OpenAlex and general web search, in Japanese and English, for statistical studies of home tournaments in sumo. The terms combined sumo terms with "home advantage", "hometown", "local", "crowd", ご当地 (local), 地元場所 (home tournament) and ホームアドバンテージ (home advantage). Not covered: direct Google Scholar search, printed sumo magazines, university theses and the full archives of fan forums. For each source below we state how much we read: *read* (the text or the relevant section), *abstract* (abstract or bibliographic page only) or *search summary* (only a search-engine summary; the page itself was not opened or could not be opened).

**Quantitative studies of sumo bouts.**

- *Duggan and Levitt (2002)* (read) model bout outcomes of 1989–2000 with record-based incentives and wrestler fixed effects; their text contains neither venue nor birthplace.
- *Dietl, Lang and Werner (2010)* (abstract) extend that study; the abstract mentions neither.
- *Brunello and Yamamura (2023; 2025)* compare the promotion of foreign-born and Japanese-born wrestlers; their "origin" is a nationality distinction. We read the working paper for the companion paper AMR-2026-016 and rely only on that reading here.
- *Yamamura (2022)* (search summary) studies entry into sumo by prefecture.
- *Yamamura (2014)* (abstract) relates body mass to win rates.
- *Yamamura (2026)*: only the chapter titles were seen.

**Home advantage in other sports.** None of these is known to us to include sumo.

- *Krumer (2017)*, judo (search summary).
- *Gucciardi and Ruberti (2025)*, tennis (search summary).
- *Jamieson (2010)*, meta-analysis (search summary).
- *Unkelbach and Memmert (2010)*, crowd noise and referees (search summary).
- *Takigami (2013)* (abstract) and *Aoyagi* (search summary), Japanese professional baseball.

**Writing by fans and journalists.**

- *Sports website column (2022)* (read): the column compares tournament-specific and career raw win rates for one wrestler at one regional tournament, without adjustment for opponents or a statistical test.
- *Fan pages and a fan blog* (search summaries only) tabulate results by birthplace or comment on individual wrestlers; we could not confirm their figures.
- *A machine-learning bout predictor* (search summary) reportedly excluded birthplace.
- *News website article (2024)* (read) describes local and "semi-local" wrestlers at the Nagoya tournament.
- *ABEMA TIMES (2019)* (read) describes the announcement of birthplaces.

**What we did not locate.** In the sources searched, we did not locate an earlier multi-wrestler comparison of home and away tournaments against an opponent-adjusted expectation. We could not search everything (see above), and no novelty statement goes beyond this search.

## 10 Limitations

- *Residual contrast, not causal effect.* The primary quantity is a within-wrestler Elo-residual contrast. Its intervals are not bounds on a causal home advantage. Career drift, calendar patterns, opponent composition, selection into continued participation and rating feedback can enter it. The simulation of §5.3 describes the estimator under one model of rating feedback. The calendar-matched contrast of §5.2, added after the first review, gives larger values (+0.96 and +1.50 pp; neither interval excludes zero); it also changes the retained observations and wrestlers.
- *Inference.* The SE treats wrestler-level contrasts as independent, and the sign-flip test needs sign symmetry. Neither assumption is established. The simulation suggests that the SE is close to the spread of the estimate under its model only.
- *No contrast detected is not no effect.* No equivalence margin was fixed in advance, and the post hoc margins of §3 are descriptive.
- *Cohort selection.* The primary cohort is 176 of 250 wrestlers with regional home bouts (region) and 54 of 79 (prefecture); the results do not describe the others. The prefecture estimate moves from +0.54 to +1.81 pp when eight wrestlers with few home bouts are added (§5.1). The bout minimum has no prospective justification.
- *Registered birthplace.* The birthplace is the registered one, from one source, and was not compared with another. Ties through upbringing, school or stable are not captured.
- *Tokyo asymmetry.* Tokyo hosts three tournaments a year, and most stables are in the Tokyo area (not checked against a source in this paper). The comparison with Tokyo therefore mixes home status with familiarity; the primary comparison uses the regional tournaments.
- *Wrestlers born outside Japan* have no home tournament and are excluded from the within-wrestler contrast; they have positive mean residuals (§4).
- *Mechanisms.* The data cannot separate crowd support, travel, accommodation, familiarity, family obligations, motivation or scheduling. The unusual tournaments are too few to separate crowd from venue (§7).
- *Dispersion between wrestlers.* A mean near zero could hide contrasts of opposite sign in different wrestlers. §6 neither establishes nor excludes this.
- *Complete-record filter.* Roster rows without exactly 15 record entries are dropped before bouts and ratings are built. This affects 84 Makuuchi and Juryo rows and 40% of Makushita rows (§2.1, §5.4).
- *Design choices.* The definitions, the minimum, the comparison tournaments and the selection of the primary estimate were chosen by the author of the analysis. Their timing relative to the first look at the data is not documented.
- *Independent recomputation.* The independent implementation was written by another instance of the same AI system. Agreement reduces implementation errors; it does not protect against shared errors such as a misreading of the data source. The extra computations (`extra_home_*.py`) were not recomputed by the independent implementation, although the reviewers reproduced most of their values (Status).

## 11 Reproducibility

**What the repository contains.** The repository contains the scripts and their outputs. The data and `rikishi_info.json` are not included; the README gives the commands that rebuild them.

| Path (repository layout) | Contents |
|---|---|
| `data/` (built, not published) | Makuuchi, Juryo and Makushita records, 1958/01–2026/11, built by `scripts/analysis/fetch.py` and `fetch_ms.py` |
| `rikishi_info.json` (built at the root, not published) | birthplaces and other profile fields from sumo-api.com, built by `scripts/promotion/fetch_rikishi.py` |
| `scripts/analysis/analyze4.py` | loader and Elo routine (`load()`, `views()`) used by the first implementation and the extra computations |
| `scripts/hometown/hometown.py` | first implementation → `outputs/hometown/result_hometown.txt` |
| `scripts/hometown/extra_home_*.py` | additional computations (shared code in `extra_home_common.py`) → `outputs/hometown/extra_home_*.txt` |
| `scripts/hometown_verify/indep_home.py` | independent implementation → `outputs/hometown_verify/out_home.txt` |

**The additional computations.** By section:

- §8: `multi` (selected family) and `mde` (detectable differences; also §3);
- §6: `hetero`;
- §7: `exc`;
- §5.1: `semi`, `stake`, `rev_carry` and `rev_threshold`;
- §5.2: `rev_calendar`;
- §5.3: `rev_sim`, which takes about 4 minutes;
- §5.4: `makushita`;
- §4: `comp`.

**Paths.**

- `hometown.py` executes the definitions of `scripts/analysis/analyze4.py` and then sets the data folder explicitly to `data/` two folders above itself, so it does not depend on where the loader computes its own path. It reads `rikishi_info.json` from the root.
- `extra_home_common.py` uses the environment variable `SUMO_ROOT` if it is set. Otherwise it looks for the first folder above itself containing `data/` and `rikishi_info.json`. It reads the loader from `scripts/analysis/analyze4.py` and sets its data folder to that root.
- `indep_home.py` reads `data/` and `rikishi_info.json` two folders above itself and imports nothing from the other scripts.

**Commands.** From the repository root, after building `data/` and `rikishi_info.json`:

```
cd scripts/hometown
python3 -W ignore hometown.py > ../../outputs/hometown/result_hometown.txt
for s in multi hetero exc semi stake mde comp makushita rev_calendar rev_carry rev_threshold rev_sim; do
  python3 -W ignore extra_home_$s.py > ../../outputs/hometown/extra_home_$s.txt
done
cd ../hometown_verify
python3 -W ignore indep_home.py > ../../outputs/hometown_verify/out_home.txt
```

**Seeds and software.** Random seeds are fixed: 7 (`hometown.py`), 20261220 (`indep_home.py`) and 20261231–20261238 (`extra_home_*.py`). Software: Python 3.9.6, NumPy 2.0.2, SciPy 1.13.1.

**Verification run.** After the final revision, all 14 outputs were regenerated by these commands in a copy of the repository layout, with no added links or adapters other than the data and `rikishi_info.json` at the root. The run matched the published files byte for byte. The second reviewer independently regenerated the 14 outputs of the previous revision byte for byte.

**Disclosure check.** The scripts print only aggregates and no cell with fewer than three wrestlers. The published outputs, this paper, `check_numbers.md`, the README section and the published review documents were checked jointly so that no residual, win or sign value of a group of fewer than three wrestlers can be obtained by subtraction. Contributor counts and sign counts that would identify such a group within nested cells are withheld ("wh." in `out_home.txt`): the positive counts and binomial sign $p$ of the 20- and 50-bout rows, the wrestler counts of the all-venue days 11–15 rows, and two of the fake-mapping venue counts. The method is described in `reviews/response_to_ANS-306.md`. This does not guarantee anonymity against every possible linkage with external records.

A table linking each number in this paper to a line of these files is in `check_numbers.md` next to this paper. The review requests, reports and responses are in `reviews/` (`REQ-305.md`, `ANS-305.md`, `response_to_ANS-305.md`, `REQ-306.md`, `ANS-306.md`, `response_to_ANS-306.md`).

## References

- ABEMA TIMES (2019-10-24). Article on the announcement of wrestlers' birthplaces (in Japanese). https://times.abema.tv/articles/-/3815127
- AMR-2026-015. When a bout decides something: excess win rates at the 7–7 mark, at rank boundaries and under demotion threat in top-division sumo, 1960–2026. This repository.
- AMR-2026-016. Promotion to yokozuna and ozeki in top-division sumo, 1960–2026. This repository.
- Aoyagi, R. Odds-ratio analysis of factors in home advantage in Japanese professional baseball. *Japan Journal of Coaching Studies* 26(1):73 (in Japanese).
- Brunello, G. and Yamamura, E. (2023). Desperately seeking a Japanese yokozuna. IZA Discussion Paper 16536; *Asian Economic Journal* (2025).
- Dietl, H. M., Lang, M. and Werner, S. (2010). Corruption in professional sumo: an update on the study of Duggan and Levitt. *Journal of Sports Economics* 11(4):383–396.
- Duggan, M. and Levitt, S. D. (2002). Winning isn't everything: corruption in sumo wrestling. *American Economic Review* 92(5):1594–1605.
- Gucciardi, G. and Ruberti, M. (2025). Individual performance and environment: home advantage in ATP tennis. *Journal of Economic Behavior & Organization* 238.
- Jamieson, J. P. (2010). The home field advantage in athletics: a meta-analysis. *Journal of Applied Social Psychology* 40(7).
- Krumer, A. (2017). On winning probabilities, weight categories, and home advantage in professional judo. *Journal of Sports Economics* 18(1):77–96.
- News website article (2024-07-22), on local wrestlers at the Nagoya tournament (in Japanese). https://www.moneypost.jp/1169702
- Sports website column (2022-07-09), on win records at the Nagoya tournament (in Japanese). https://spaia.jp/column/sumo/18415
- Takigami (2013). Home advantage in Japanese professional baseball. *Bulletin of Koshien Junior College* 31:1–7 (in Japanese).
- Unkelbach, C. and Memmert, D. (2010). Crowd noise as a cue in referee decisions contributes to the home advantage. *Journal of Sport & Exercise Psychology*.
- Wikipedia. "Honbasho" (English) and "本場所" (Japanese), accessed 2026-12-20.
- Yamamura, E. (2014). Is body mass human capital in sumo? *Journal of the Japanese and International Economies* 31.
- Yamamura, E. (2022). Bad weather, social network, and internal migration; case of Japanese sumo wrestlers 1946–1985. arXiv:2204.07891.
- Yamamura, E. (2026). *A 300-Year History of Sumo Wrestling: An Economics Perspective*. Springer.
- Data: sumo-api.com (tournament records and wrestler list), retrieved 2026.
