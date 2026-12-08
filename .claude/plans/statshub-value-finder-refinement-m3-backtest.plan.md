# Plan: StatsHub value finder refinement, prices checked against outcomes

**Source PRD**: `.claude/prds/statshub-value-finder-refinement.prd.md`
**Selected Milestone**: 3, Prices checked against outcomes (second in the agreed order 2, 3, 1, 4). Milestone 2 is planned in `.claude/plans/statshub-value-finder-refinement.plan.md` and not yet built.
**Complexity**: Large
**Depends on**: milestone 2 complete. This milestone runs the milestone 2 pricing library over past matches; nothing here can start before that library exists.

Evidence marks are the PRD's: [M] measured, [F] full text read, [C] computed, [I] inferred, [U] unverified. "Checked live" means a StatsHub call made on 8 December 2026 while writing this plan.

## Summary
Run the corrected pricing library over past matches, one match at a time using only what was known before kick-off, and report per stat and line whether the fair probabilities match what happened, against both the v4 arithmetic and simple baselines. Then test the same fair prices against the prices Bet365, Sky Bet and Paddy Power actually showed before kick-off, which StatsHub turns out to keep for finished matches, to choose the gate setting for milestone 1 and to count how many bets a week would have qualified. The result is a short report and a trust table written into the skill.

## A finding that changes what this milestone can do
The research concluded that no history of UK prop prices exists, so the backtest could only check fair prices against outcomes. That is not enough to choose a gate: a gate is a rule about model price against bookmaker price, and outcomes alone say nothing about bookmaker prices [I].

Checked live: StatsHub returns "the last prices before kick-off" for finished matches, per bookmaker, for player shots, shots on target, fouls and tackles.
- Chelsea v Liverpool, 5 December 2026: one call returned 21 Chelsea players' 1.5 shots prices at up to 17 books, including Bet365, Paddy Power and Sky Bet.
- Brentford v Tottenham, 22 August 2026 (108 days back): Bet365 and Paddy Power prices present; "Sky Bet had no price for this match".

What this does and does not establish:
- Established: a price history at two of the owner's three books exists back to at least the start of this season, reachable at about two calls per match, stat and line.
- Not established: how far back it goes, how complete Sky Bet is, how close to kick-off "last price" was recorded, and whether those prices were after lineups [U]. Task 9 measures each before any conclusion is drawn.
- These are last recorded prices, close to what the owner calls closing prices. They are used here only as "a price that was on offer", with every bet judged on the match outcome. No closing-line tracking is introduced.

## What the owner gets
1. Per stat and line: predicted chance against how often it happened, old arithmetic against new, with a plain verdict (trust, trust with caution, do not trust).
2. For team stats, the same split by league tier (top divisions against second tiers and below). For player stats, top five leagues only: no free player data exists below them [F], so lower-league player prices will be marked "not checked".
3. From the price history: each book's real margin by price band, the weight the model deserves against the market, how many bets a week each gate setting would have passed, and what they returned, with the uncertainty stated.
4. A gate recommendation for milestone 1, or a plain statement that the sample cannot separate the options.

## Design decisions (defaults; say if any should differ)
1. **Same information as a live scan.** The backtest feeds the library only what StatsHub gives at scan time: at most a player's last 20 matches plus season and last-season totals (`getPlayerStats` allows 20 at most, checked live). Feeding full histories would flatter the live skill.
2. **A season the constants never saw.** Milestone 2 measures constants on all available data. For this test the constants are re-fitted without the most recent season of each data set, and that season is the test. Otherwise the check marks its own homework [I].
3. **Proposed pass mark** (the PRD left it open): in each probability bin, observed and predicted within 2 points where the bin holds 2,100 or more observations (the number needed to see a 2-point miss [C]), otherwise within two standard errors. "Do not trust" if any bin holding a tenth or more of the observations misses by over 3 points. Uncertainty is computed by match, since players in one match move together [M].
4. **Gate rule fixed before looking.** Blend weight: whichever of the two candidate settings (40% market weight with a 3% threshold, 20% with 5%) sits nearer the weight fitted on the first half of the price sample. It is accepted only if, on the second half, the bets it passes hit at least as often as their blended fair chance less two standard errors. If neither setting passes, the report says so and milestone 1 takes the stricter one marked "unproven".
5. **Price sample size is a cost choice.** Default: about 60 Premier League matches from this season, six stat and line pairs (shots 0.5 and 1.5, shots on target 0.5, fouls 0.5 and 1.5, tackles 1.5), about 720 price calls plus outcome look-ups, run by background agents that write compact rows to file. That is the expensive step of this milestone, on the order of a couple of million tokens [I]. A smaller pull (20 matches) answers the margin question but not the gate; a larger one (all 140 or so matches played) roughly doubles the precision at more than twice the cost.
6. **Substitute carry-over outcomes are reconstructed.** Who replaced whom is inferred from playing-time slots, as the research scripts already do (`prep.py:16-23`). It is an approximation and is labelled as one [I].

