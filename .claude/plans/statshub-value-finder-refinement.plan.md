# Plan: StatsHub value finder refinement

**Source PRD**: `.claude/prds/statshub-value-finder-refinement.prd.md`
**Selected Milestone**: 2, Corrected fair prices (first of the agreed order 2, 3, 1, 4)
**Complexity**: Large

Evidence marks are the PRD's: [M] measured by the research on public match data, [F] full text read, [C] computed, [I] inferred, [U] unverified. "Owner-reported" means the owner's own account, not checked against a published rule.

## Summary
Move the skill's pricing arithmetic out of prose and into a small tested Python library that ships inside the skill folder, and rewrite the skill's pricing steps (3, 5, 6, 7, 8) to call it. The library replaces the single placeholders with per-stat measured constants, adds a match-odds term to every team mean, prices off a distribution of minutes instead of an average, and returns a separate fair price for each bookmaker settlement rule. The decision gate, the blend weight and the candidate search are left exactly as they are in v4; they belong to milestones 1 and 4. The same library is what milestone 3 will run over past matches, which is the reason to build it as code and not as instructions.

## What this milestone will and will not change for the owner
- Will change: the fair odds shown for each bet, the assumptions printed beside them (which settlement rule, which constants are less secure), and how many tool calls a finalist costs (the required position-vs-opponent step, about 11 calls per finalist, stops being required).
- Will not change: how many bets pass. The stacked gates stay until milestone 1, so scans will still return few picks after this milestone alone.
- Not shown by this milestone: that the new prices beat the bookmakers. It shows only that the code reproduces the measured figures. Calibration against match outcomes is milestone 3 [I].

## Design decisions (defaults; say if any should differ)
1. **Where the skill lives.** A new folder `skills/statshub-value-finder/` at the repo root, holding `SKILL.md` and `scripts/`. Not under `.claude/skills/`, which the ECC installer manages. The v4 text is imported unchanged in its own commit first, so every later change is a readable diff. The repo is public, so the skill text becomes public.
2. **One library, two callers.** `scripts/fairprice/` depends only on `numpy` and `scipy`, which v4 already uses inline. The live skill calls it through one command with JSON in and JSON out; milestone 3's backtest imports it directly.
3. **Constants are data, not code.** One `constants.json`, each value carrying its source, sample, date and a security mark. Shots, shots on target and tackles values rest on one partial season [U] and are marked "less secure"; the skill prints that mark beside any price built on them.
4. **Three settlement rules, named by what they do, not by bookmaker.**
   - `must_start`: the player's own count; void if he does not start. Price is conditional on starting.
   - `any_part`: the player's own count; stands if he plays at all, void only if he takes no part. Before lineups this price includes the chance he starts on the bench.
   - `carry_over`: the starter's count plus his replacement's count after he goes off (Super Sub at Sky Bet and Paddy Power, the equivalent at Bet365).
   A lookup table maps bookmaker, competition and market to a rule, filled with the owner-reported coverage from the PRD. Whatever the market itself shows on the day overrides the table, and the output always states which rule was assumed.
5. **Step 7 (position-vs-opponent) becomes an optional note that does not move the price.** It made forecasts worse on all five stats tested [M].
6. **Dropped outright:** the venue-split team model and the three-way k test, both worse than the season model alone [M]; per-player dispersion from 10-15 games, which is mostly sampling noise [I].

## Patterns to Mirror
The repo has no application code, no test suite and no logging. The only code is the research measurement scripts and the snippets inside the v4 skill. What exists is listed; where nothing exists that is stated, and the project's ECC rules apply instead.

