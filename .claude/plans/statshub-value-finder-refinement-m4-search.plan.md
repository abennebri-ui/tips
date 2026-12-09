# Plan: StatsHub value finder refinement, wider and better-aimed search

**Source PRD**: `.claude/prds/statshub-value-finder-refinement.prd.md`
**Selected Milestone**: 4, Wider, better-aimed search (fourth in the agreed order 2, 3, 1, 4)
**Complexity**: Large
**Depends on**: milestones 2, 3 and 1 complete (they are). Uses the UK Odds API seven-day Pro trial the owner agreed to on 8 December 2026.

Evidence marks are the PRD's: [M] measured, [F] full text read, [C] computed, [I] inferred, [U] unverified. Vendor facts come from ukoddsapi.com pages read on 8 and 9 December 2026; the API documentation hosts (docs.ukoddsapi.com, api.ukoddsapi.com/docs) could not be reached, so everything about the API is the vendor's own claim until the first call.

## Summary
The one gate passes a bet only when one of the owner's three books stands clear of the rest of the market. Milestone 3 showed that the model alone does not find value on mainstream lines. It could not show whether prices that stand clear are value, because StatsHub's stored prices hold one line per player and only the best price elsewhere.

This milestone uses the UK Odds API trial to get every bookmaker's price on every line, at several times before kick-off, for finished matches. Each price is then settled against what happened. That answers three questions:
1. Do the bets the gate passes win more than they cost?
2. Which stats, books, price bands and times give them?
3. When during the day are prices most worth acting on?

The live scan is then rebuilt to look first where the answer says, using StatsHub, which stays the live source once the trial ends.

## What the owner gets
1. A tested answer, with the pass mark fixed before any result is seen: on finished Premier League matches, did bets the gate would have passed make money, and how sure is that?
2. Each book's margin by stat, price band and time before kick-off, with known capture times. This settles milestone 3's open point that StatsHub does not say when its prices were taken.
3. How often each of the owner's books stands clear, and of whom: Bet365 against the Sky Bet / Paddy Power pair, both against the rest. That is the PRD's "disagreement as the main signal", measured rather than assumed.
4. The best time to scan: the day before, the morning of, or after line-ups.
5. A rewritten candidate pool and timing in the skill, built on what the test found. If the test finds no value, the skill says plainly where it looked and found none.
6. A per-scan count, so the four-week count the owner accepted can start.
7. Evidence for milestone 7: whether the feed is worth £149 a month after the trial.

## Things the owner has to do
- **Start the trial**, only when I say Part A is ready, because the seven days run from sign-up. I cannot sign up for you, and I won't send your details to the vendor.
- **Check the payment terms when signing up.** No page that loaded says whether a card is taken or whether the trial turns into a paid plan [U]. If it does, cancel before day 7 unless the results make it worth keeping. I can schedule a reminder for day 6 if you want one.
- **Enter the key in the secure form** I open once you have it. I never see it. The network proxy adds it to requests to the API's host, which also opens that host to this session.

## Design decisions (defaults; say if any should differ)
1. **The API is for research; StatsHub stays the live source.** After the trial the skill must work without the feed, unless you choose to keep paying. The live scan therefore uses StatsHub's `getOutliers` and `getPlayerStatsWithOdds`. The trial data decides where those calls are aimed.
2. **History first, live polling only if history is thin.** The vendor lists capture times, a snapshot at a chosen time, and a price timeline per selection [F: vendor page]. If history covers the season so far, every finished match can be read at fixed times before kick-off without anyone watching the clock. If it covers only days, the plan falls back to snapshots of upcoming matches taken while the trial runs (Task 5b).
3. **Snapshot times:** 24 hours, 3 hours (before line-ups) and 40 minutes (after line-ups) before kick-off. Line-ups are normally out about an hour before kick-off [I]. A snapshot stands for its time only if its own capture is before kick-off and no more than 3 hours, 1 hour and 20 minutes respectively earlier than the time asked for. This rule was fixed on 9 December 2026 after the probe found hourly captures in August, before any test result (`pull.counts`).
4. **The test is on the Premier League**, where outcomes are in hand (FPL Core Insights covers 2026/27 shots, shots on target, fouls, fouls won and cards; tackles are not in it). Other leagues are measured for margins and how often the owner's books stand clear, but not settled, because no free source gives their players' fouls [M: milestone 3]. Tackles are measured for margin only.
5. **Gate as shipped.** The gate is 0.9 market and 0.1 model, power 1.07, 3% edge, at least three other books. The reference is the best price at the other books, so the test uses exactly what the skill uses. The 3% and the power are not re-tuned on this data. A second, exploratory pass shows what the result would be at other thresholds and is labelled exploratory.
6. **Pass mark, fixed now, before any price is pulled.** Taken over every bet the gate passes on starters, at the 40-minute snapshot, one bet per player, stat and line. The bet goes to the owner's best price, chosen on price alone; if that price cannot be judged, the line has no bet. Chances are the shipped model's (`new`). The gate settings are pinned in `backtest/stand_clear.py` (`PREREGISTERED_GATE`, checked against `constants.json` by a test), and `run` takes no gate argument:
   - **"Value shown"**: return per £1 above zero with the 95% interval (clustered by match) above zero, and the hit rate at least the gate's final chance less two standard errors.
   - **"Consistent with value, not proven"**: return at or above zero, or the interval spanning zero, while the hit rate check holds.
   - **"Not value"**: the hit rate falls short of the final chance by more than two standard errors, or return is below zero with the interval below zero.
   - Fewer than 100 passed bets, or bets from fewer than 10 matches: "too few to judge", with the count and return stated. The 10-match floor was added on 9 December 2026, in review, before any price was pulled. With very few matches, the clustered errors cannot be trusted.
   The 3-hour and 24-hour snapshots get the same three verdicts, reported separately. They are not pooled with the 40-minute one, because the same bet at three times is one bet, not three.