## Patterns to Mirror
The repo still has no application code or tests at the time of writing; milestone 2 will add both, and this milestone follows whatever it establishes. What exists today:

| Category | Source | Pattern |
|---|---|---|
| Walk-forward method | `research_notes/Football prop value finding/prop_modelling_methods.md:657-668` (section 13, test kit) | Build each prediction from earlier matches only; score with log loss, Brier score and reliability bins; compare against position average and own shrunk rate; one regression per adjustment factor |
| Data loading | `research_notes/Football prop value finding/prop_modelling_methods_scripts/prep.py:2-14`, `team1.py:5-10` | File-based loaders for the FBref player logs and the football-data match file; league and season keys |
| Starter and slot detection | `prep.py:16-23` | Slot walk over minutes to mark starters and the substitutes who took their place |
| Long team table with devigged odds | `team1.py:27-38` | One row per team per match with win, lose and over 2.5 chances |
| Naming | `prep.py:27`, `team1.py:8` | Position groups `ST, W, AM, CM, FB, CB, GK`; stat keys as in milestone 2 |
| Pricing | milestone 2 `skills/statshub-value-finder/scripts/fairprice/` (planned) | Import the library; never re-implement its arithmetic here |
| Old arithmetic | v4 `SKILL.md` steps 3, 5, 6, 8 (`p_over` at line 75) | Re-implemented once, in one file, as the comparison baseline |
| Errors, logging, tests | none today | Follow milestone 2: validate at the boundary, fail with a clear message, pytest with arrange-act-assert, 80% coverage |

## Files to Change
| File | Action | Why |
|---|---|---|
| `backtest/__init__.py` | CREATE | Package entry; not shipped inside the skill |
| `backtest/data/fbref.py`, `football_data.py`, `understat.py`, `fpl.py` | CREATE | One loader per public source, each returning the same player-match or team-match table |
| `backtest/data/fetch.py` | CREATE | Download the public files into a git-ignored folder; say what is missing |
| `backtest/inputs.py` | CREATE | Cut each history down to what a live scan would see |
| `backtest/v4_baseline.py` | CREATE | The v4 arithmetic on the same inputs, for old against new |
| `backtest/walkforward.py` | CREATE | For each past match, build inputs, price every line under each settlement rule, record prediction and outcome |
| `backtest/score.py` | CREATE | Log loss, Brier score, reliability bins, uncertainty by match, pass mark |
| `backtest/prices/schema.py`, `join.py`, `margin.py`, `gate.py` | CREATE | Validate the pulled price rows, join them to predictions and outcomes, measure margins, apply the gate rule |
| `backtest/report.py` | CREATE | Write the tables for the report and the trust table for the skill |
| `backtest/prices/archive/*.csv` | CREATE | The pulled price rows (bookmaker, match, player, stat, line, price). Facts about public prices; no personal data |
| `tests/backtest/` | CREATE | Unit tests per module and one small end-to-end run on a fixture season |
| `reports/Fair price backtest.md` | CREATE | The owner-facing result |
| `skills/statshub-value-finder/SKILL.md` | UPDATE | Add the trust table and the "not checked" marks; no rule changes |
| `skills/statshub-value-finder/scripts/fairprice/constants.json` | UPDATE | Trust mark per stat; any constant the test overturns, with the reason |
| `.claude/prds/statshub-value-finder-refinement.prd.md` | UPDATE | Milestone 3 row; the open tolerance in Success Metrics once agreed |

## Tasks

### Task 1: Data in place
- **Action**: Tests first for each loader. Fetch and load: FBref player logs (fouls, fouls won, cards 2017/18 to September 2025; shots, shots on target, tackles August 2024 to September 2025 only, checked in the session copy); the football-data match file (team stats and match odds, 25 leagues, to September 2026); Understat player-match shots and minutes for the top five leagues from 2014/15, to give shots more than one season; FPL Core Insights for Premier League shots on target, fouls and tackles from 2024/25. Understat needs its host added to this environment's network allowance, which is an approval prompt for the owner.
- **Mirror**: `prep.py:2-14`, `team1.py:5-10`.
- **Validate**: Row counts per league and season printed and compared with the counts already recorded in the research notes; Understat shots agree with FBref shots on the overlapping season to within the 99.8% match rate one developer reported [F], or the difference is stated.