| Category | Source | Pattern |
|---|---|---|
| Naming, positions | `research_notes/Football prop value finding/prop_modelling_methods_scripts/prep.py:27` | Position groups `ST, W, AM, CM, FB, CB, GK`. Reuse these codes so constants and measurements share keys. |
| Naming, stats | `research_notes/Football prop value finding/prop_modelling_methods_scripts/team1.py:8` | Stat keys `Shots, SoT, Corners, Fouls, Yellow`. Reuse, lower-cased, and add `tackles`, `fouls_won`. |
| Pricing function | v4 `SKILL.md:75` (`p_over(mean, line, disp=1.2)`) | Over 1.5 means P(X >= 2); Poisson when dispersion is near 1, negative binomial above. Keep the signature idea, make dispersion a per-stat lookup, add a binomial branch for dispersion below 1. |
| Data access | `prep.py:2-6`, `team1.py:5` | Measurement scripts read local files (`data_fbref/*.rds` via `pyreadr`, `dl/xgabora/data/Matches.csv`). Keep measurement scripts file-based and offline; the shipped library reads no files except its own `constants.json`. |
| Errors | none | The scripts have no error handling (`team1.py:3` silences warnings). Do not mirror. Apply `.claude/rules/ecc/common/coding-style.md`: validate at the boundary, fail fast with a clear message, never swallow. |
| Logging | none | No pattern exists. The library logs nothing; the command returns assumptions and warnings as fields in its JSON output. |
| Tests | none | No tests exist. Apply `.claude/rules/ecc/python/testing.md` and `common/testing.md`: pytest, arrange-act-assert, behaviour-named tests, written before the code, 80% coverage. |
| Style | `.claude/rules/ecc/python/coding-style.md` | Type annotations on every signature, frozen dataclasses, black, isort, ruff. |

## Files to Change
| File | Action | Why |
|---|---|---|
| `skills/statshub-value-finder/SKILL.md` | CREATE (v4 copy), then UPDATE | Baseline for diffs; then rewrite steps 3, 5, 6, 7, 8 and the settlement notes; rules version becomes v5 draft |
| `skills/statshub-value-finder/scripts/fairprice/__init__.py` | CREATE | Package entry |
| `skills/statshub-value-finder/scripts/fairprice/constants.json` | CREATE | Every measured constant with source, sample, date, security mark |
| `skills/statshub-value-finder/scripts/fairprice/constants.py` | CREATE | Load and validate the constants into frozen dataclasses |
| `skills/statshub-value-finder/scripts/fairprice/counts.py` | CREATE | Count distribution from a mean and a dispersion; whole ladder of lines from one distribution |
| `skills/statshub-value-finder/scripts/fairprice/team_mean.py` | CREATE | League average, per-stat venue factor, shrunk for and against ratios, recency weights, match-odds term |
| `skills/statshub-value-finder/scripts/fairprice/player_mean.py` | CREATE | Recency-weighted shrunk per-90 rate, scaled by the team's match factor; optional penalty-taker add-on |
| `skills/statshub-value-finder/scripts/fairprice/minutes.py` | CREATE | Minutes distribution for a starter by position and player; bench-appearance minutes |
| `skills/statshub-value-finder/scripts/fairprice/settlement.py` | CREATE | The three settlement rules and the bookmaker lookup table |
| `skills/statshub-value-finder/scripts/fairprice/cards.py` | CREATE | Player card chance from his fouls distribution, position, referee and league level |
| `skills/statshub-value-finder/scripts/fairprice/devig.py` | CREATE | Multiplicative margin removal for two-way count markets; the one-sided margin stays a parameter |
| `skills/statshub-value-finder/scripts/fairprice/cli.py` | CREATE | JSON batch in, fair odds per rule and per line out, with assumptions |
| `measurement/` (6 scripts, listed in Task 3) | CREATE | Derive the constants the research did not export in usable form |
| `tests/fairprice/` (one test file per module, plus `fixtures/`) | CREATE | Unit tests, golden-number tests, one end-to-end test of the command |
| `pyproject.toml` | CREATE | pytest path, coverage threshold, ruff, black, isort, mypy settings |
| `.gitignore` | CREATE | Keep downloaded match data (about 1 GB) and caches out of the repo |
| `.claude/prds/statshub-value-finder-refinement.prd.md` | UPDATE | Milestone 2 row only: status and plan path |

Not touched: `research_notes/`, `reports/`, and steps 1, 2, 9 and 10 of the skill, its Legs, Multiples, Builders, Logging, Snapshot, Review and Calibrate sections.

## Tasks

### Task 1: Baseline and scaffolding
- **Action**: Copy the v4 skill text into `skills/statshub-value-finder/SKILL.md` unchanged and commit it alone. Add `pyproject.toml`, `.gitignore`, the empty package and test folders. Install `pytest-cov` (not present in this environment).
- **Mirror**: Commit format from `.claude/rules/ecc/common/git-workflow.md`.
- **Validate**: `diff` of the repo copy against the account copy is empty; `pytest tests` runs and collects zero tests without error.