7. **Bets only on starters, judged under each book's own rule.** This uses the settlement rules from milestone 2, as the price backtest did.
8. **Raw vendor data never enters the repository.** It goes under the git-ignored `data/ukodds/` folder, kept in its own directory and read as untrusted. Only summary tables are committed. The repo is public, and I found no terms of use on the vendor's site permitting redistribution [U].
9. **Cost is requests, not tokens.** Pulls run as plain Python with no agents. Each match needs 2 requests per full-package snapshot, so 6 per match at three times [C from the vendor's "package=full costs 2"]. The capture list is read only in the probe. All 150 or so Premier League matches this season come to about 900 requests, a fraction of the 5,000 an hour allowed. The client keeps a spend ledger on disk (`data/ukodds/spent.json`) and refuses a call that would pass its budget (1,500 by default) across every run. Five more leagues, for margins only, would add about 5,000.

## Patterns to Mirror
| Category | Source | Pattern |
|---|---|---|
| Pulled price rows | `backtest/prices/schema.py:1-40` | One row per match, player, stat and line; validated at read; prices bounded |
| Joining prices to outcomes | `backtest/prices/join.py:89-150` (`_within`, `_same_surname`, `_match_ids`) | Name matching with initial check; refuse unknown teams; one row per key |
| Settlement per book | `backtest/prices/join.py:137-190` (`bet_kind`, `_status`) | Void or count per book's rule |
| The gate | `skills/statshub-value-finder/scripts/fairprice/gate.py` (`verdict`, `one_sided_reference`) | Import it, never re-implement it |
| Clustered errors, scores | `backtest/score.py` (`clustered_se`, `reliability`) | By match, centred |
| Report tables | `backtest/report.py` (`markdown`, `_write`, `price_sections`) | Section list of (title, frame); markdown writer |
| Measured settings into constants | `measurement/export_constants.py` (`read_gate`) | Measured file to constants block, with sample and interval |
| Errors | `fairprice/request.py` | ValueError naming the field |
| Tests | `tests/backtest/test_price_join.py`, `tests/fairprice/test_gate.py` | pytest, arrange-act-assert, unit marks, recorded fixtures |
| HTTP client | none in the repo | New; standard library or `requests`, retry with backoff, a dummy key header that the proxy replaces |

## Files to Change
| File | Action | Why |
|---|---|---|
| `backtest/ukodds/__init__.py` | CREATE | Package |
| `backtest/ukodds/client.py` | CREATE | GET with retry, a request counter, raw JSON written under `data/ukodds/raw/<endpoint>/` |
| `backtest/ukodds/probe.py` | CREATE | Day-one coverage report: books by market and league, history depth, capture spacing |
| `backtest/ukodds/pull.py` | CREATE | Captures and snapshots at the three offsets for a list of finished events; resumable |
| `backtest/ukodds/parse.py` | CREATE | Raw JSON to long rows (event, kick-off, captured at, offset, book, market, player, line, side, price); written after the first real responses are seen |
| `backtest/ukodds/link.py` | CREATE | Events and players to FPL ids, reusing `join.py` name matching (moved into a shared helper) |
| `backtest/prices/names.py` | CREATE | `_within` and `_same_surname` moved out of `join.py`, unchanged |
| `backtest/stand_clear.py` | CREATE | Every owner-book price through `fairprice.gate`, settled; the pre-registered verdicts; margins by time and band |
| `backtest/report.py` | UPDATE | "Prices that stand clear" section from `stand_clear.py` |
| `reports/Wider search.md` | CREATE | The write-up, sourced / measured / inferred labels |
| `skills/statshub-value-finder/SKILL.md` | UPDATE | Step 1 (candidate pool), scan timing, step 10 count line, Calibrate section |
| `skills/statshub-value-finder/scripts/fairprice/candidates.py` | CREATE, only if the test supports it | Ranks StatsHub outlier rows into a call plan for the scan |
| `.claude/prds/statshub-value-finder-refinement.prd.md` | UPDATE | Milestone 4 status; open questions on the feed and the margin by price |
| `tests/backtest/test_ukodds_*.py`, `tests/backtest/test_stand_clear.py` | CREATE | Tests, with fixtures cut from real responses (trimmed, players renamed) |

## Tasks

### Part A: before the trial starts (no key needed)

#### Task 1: client and pull scaffolding
- **Action**: Tests first. A client that takes a path and parameters, sends `X-Api-Key` with a dummy value (the proxy injects the real one), retries 429 and 5xx with backoff, counts requests and stops at a set budget, and writes each response to disk before parsing anything. A pull plan that, given events and offsets, lists the calls it will make and skips any already on disk, so an interrupted pull resumes.
- **Mirror**: error style of `fairprice/request.py`; frozen dataclasses for settings.
- **Validate**: unit tests with a fake transport; `ruff`, `mypy`, `pytest`.

#### Task 2: the stand-clear test, written before any data
- **Action**: Tests first. `stand_clear.py` takes long price rows for one snapshot and outcome rows, picks each line's prices at the owner's books, builds the reference from the other books, calls `fairprice.gate.verdict`, settles under each book's rule, and returns the verdict of Design decision 6. Synthetic data with a planted edge must come out "value shown"; data with none must not.
- **Mirror**: `backtest/prices/gate.py` (`check`), `backtest/score.py`.
- **Validate**: unit tests; the verdict logic is committed before the trial starts, so the pass mark cannot drift after results are seen.

#### Task 3: shared name matching
- **Action**: Move `_within` and `_same_surname` from `join.py` to `backtest/prices/names.py` without changing behaviour; `join.py` imports them.
- **Validate**: the existing join tests pass unchanged.

#### Task 4: refresh outcomes
- **Action**: Re-download FPL Core Insights so 2026/27 outcomes run to the latest round; confirm the 40 matches of milestone 3 still match.
- **Validate**: row counts by round; spot-check two matches against StatsHub `getMatchDetails`.

**Then I tell you Part A is ready, and you start the trial.**

### Part B: trial day 1

#### Task 5: probe
- **Action**: Ask for the key through the secure form (header `X-Api-Key`, host `api.ukoddsapi.com`). Then, at about 50 requests:
  - list events for a past date and an upcoming one;
  - pull one upcoming Premier League match with `package=full`;
  - read the captures for three finished matches (last weekend, a month back, August).
  Record:
  - which of Bet365, Sky Bet and Paddy Power return player shots, shots on target, fouls, fouls won, tackles and cards;
  - which leagues carry player markets;
  - full ladders or one line;
  - how far back captures go, and how often;
  - whether prices carry their own time.
- **Decision point**: I report this to you the same day.
  - If none of the three books returns player shots or fouls, the trial cannot answer the question. I say so, and you can cancel at once.
  - If history is shallow, Task 5b replaces Task 6.
- **Validate**: probe report committed (counts and dates only, no prices).

#### Task 5b (only if history is shallow): live snapshots
- **Action**: For upcoming Premier League matches during the trial, take full snapshots at the three offsets using scheduled wake-ups of this session, then settle after full time. This gives one or two matchweeks at most, so the verdict will likely be "too few to judge", and the report says so up front.

### Part C: trial days 1 to 3

#### Task 6: pull
- **Action**: For every finished Premier League match this season that history covers, take snapshots at the three offsets. Then do the same for La Liga, Serie A, Bundesliga, Ligue 1 and the Championship, for margins and stand-clear rates only. Write the parser against the real responses (Task 1's tests get fixtures trimmed from them).
- **Validate**: requests used against the plan; rows per match; no match missing a snapshot without a logged reason. Every snapshot's own capture time must be before kick-off. A capture at or after kick-off is dropped and logged, because "at or before" is the vendor's promise and the client does not check it.

#### Task 7: check the feed against StatsHub
- **Action**: On the 40 matches of milestone 3, compare the feed's last prices before kick-off with the StatsHub archive, book by book, for the same player, stat and line. Report the share that agree exactly, and, for those that differ, which capture time they match. That dates StatsHub's stored prices (the open [U] in milestone 3) and checks the feed against an independent copy.
- **Validate**: agreement table in the report.

### Part D: trial days 3 to 5

#### Task 8: run the test and measure
- **Action**: Link events and players to outcomes (`link.py`). Run `stand_clear.py` at each offset. Then measure:
  - margins by book, stat, price band and offset;
  - how often each owner book stands clear, and of whom (Bet365 against the pair; the pair against the rest; one book of the pair against the other);
  - the price-band margin shape, against the power 1.07.
  Exploratory, and labelled so: verdicts at 2% and 5% thresholds, and by stat.
- **Validate**: report tables rebuilt by `python -m backtest.report`; numbers in the write-up traced to them.

#### Task 9: write-up and decision
- **Action**: `reports/Wider search.md`, labelled as before. It covers:
  - the verdict at each offset;
  - where passed bets come from (book, stat, band, time);
  - the feed check;
  - what it does not show;
  - decisions taken without asking;
  - requests used.
  It ends with a recommendation on keeping the feed (milestone 7). I report to you before day 6, so you can cancel in time.

### Part E: after the trial (no feed needed)

#### Task 10: rebuild the live search
- **Action**, depending on Task 9:
  - **If any verdict is "value shown" or "consistent with value"**: rewrite step 1 so the pool starts from `getOutliers` restricted to the owner's books and the stats and bands where passed bets came from. Fetch whole sides' prices with `getPlayerStatsWithOdds` only for matches with outliers. Set scan times to the offset that did best. Add `candidates.py` only if ranking outlier rows by hand proves error-prone in the dry run.
  - **If the verdict is "not value"**: the step 1 text says where the search looked and found nothing, keeps `getOutliers` as the pool, and the scan reports the count of lines judged so the four-week count can run.
  Either way, every scan ends with the count line from step 10.
- **Mirror**: SKILL.md step structure; the gate untouched.
- **Validate**: dry run on one live matchday through the claude.ai upload, with the count recorded; `pytest`; skill example test.
- **Done, 9 December 2026**: "consistent with value" branch. Passed bets came from every price band, so no band was cut; getOutliers' own cap of 10 stays. `candidates.py` was added: page 1 alone is 30 rows and the round about 1,400, too many to rank by hand. Local dry run on the 12 to 14 December round: 30 rows, 23 candidates, all marked `check`. Still to do: the dry run through the claude.ai upload, which the owner runs.

#### Task 11: close
- **Action**: Update the PRD (milestone 4 status; open questions on the feed, margin by price and supplier weak points), code review by an independent agent, fix findings, then format, lint, type-check, test with coverage, rebuild the package and push.
- **Done, 9 December 2026**: PRD updated; independent review, with its HIGH findings fixed (scope read before prices, a duplicate line keeps the best edge, the stopping rule dropped); 603 tests pass; package rebuilt to `dist/`.

## Validation
```bash
PYTHONPATH=skills/statshub-value-finder/scripts:. python -m pytest tests -q --cov=fairprice --cov=backtest
ruff check measurement skills/statshub-value-finder/scripts tests backtest
mypy backtest measurement skills/statshub-value-finder/scripts/fairprice
PYTHONPATH=skills/statshub-value-finder/scripts:. python -m backtest.report --prices backtest/prices/archive --priced-with backtest/results/players_shipped.pkl
```

## Risks
| Risk | Likelihood | Mitigation |
|---|---|---|
| The feed does not return the owner's books' player shots or fouls (the vendor's Bet365 page names only goalscorer and cards) | Medium | Day-one probe; cancel at once if so |
| History is shallow, so few finished matches | Medium | Task 5b live snapshots; the verdict says "too few to judge" rather than stretching |
| Too few passed bets even with full history, since the gate is strict | Medium | Pass mark has a "too few" verdict; exploratory thresholds shown but not adopted |
| The trial auto-converts to £149 a month | Unknown | You check at sign-up; the report lands before day 6; optional reminder |
| The feed's prices are wrong or late | Low to medium | Task 7 checks it against StatsHub on 40 matches |
| Raw vendor data published by mistake | Low | Kept under the git-ignored `data/`; only summaries committed; checked before each commit |
| Response format differs from the vendor's examples | High | Parser written after the first responses; Part A code does not depend on the format |
| The live StatsHub calls cannot reproduce what the feed showed (one line per player) | Medium | Task 10 designs around what StatsHub returns; the dry run counts calls |
| The test reads the result into the gate | Low | Pass mark and gate fixed before the pull; anything else marked exploratory |

## Acceptance
- [ ] Part A merged before the trial starts, including the pre-registered verdict code
- [ ] Probe reported on trial day 1
- [ ] Verdict at each offset with counts and intervals, reported before trial day 6
- [ ] Feed checked against StatsHub on the 40 milestone 3 matches
- [ ] Skill's candidate pool and timing rewritten on the result; per-scan count in every scan
- [ ] No raw vendor data in the repository
- [ ] Validation passes; patterns mirrored