### Task 2: Live-scan inputs (`inputs.py`)
- **Action**: Tests first. Given a player or team and a match date, return only the last 20 matches before that date plus season-to-date and last-season totals.
- **Mirror**: The input schema fixed in milestone 2 Task 2.
- **Validate**: `pytest tests/backtest/test_inputs.py`: no row dated on or after the match can appear; a player with 3 prior matches returns 3.

### Task 3: Old arithmetic (`v4_baseline.py`)
- **Action**: Tests first. Implement v4 steps 3, 5, 6 and 8 as written: venue 1.08 and 0.92, shrink n/(n+10) for teams, 10 or 25 for players, average minutes, dispersion 1.2. Leave out step 7, which v4 computes from data the public files do not hold; say so in the report.
- **Mirror**: v4 `SKILL.md:32-84`.
- **Validate**: The worked example in the v4 text is reproduced to the printed precision.

### Task 4: Walk-forward run (`walkforward.py`)
- **Action**: Tests first. For every match in the test season, for every starter: build inputs (Task 2), price lines 0.5 to 3.5 with the milestone 2 library under `must_start` and `carry_over`, and with the v4 baseline, the position average and the player's own shrunk rate. For bench players price `any_part`. For teams price shots, shots on target, corners, fouls and cards lines around the mean. Record prediction, outcome, stat, line, league, tier, position.
- **Mirror**: Section 13 test kit, item 1.
- **Validate**: A fixture season of a few matches runs end to end in tests; on the full run, predictions for a match change when and only when earlier data changes (a shuffled-future test).

### Task 5: Scoring (`score.py`)
- **Action**: Tests first. Log loss and Brier score per model, stat and line; ten reliability bins with counts; standard errors grouped by match; the pass mark from design decision 3; one regression per adjustment (venue, opponent, match odds, minutes) to show which earn their weight.
- **Mirror**: Section 13 test kit, items 2 to 5.
- **Validate**: `pytest tests/backtest/test_score.py`: a perfectly calibrated simulated model passes; one shifted by 5 points fails; grouped errors are wider than ungrouped on correlated data.

### Task 6: Held-out constants
- **Action**: Re-run the milestone 2 measurement scripts with the test season excluded and score with those constants. Report both sets side by side.
- **Mirror**: Milestone 2 `measurement/` scripts.
- **Validate**: The test season appears in no fitting input (asserted in code, not by inspection).

### Task 7: Outcome report, first half
- **Action**: Write the calibration half of `reports/Fair price backtest.md`: per stat and line the reliability table, old against new, verdicts, team stats by league tier, and what could not be checked (lower-league players, exact Opta definitions where Understat or FBref differ).
- **Mirror**: Evidence marks and layout of `reports/Football prop value finding.md`.
- **Validate**: Every number in the report is produced by `backtest/report.py` from saved results; none typed by hand.

### Task 8: Decision point on a failing stat
- **Action**: If any stat is "do not trust", say so before going on. Options to put to the owner: mark it and exclude it from bets, or fix the constant the regressions point to and re-test once on a second held-out period. No silent re-tuning on the test season.
- **Mirror**: None.
- **Validate**: The report lists every change made after first seeing test results.

### Task 9: Measure the price history before using it
- **Action**: About 30 StatsHub calls. Step back month by month to find the earliest match with prop prices; count the share of matches with Bet365, Paddy Power and Sky Bet prices per stat; compare "last price" with the price history of 20 players (`getMatchOdds` with movement) to see when the last price was recorded relative to kick-off and lineups; confirm where per-player outcomes for shots on target and fouls will come from (`getMatchDetails` lists shots, tackles and cards, checked live; shots on target and fouls may need FPL Core Insights or `getPlayerStats`).
- **Mirror**: The two live checks recorded above.
- **Validate**: A short table in the report: depth, coverage per book, timing of last price, outcome source per stat. If coverage is too thin for the default sample, stop and say what is possible.

### Task 10: Pull the price sample
- **Action**: Background agents pull the default sample (design decision 5) with `getPlayerStatsWithOdds` per match, team, stat and line, and write one row per player and bookmaker. Only the three books' prices and the best other price are kept. The `statValue` fields are discarded: they are computed after the match and would leak the result into the test.
- **Mirror**: `backtest/prices/schema.py` row format.
- **Validate**: Schema validation on every row; 5% of calls pulled twice by a different agent and compared exactly; any mismatch voids that agent's batch.