### Task 2: Confirm what StatsHub returns
- **Action**: One live call each to `getPlayerStats`, `getPlayer`, `getTeamPerformance`, `getTeamStatistics`, `getMatchOdds`, `getLineups` and `getReferee` for one upcoming fixture. Record which fields exist: per-match rows with minutes and a started flag, how many matches back, last season's totals, 1X2 and over/under 2.5 prices, referee match count. Write the result as the input schema of the command (`tests/fairprice/fixtures/example_batch.json` plus a short field table in the skill's pricing step).
- **Mirror**: Tool usage as in v4 `SKILL.md` steps 3-6.
- **Validate**: Every required input of Tasks 5-9 is either present in a recorded response or has a stated fallback (for example: no per-match minutes means the position minutes table is used unshrunk).

### Task 3: Measure the constants the research left in summary form
- **Action**: Six scripts in `measurement/`, each printing its table and writing its block of `constants.json`:
  1. `odds_term.py`: coefficients of the combined model (team averages plus supremacy plus chance of over 2.5 goals) for shots, shots on target, corners, fouls and yellows. The research reported the effect sizes and the weights on the averages term (0.85 shots, 0.72 corners, 0.62 shots on target, about 1.0 fouls and yellows) [M] but not the fitted coefficients.
  2. `dispersion_given_minutes.py`: per-stat player dispersion measured given the minutes actually played. The research figures (shots 1.14, shots on target 1.04, tackles 1.22, fouls 1.04, fouls won 1.08) [M] include the spread caused by varying minutes; using them together with a minutes distribution would count that spread twice.
  3. `minutes_tables.py`: by position, the chance a starter finishes and the distribution of his exit minute in five-minute steps (five-substitute era); the shrink constant for a player's own finish rate, chosen by walk-forward error as the other shrink constants were.
  4. `substitute_rates.py`: per-90 rates of substitutes relative to starters by position and stat (research range 1.24 to 1.69 for shots [M]), the position mix of the player who replaces a starter of each position, and the chance and minutes of a bench player's appearance.
  5. `card_by_fouls.py`: chance of a card given fouls committed in the match (0: 4.0%, 1: 19.2%, 2: 29.0%, 3: 34.8% [M]) split by position.
  6. `export_constants.py`: adds the values taken straight from the research notes (venue factors, team and player shrink constants, team dispersions, recency half-lives, referee shrink of about 80 matches) and validates the finished file.
- **Mirror**: `prep.py` and `team1.py` conventions for loading, position groups and stat keys; rewritten with functions and type annotations, not as flat scripts.
- **Validate**: Each script reproduces the matching figure already in `prop_modelling_methods.md` (for example home shots factor 1.108, striker finish rate 34.7%) to the printed precision before any new figure is accepted. Data comes from the session copy if present, otherwise re-downloaded from the two public sources the research used (`JaseZiv/worldfootballR_data`, `xgabora/Club-Football-Match-Data-2000-2025`).

### Task 4: Count distributions (`counts.py`)
- **Action**: Tests first. `pmf(mean, dispersion)` returns the full distribution: binomial matched to mean and variance when dispersion is below 0.98, Poisson from 0.98 to 1.02, negative binomial above. `p_over(pmf, line)` and `ladder(pmf, lines)` price any number of lines from one distribution. Reject non-positive means and negative lines with a clear error.
- **Mirror**: v4 `SKILL.md:75`.
- **Validate**: `pytest tests/fairprice/test_counts.py`. Includes: the v4 function's output is reproduced exactly at dispersion 1.2; probabilities sum to 1; a ladder is monotone.

### Task 5: Team mean (`team_mean.py`)
- **Action**: Tests first. Mean = league average x per-stat venue factor x shrunk for-ratio x shrunk against-ratio x match-odds term. Per-stat shrink constants (shots about 7, corners about 14, yellows 30 or more [M]); recency weights by half-life (10-20 matches for shots and fouls, 20-40 for corners and cards [M]); venue factor below 1 at home for fouls and yellows [M]. Devig the 1X2 and over/under prices inside the function.
- **Mirror**: The long-format team table and odds handling in `team1.py:27-38`.
- **Validate**: Golden test against the research illustration: home side, chance of over 2.5 at 0.52, win chance 15%, 45%, 75% gives about 10.0, 13.8, 18.4 shots [M], within the tolerance the fitted coefficients allow.

### Task 6: Player mean (`player_mean.py`)
- **Action**: Tests first. Recency-weighted per-90 rate from starts only, shrunk to last season's rate where it exists and to the position average otherwise, with per-stat constants (shots 5-10, shots on target 10-15, tackles about 8, fouls 5-10, fouls won 3-7 [M]). Scale by the ratio of the team's match mean to its usual mean with an elasticity of 1 [M]. Penalty-taker add-on of about 0.12 shots and shots on target per match as an explicit flag, off by default, because its only source is one hobbyist repository [U].
- **Mirror**: Shrink form `n/(n+k)` from v4 step 5.
- **Validate**: `pytest tests/fairprice/test_player_mean.py`: zero matches returns the prior; many matches returns close to the player's own rate; a 10% higher team mean raises the player mean 10%.

### Task 7: Minutes (`minutes.py`)
- **Action**: Tests first. For a starter: a distribution over minutes built from his position's table and his own finish rate shrunk toward it. For a bench player: chance he comes on and minutes if he does. Output is a small table of (minutes, probability), shared by every stat for that player.
- **Mirror**: Position codes from `prep.py:27`.
- **Validate**: Golden test: a striker at 3.0 shots per 90 under Poisson gives a 1+ chance of 91.3% with the minutes distribution against 92.4% with average minutes [M], within 0.3 points.

### Task 8: Settlement rules (`settlement.py`)
- **Action**: Tests first. Three functions turning a player's per-90 mean, his minutes distribution and a dispersion into a count distribution under `must_start`, `any_part` and `carry_over`. `carry_over` adds the replacement's count for the remaining minutes at the substitute rate for the likely replacing position, or at a named replacement's own rate when the caller supplies one. A lookup table from bookmaker, competition and market to a rule, filled from the PRD's owner-reported coverage, with a per-call override.
- **Mirror**: Rule wording in the PRD's Open Questions section.
- **Validate**: `pytest tests/fairprice/test_settlement.py`: for a player certain to play 90 minutes all three rules agree; `carry_over` is never below `must_start`; the gap for a striker's 1+ shots sits inside the 3 to 14 points the bookmaker research recorded (weak source, used as a sanity range only) [U]; the lookup returns the owner-reported rule for a Premier League shots market at each of the three books.

### Task 9: Cards and margin removal (`cards.py`, `devig.py`)
- **Action**: Tests first. Card chance = sum over his fouls distribution of the card-given-fouls table for his position, scaled by the league's current card level and a referee factor shrunk by matches/(matches + 80) [M]. The player's own card history gets almost no weight (shrink constant 34 to 80 or more [M]). `devig.py`: multiplicative method for two-way count markets [F]; the one-sided margin stays a parameter at v4's value until milestone 7.
- **Mirror**: v4 step 9 for where the margin enters.
- **Validate**: `pytest tests/fairprice/test_cards.py tests/fairprice/test_devig.py`: a 10-match referee sample moves the card chance by about 11% of its raw deviation [M]; two-way fair probabilities sum to 1.

### Task 10: The command (`cli.py`) and an early upload check
- **Action**: Tests first. Read a JSON batch of candidates from standard input, validate it, return for each: the mean, fair odds for every requested line under each applicable rule, the rule assumed per bookmaker, the constants' security marks and any warnings. Then zip the skill folder and ask the owner to upload it once as a separate test skill and run one command, because whether the claude.ai sandbox runs a bundled multi-file package is the main unverified assumption of this design [I].
- **Mirror**: None exists; follow the envelope idea in `.claude/rules/ecc/common/patterns.md` (success flag, data, error).
- **Validate**: `python -m fairprice.cli < tests/fairprice/fixtures/example_batch.json` returns valid JSON; malformed input returns a clear error and a non-zero exit. If the upload check fails, build a single-file version of the same code and re-test before Task 11.