### Task 11: Margins, blend weight and gate (`margin.py`, `gate.py`)
- **Action**: Tests first. (a) Per book and price band: implied chance against how often it happened, which gives the real margin on over-only props and answers the PRD's open question on whether it rises with price. (b) On the first half of the sample by date, regress outcome on model and market fair chances for the weight the model deserves. (c) On the second half, apply each candidate gate and report bets passed per week, hit rate against fair chance, and return at the recorded price with an interval. Apply the rule from design decision 4. Each price is matched to the fair price for that book's settlement rule; Sky Bet and Paddy Power count as one opinion.
- **Mirror**: Section 13 test kit, item 6.
- **Validate**: `pytest tests/backtest/test_gate.py` on simulated prices with a known margin and known model weight recovers both.

### Task 12: Finish the report and write results into the skill
- **Action**: Second half of the report: price-history findings, the gate recommendation or the statement that the sample cannot decide, and bets-per-week under each setting. Add the trust table to `SKILL.md` and trust marks to `constants.json`. Record the agreed pass mark in the PRD. Set milestone 3 to `complete`.
- **Mirror**: The PRD's Success Metrics wording.
- **Validate**: The trust table in the skill matches the report row for row.

### Task 13: Review, commit, push
- **Action**: Code review step per `.claude/rules/ecc/common/code-review.md`, fix critical and high findings, conventional commits, push to `claude/epic-clarke-vs67mv`.
- **Mirror**: `.claude/rules/ecc/common/git-workflow.md`.
- **Validate**: The commands under Validation pass; `git status` is clean.

## Validation
```bash
cd /home/user/tips
ruff check backtest tests
black --check backtest tests
isort --check-only backtest tests
mypy backtest
pytest tests --cov=backtest --cov=fairprice --cov-report=term-missing --cov-fail-under=80
python -m backtest.walkforward --season test --out backtest/results/
python -m backtest.report --results backtest/results/ --out "reports/Fair price backtest.md"
```

## Risks
| Risk | Likelihood | Mitigation |
|---|---|---|
| The price sample is too small to separate the two gate settings. About 7,000 priced player-lines give perhaps 350 to 700 qualifying bets, so the return on them is known only to within several points [C] | High | The rule is fixed in advance and tests calibration of the passed bets, which needs fewer observations than profit; the report states the interval and says "cannot decide" if that is the result |
| StatsHub's last price is not a price the owner could have had (recorded hours early, or before lineups) | Medium | Task 9 measures the timing on a sample before the pull; findings are reported with that caveat or the pull is dropped |
| Sky Bet history is thin (absent on the August match checked) | High | Report Sky Bet separately; do not infer its margin from Paddy Power's |
| Agents copy price rows wrongly | Medium | Compact fixed row format, schema validation, 5% double pull with exact comparison |
| The test flatters the model because constants were fitted on the same matches | High if ignored | Task 6 holds out the test season; one re-test at most, on a second period (Task 8) |
| Shots, shots on target and tackles still rest on little data, even with Understat and FPL files added | Medium | Understat adds shots back to 2014/15; tackles and shots on target outside the Premier League stay "caution" unless the sample supports more |
| Understat or FPL counts differ from Opta, which the books settle on | Medium | Compare on the overlapping season (Task 1); state the difference beside each affected verdict |
| Cost of the price pull is higher than estimated | Medium | Task 9 times a 20-call batch first and re-states the estimate before the full pull |
| Calibration is read as proof of profit | Medium | The report separates "matches outcomes" from "beat the price", and gives the second only with its interval |
| Milestone 2 slips or its library changes shape | Medium | This plan imports the library through one module; nothing else depends on its internals |

## Acceptance
- [ ] All tasks complete
- [ ] Validation passes, coverage at or above 80%
- [ ] Reliability tables exist for every stat and line the skill prices, with old against new and a verdict each
- [ ] Team stats are split by league tier; unchecked areas are named, not implied
- [ ] The test season was excluded from every fitted constant
- [ ] Price-history depth, coverage and timing are measured and reported before any conclusion uses them
- [ ] The gate recommendation follows the rule fixed in this plan, or the report says the sample cannot decide
- [ ] The trust table is in the skill and matches the report
- [ ] Patterns mirrored where they exist; absences stated, not invented