### Task 11: Rewrite the skill's pricing steps
- **Action**: In `SKILL.md`: step 3 uses the team-mean function with match odds and drops the venue model and the k test; step 5 uses per-stat shrink; step 6 uses the minutes distribution; step 7 becomes an optional note that cannot move the price; step 8 calls the command and prints fair odds per settlement rule with the assumed rule and security mark; the settlement notes state the owner-reported coverage and that the market's own marking wins. Steps 1, 2, 9 and 10 and the multiples sections stay word for word.
- **Mirror**: v4's own section layout and tone.
- **Validate**: `git diff` of `SKILL.md` touches only the named sections; every number in the new text appears in `constants.json`.

### Task 12: Checks on real inputs
- **Action**: (a) Price a fixed set of about 20 example bets under v4 arithmetic and under the new library and show the two fair prices side by side, so the owner can see which bets get longer and which shorter. (b) One live dry run on an upcoming fixture through StatsHub: three players, all lines, all three books, with the assumptions printed.
- **Mirror**: v4 output format in step 10.
- **Validate**: Direction checks from the research hold: shots on target 1+ and fouls 1+ fair chances rise by about 2 to 3 points against v4; short team shots and corners overs fall by about 2 to 3 points [M].

### Task 13: Review, commit, push
- **Action**: Run the project's code review step (code-reviewer and python-reviewer agents per `.claude/rules/ecc/common/code-review.md`), fix anything rated critical or high, commit in conventional format, push to `claude/epic-clarke-vs67mv`, set milestone 2 to `complete` in the PRD.
- **Mirror**: `.claude/rules/ecc/common/git-workflow.md`.
- **Validate**: The commands under Validation all pass; `git status` is clean.

## Validation
```bash
cd /home/user/tips
ruff check skills/statshub-value-finder/scripts measurement tests
black --check skills/statshub-value-finder/scripts measurement tests
isort --check-only skills/statshub-value-finder/scripts measurement tests
mypy skills/statshub-value-finder/scripts/fairprice
pytest tests --cov=fairprice --cov-report=term-missing --cov-fail-under=80
PYTHONPATH=skills/statshub-value-finder/scripts python -m fairprice.cli < tests/fairprice/fixtures/example_batch.json
```

## Risks
| Risk | Likelihood | Mitigation |
|---|---|---|
| The claude.ai sandbox does not run a bundled multi-file package, or lacks `scipy` | Medium | v4 already runs `scipy` inline, so the dependency is likely present [I]. Task 10 tests one upload before the skill text is rewritten; fallback is a generated single-file version |
| Minutes spread counted twice (minutes distribution plus a dispersion measured across all minutes) | High if ignored | Task 3 script 2 re-measures dispersion given minutes |
| Shots, shots on target and tackles constants rest on one partial season | Medium | Marked "less secure" in the constants and in every price built on them; milestone 3 re-tests them against outcomes |
| StatsHub does not return a field the library needs (started flag, per-match minutes, last season) | Medium | Task 2 runs before any pricing code; each input has a stated fallback |
| The replacement under `carry_over` is unknown before the match | High | Position-average substitute rate by default; a named replacement can be supplied; the output says which was used |
| Owner-reported settlement coverage differs from what the research read on some points (the research found only search summaries for Bet365's and Paddy Power's competition lists) | Medium | The lookup table is a default only; the market's own marking overrides it; the assumed rule is printed with every price |
| The session's copy of the match data is cleared before Task 3 | Low to medium | Both sources are public and re-downloadable; the scripts check for the files and say what to fetch |
| Better description of outcomes is taken as proof of value | Medium | Stated in the skill text; calibration is milestone 3, and no historical prop prices exist to test profit against |
| The skill text and constants become public with the repo | Certain | Accepted default (the owner said a public repo is fine); can be moved to a private repo on request |

## Acceptance
- [ ] All tasks complete
- [ ] Validation passes, coverage at or above 80%
- [ ] Every constant in the skill's pricing steps comes from `constants.json` with a source and a security mark
- [ ] Fair odds are returned per settlement rule, with the assumed rule stated per bookmaker
- [ ] The measured figures used as golden tests are reproduced (Tasks 5, 7, 12)
- [ ] One upload of the skill to the owner's account has run the command successfully
- [ ] Gate, blend, candidate search and multiples sections of the skill are unchanged
- [ ] Patterns mirrored where they exist; absences stated, not invented
