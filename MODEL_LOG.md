# Model log

## Vision (set by the owner, 2026-10-26)

The product is the most comprehensive resource for betting on NFL tackles. That means three things, and every
change is judged against all three:

1. **A site that is easy to use** and shows what matters without digging.
2. **Automatic updates at the right times**: fresh stats every morning, fresh lines as books post them and again
   after inactives, grading the morning after.
3. **The most accurate picks**, with the standard being **at least five picks per NFL week that are as close to
   certain as a tackle prop can be**: the "weekly five", five locks a week that the model is nearly certain will
   hit.

**Where the wins come from (owner, 2026-10-26): an edge the market has not seen or is not pricing.** The
model's job is to know something the book does not: a stadium crew that splits tackles differently, a backup
stepping into a vacated role, an outlier game the line overreacts to, a defence that will be on the field more.
So no grade, lock or parlay may be sourced from the book's opinion. The book's price is what we bet *against*;
it is used to compute the expected return and, in the projection blend, to keep our claimed edges honest. It is
never an input that makes a pick look better because the book agrees with it. Agreement with the market is not
evidence; disagreement backed by our own evidence is the product.

No tackle prop is a guarantee, so the weekly five is run as a measured target, not a promise: the five highest
lock-score picks of the week (one per player) are named before kickoff, pinned at the top of the site, and their
record is tracked on its own. The season-long standard for the weekly five is a 70%+ hit rate. If it falls short,
the lock score and the pick rules are what gets changed, in that order. Before any change is pushed, answer:
does it make the site easier, the updates timelier, or the weekly five more reliable? If none, don't push it.

**How the pricing engine of 2026-11-09 sits with this** (the owner delegated the decision that evening: "take full
creative liberty in how to make this the most rigorous model"). The claimed chance is no longer shrunk toward 50%:
it starts from the book's fair price and moves half of the way to the model's own chance. That is the use this
vision already allows ("to keep our claimed edges honest"), done with the price instead of the raw line. What the
vision forbids still cannot happen, and a test in the smoke suite enforces it. With no disagreement the chance is
the book's own and every price loses its margin, so nothing is a pick because the book agrees. A pick is chosen on
its cautious edge and graded on that edge and on the model's own chance, and neither can improve when the book
moves toward the model. The locks are ranked by the model's own chance, which does not look at the book at all.

## About this file

**Dates and times in this log are Edmonton local time** (MDT or MST, whichever is in force on that date), and
every schedule in the project is defined in Edmonton time. Entries from 2026-10-23 to 2026-10-26 were written
against UTC timestamps; from 2026-10-26 (MDT) onward they are local. Alberta stays on UTC-6 all year from
2026-11-01 ("Alberta Time": the clocks did not go back); entries from that date that say "MST" mean Edmonton local
time, six hours behind UTC.

The memory of this project, in two files since 2026-11-09:

- **MODEL_LOG.md (this file)** is read first and in full: the vision, how the model works now, the rules of
  evidence, the decision register (every live rule with its evidence and what would revert it), the
  rejected-experiments register (everything tried and dropped, one line each), the open issues, the latest research
  round and post-mortem, the changelog since the rebuild, the ideas backlog and the known pitfalls.
- **MODEL_LOG_ARCHIVE.md** is the history, moved there unchanged: research rounds 1 to 10, the audits and question
  sections, the post-mortems of weeks 7 and 8, every changelog entry through 2026-11-09, the specification that
  was replaced, and the review whose open-issues register led to the rebuild. Search it before repeating an
  experiment: the rejected register here names the round each write-up is in. One erratum covers all of it:
  **evidence quoted before 2026-11-09 was counted on the uncorrected record** (duplicate rows, late and phantom
  picks; for example "A 16-2" in the week 8 post-mortem). The corrected record is in the audit entry of that date.

Read this file before changing anything. After changing anything, append a changelog entry (date, what, why,
evidence, revert condition) and a line in the decision register or the rejected register. A change that is not in
this log did not happen. When this file passes about 1,200 lines, move the oldest changelog entries and research
rounds to the archive, unchanged. The site's Patch log tab is built from both files (`pipeline/patchlog.py`), so
keep the headings' form: "## Research ...", "### ..." under "## Weekly post-mortems", "### <when> (<what>)" under
"## Changelog".

Losing picks are not mistakes. Tackle props are high-variance and a good bet loses often. A mistake is a change
made without evidence, a change not tested, a change not recorded, or a known pitfall repeated. This file exists
to prevent those.

## The Baseboard: how the picks are made (from 2026 week 16; rebuilt from the ground up 2026-12-22)

The owner, the morning after the Slammer's first game (0-2, both by one tackle; the engine's A picks 17-12 against B
34-21): "go back to the start and find out why our estimates for a lot of these are poor ... The A grade should be a
very easy hit ... go back to the baseboards and fix it and come back with an entirely new model ... delineate old
versus new for week 16 and onward." What was found is in the changelog entry of 2026-12-22: the Slammer's call on a
player moved with the random seed of its trees (only 18 of 45 lines it graded A under some seed were A under all
five), its history skipped every game a defender played without a tackle, and nobody can forecast the plays a defence
will face (the best fit misses by 7.5 plays a game, against 7.7 for the league average). The Baseboard is built so
each of those is visible and priced, not hidden in a black box. Code: `pipeline/baseboard.py`; settings:
`config.BASEBOARD`; evidence: `tools/baseboard_study.py`.

**expected count = plays his defence will face x share of them he is on the field for x his tackles per play on the field**

1. **Plays faced** (carries + completions + sacks against the defence). A least-squares fit refitted every week on
   the last four seasons' team-games: the defence's own recent plays faced, the opponent offence's recent volume,
   the defence's own offence's volume, the opponent defence's plays faced, the spread, the total and home (recent
   games weighted, half-life 8 games, last season at 0.3). Its typical miss (7.5 plays) goes into every chance.
2. **On the field.** His snap share, weighted with a half-life of one game (last season at 0.3); its swings too.
3. **Rate.** His tackles (combined, official solo or official assists) per play he was on the field for, over his
   games with snap counts, games with no tackle counted as zero (half-life 30 games, last season at half weight),
   pulled toward his position's rate over the last two seasons as if he had 100 more plays of it.
4. **Chance.** A negative binomial whose spread is the three pieces' own uncertainties (the plays model's miss, the
   rate's sample, the snap share's swings) and a small extra per market, then a calibration per market fitted on
   the model's own out-of-sample calls (`config.BASEBOARD["cal"]`, slopes 0.50 combined, 0.62 solo, 0.76
   assists). Settings 1 to 3 were chosen on 2023 alone (the burn-in season); 2024 to 2026 are the test.
5. **Pick, grade, stake.** The side with the better return at its own price; a pick needs a chance of 58%+ and a
   positive return at the price. **A** (1 unit): the chance at 62%+, AND a settled role (8+ earlier games, 80%+ of
   the snaps last game and lately, a steady share), AND a second opinion: the Slammer's count model
   (`pipeline/slammer.py`, still trained every morning) gives the same side 62%+. **B** (0.5): any other pick at
   60%+. **C** (0.25): 58% to 60%. Never an Over on combined or solo tackles. Locks: the A picks, by chance.
   The busy-game chance (plays at the plays model's miss above its forecast) is on every card; it does not grade
   (rejected register). Rule 0 by construction: neither model sees a line or price; the price only decides whether
   a side pays (the smoke test moves every price and checks nothing else moves).

The records are kept apart from week 16: "Since the rebuild" is the Baseboard's picks from week 16
(`config.BASEBOARD_LIVE`); "Since the engine" is closed (weeks 10 to 15, the engine's own picks); the Slammer's two
picks (week 15, Monday, 0-2) count only in "All plays to date".

**Alternate solo lines (from 2026-12-30, decision AL1).** The same expected count and spread give the chance of every
solo line 0.5 to 12.5 for each defender, calibrated per side (`pipeline/altlines.py`, `config.ALTLINES`), graded 5.0 to
10.0 on the Alt lines tab with the price each is worth. DraftKings' alternate solo ladder comes with every full odds
pull (`data/odds_alt`); an Under the model makes worth 5%+ more than its price is a value leg, and two tickets are
built from them for the next slate day (Steady three, -300 to -700 legs; Value two, -150 to -250), recorded in
`data/alt_value_legs.csv` and graded on the official solo count. They are not picks: no units, and outside the weekly
five and its records.

## The Slammer (rebuilt from scratch 2026-12-21; one game of picks; since 2026-12-22 only the A grade's second opinion)

The owner, after week 15: "completely rewrite your entire algorithm ... an entirely new formula ... rework everything
down from the absolute baseboards and forget everything from the past." The rules below replace every pick, grade and
stake rule of the engine (the section after this one, kept because the engine still fills the card's other numbers:
tags, game logs, the injury and role flags). No old rule is carried over: no book-share holes, no sleepers, no leans,
no Stack, no blend of the book's chance with the model's. The past was kept only as data to test on.
Code: `pipeline/slammer.py`; settings: `config.SLAMMER`; evidence: `tools/slammer_study.py` and the changelog entry
of 2026-12-21.

1. **Count.** A gradient-boosted Poisson model (scikit-learn `HistGradientBoostingRegressor`, 300 trees, 15 leaves,
   80 games a leaf) predicts the next game's count in the line's market (combined, official solo or official
   assists) from 22 inputs, every one from earlier games only: the count over the last 1, 3, 8 and 17 games and
   the season; per snap over the last 8; per snap x recent snaps; snap share last game, last 3, last 8 and its
   trend; snaps last 3; games played (career, season) and weeks since the last; the defence's opportunities faced
   (carries + completions + sacks) over its last 8; the opponent's opportunities generated over its last 8; the
   spread for his team, the total and home. It never sees a line or a price. Trained each morning on every lined
   game since 2023 before the week (19,094 rows on 2026-12-21; every game when the saved lines are too few, as on
   synthetic data).
2. **Chance.** The count becomes the chance of beating the line through a negative binomial with the market's
   spread (variance over mean, measured on the training games of starters), then a calibration per market
   (`config.SLAMMER["cal"]`, logit slope 0.27 combined, 0.38 solo, 0.47 assists: the raw tails were about three
   times too sure of themselves).
3. **Pick, grade, stake.** For each line the side with the better return at its own price. A pick: a win chance
   of 58% or more and a positive return at the price. Grade by the chance alone: A 64%+, B 60% to 64%, C 58% to
   60%; stakes 1, 0.5 and 0.25 units. Never an Over on combined or solo tackles. Locks: the A picks with the
   highest chance (the lock score is the chance out of 100), every market. Rule 0 holds by construction: the
   chance never looks at the book; a price only decides whether a side pays (a shorter price can cost a pick its
   place, never raise its grade; the smoke test checks both).

## How the old engine works (rebuilt 2026-11-09, live weeks 10 to 15; its picks retired 2026-12-21)

Standing rule (2026-10-30): **a lock must come from where the model is reliable.** A player whose season history
does not describe his current role, or who may not play, can be a pick, never a lock, an A or a parlay leg.

1. **Who plays, and for whom.** Statuses come from three feeds merged per player-week, most severe wins: the
   league's weekly injury report, ESPN's injury feed, and the league's weekly roster (injured reserve, PUP, NFI,
   suspended, exempt, the week's inactives). A traded player moves to his new team when the depth chart or the
   weekly roster (a row newer than his last game) shows him there; his old team's position group gets the vacancy
   flag and, in its first game without him, the next-man-up flag for its backups.
2. **The projection** (`model.project_frame`, `model.finalize_projections`). A factor model and a second model,
   blended 40/60.
   - Factor model: two bases blended 60/40, the per-game base (season-to-date tackles per game, shrunk toward last
     season or a position prior: LB 0.5 games, S 1, CB 3, DL 3) and the per-snap base (tackles per real defensive
     snap, shrunk toward last season, x his expected snap share from a situation-aware share model x his defence's
     expected snaps). Then the factors switched on in `config.FACTORS`: next man up (x1.10 for a backup when a
     regular at his group is out), spread tilt, opponent volume (expected carries + completions + sacks against
     what he has faced), depth chart, coverage targets and missed tackles, indoors for corners, outlier damping.
     Then one level calibration from the backtest.
   - Out of the factor model since 2026-11-09, each still an input to the second model: stat crew, snap trend,
     run/pass mix, bye, injury report, role shift, the vacancy rule. The code stays and each is re-tested every
     morning (point 12).
   - Second model: a gradient-boosted corrector (Poisson loss, three seeds), trained every morning on every
     defender-game since 2023, with the factor model's number and the raw signals as inputs, the next-man-up flag
     among them. It carries 60% of the final number.
   - Solo = the combined number x his solo share (his own, shrunk toward his position's over 150 tackles since
     2026-11-10: a season of a player's own share is mostly noise; the positions' shares are CB 0.66, S 0.57,
     LB 0.49, DL 0.44) x the
     league's 3-week solo drift x a solo level per position x this season's official-count factor (the books and
     the box score count a tackle made with an assist as solo: 1.024 in 2026; the model trains on solo alone, the
     stable series). Assists = combined less solo.
3. **The spread.** Counts are negative binomial (binomial under 1) with variance = spread x mean. The spread is
   fitted by maximum likelihood around the out-of-sample final projection, per position, per class (expected at
   60%+ of the snaps or under) and per market: combined LB 1.32 / 1.38, S 1.33 / 1.43, CB 1.25 / 1.48, DL 1.08 /
   1.17; solo LB 1.18 / 1.20, S 1.18 / 1.28, CB 1.18 / 1.36, DL 1.02 / 1.08. A new role adds 0.45 (0.20 solo),
   fitted the same way; a neutral site adds 0.15.
4. **The engine: one chance per line** (`model.price_lines`, `config.ENGINE`). For every posted line:
   - the **book's fair chance**: its two-way price with the margin taken out in proportion, averaged over the books
     that quote both sides of exactly that line. A one-sided price is priced against those books; with none, the
     line is passed;
   - the **model's own chance**: from its number and spread at that line, held inside 2% to 98%;
   - the **win chance**: logit(p) = logit(fair) + w x [logit(model) - logit(fair)], with w = 0.65 on solo lines,
     0.35 on combined and 0.5 on assists (on 25 weeks of closing lines of 2025 and 2026 the solo weight is confirmed
     and nothing beats these by t 2: open issue 22);
   - the **cautious chance**: the same with half of w;
   - the return at the win chance and the **cautious edge** (cautious chance x decimal odds - 1) at this book's
     price. The side with the better return is the line's side.
5. **Pick, lean, no pick.** A pick has a cautious edge of zero or better. A lean has 2%+ at the win chance and is
   under water at the cautious one: shown, logged, never staked. Never a pick: a player ruled out or doubtful,
   fewer than 3 games of data, and an Under on a next-man-up backup the share model expects under 60% of the snaps
   (the projection runs 16% low on exactly those), a line that does not fit the player (one book alone on the
   player and market, the model's own chance 93%+: a mis-posted line or another player of the same name), and a
   solo Over on a line the book has set at 58% or more of its own combined line (item 6: decision H1).
6. **Grades and the lock score** (since 2026-11-10, noon; decision H1). The grade follows the book's own solo
   share: its solo line divided by its combined line for the same player (the consensus lines). At 58% or more the
   line is flagged (`config.HOLES`). A: a solo Under pick on a flagged line that is also a sleeper (item 11), the
   checklist clear. B: any other solo Under pick on a flagged line. C: every other pick; since 2026-11-24 a C is
   shown as a lean and not staked (`config.ENGINE["c_as_lean"]`), except, since 2026-11-30, a combined Under priced
   -140 or longer, which stays a staked C (`config.ENGINE["c_stake"]`; decision H2). So the staked picks are the
   flagged solo Unders (A, B) and those combined Unders (C). The size
   of the cautious edge no longer sets a grade. The lock score is the model's own chance out of 100. Combined projections carry
   the level for players who get lines (actual over projected on the season's earlier lined games; decision R7).
7. **The checklist** (never a lock, an A or a parlay leg): new role, next man up, reduced role, back from absence,
   new team, fewer than 3 games in his current role, questionable, snap counts missing for his last game, an Over.
8. **Locks.** A picks only, highest model chance first, one per player, at most 3 on a one-game slate day and 5
   otherwise, at most two of a kind (side x market x position). A slate with no A has no lock.
9. **Stakes** (`grade.size_stakes`, `config.STAKE`, mode "grade" since 2026-11-10; decision S3). The stake is the
   grade's units: A 1, B 0.5, C 0.25 (from 2026-11-24 to 11-30 every C was a lean; since then the combined Unders
   at -140 or longer are staked C picks), and nothing trims it. Until 2026-11-16 stakes were scaled down together to
   stay within 5 units a game, 20 a kind (side x market) a slate day and 25 a slate day; the owner took the caps off
   (S3). The caps remain in the code, set to None, as do the quarter-Kelly stake and the divisor for like picks
   (mode "kelly").
10. **Parlays.** None since 2026-11-24 (`config.PARLAYS_ON = False`): first because every combined pick was a lean, and since
    2026-11-30, when combined Unders came back as C picks, because the owner took parlays off the Plays tab. Until then: one per slate day, 2 or 3 legs, combined tackles only (books refuse solo legs in a same-game
    parlay). A leg must be a pick, lock-eligible, with a model chance of 60%+ (56% if too few), at most two of a
    kind. The chance is the product of the legs' win chances times the same-defence correlation ratio. When two
    legs share a game the price recorded is the product divided by that ratio, flagged as an estimate.
11. **Sleepers** (frozen since 2026-11-09): solo Unders with the model 0.5+ under the line and his season median
    within a tackle of it (combined Overs with the model 0.5 to 1.0 over were the second kind until 2026-11-24, when
    R1 took them off: 21-19 over their first 40). Graded A/B/C from the model's own chance,
    a steady role and the game's volume; never the price. Own record, 1 unit each, never a lock. Each carries the
    engine's read of the same line at its price.
12. **The backtest** (`pipeline/backtest.py`), every morning: the final projection scored out of sample (the
    corrector trained on earlier seasons only, a fold a season) in Poisson deviance; every factor tested on the rows
    it moves, with season-weeks as the unit, for every player and for the regulars who get lines; the spread
    refitted; calibration and the shape of the distribution checked around the same projection. A factor that
    fails, or one that is out and passes, raises a flag on the site (never an automatic change).
13. **Grading and records** (`pipeline/grade.py`). ESPN's final box score settles a pick when its game ends; the
    official stats confirm overnight. **A bet settles once**: the first box score that grades it is kept
    (`data/settled.csv`), as at the book; a later stat correction is counted, not applied. One bet per player x
    market x side in every record; a pick logged after kickoff or on a line its game's board was not offering is
    void. Every record carries a likely range (a 95% interval that allows for a week's picks winning and losing
    together).
14. **The scoreboard** (`pipeline/evaluate.py`, Track record: "Against the market"). The win chance on every
    closing line the model had a number for, picked or not, scored in log-loss beside the book's own fair closing
    chance, by week. The line log (`data/lines_log.csv`) keeps the engine's read of every line so any rule can be
    scored later without having been live. The weeks since the engine's first week (`config.ENGINE_LIVE`) are
    reported by themselves: its verdict is read only there. Three candidates (`config.SHADOW`) are scored on the same
    lines against the engine and never used. The record of the engine's own weeks, with every condition of the
    decision register counted (`grade.engine_era`), is on the site as "Rules on trial". All of it is also written
    in plain text to `data/weekly_five.md`, because the site's copy is sealed and a post-mortem starts from it.
15. **Operations.** One workflow, the ticker, beats all day: the daily once after 4:15 am Edmonton, a pull at each
    slot, live grading when a game ends; a run that ends starts the next. Before each pull the odds-credit budget
    (`run.credit_budget`, `run.govern`) prices the rest of the month and keeps what is worth most per credit: the
    pull an hour before each kickoff first, then the Thursday and Monday looks, then Saturday night's, then the
    rest, then the assists market. The site is sealed behind a password; the repository is public.
16. **What a card shows.** The grade, the win chance, the cautious edge, the stake; both opinions (the model's
    number and chance, the book's fair chance and the number its price implies); the Game logic row: how far each
    signal moved the final projection, measured by rebuilding it with that signal neutral; the rundown.

## Evidence rules and the validation protocol

Rules of evidence (2026-11-09; they bind every change after this date):

1. **The week is the unit.** The picks of a week share a shock (every solo Under on the board won 68%, 64% and 53%
   in weeks 7, 8, 9). Differences are tested paired with season-weeks as clusters (`backtest.paired`); a record is
   read with its likely range (`grade.hit_interval`). A t from rows treated as independent is not evidence.
2. **Judge on who is priced.** Books post lines on regulars (expected at 80%+ of the snaps, `config.REGULAR_SHARE`).
   A projection change is decided on them, not on every defender: the corrector weight of 0.8 was better for every
   defender (t -4.5) and no better for regulars.
3. **The yardstick.** Poisson deviance for a projection (it is used as a mean; the absolute miss rewards the median
   and is reported, not decided on). Log-loss against the book's fair closing chance for a probability. No-vig
   closing-line value for timing.
4. **Out of sample, or marked provisional.** Projection pieces: walk-forward by season with the corrector retrained
   per fold. Pricing rules: on weeks not used to choose them. A number looked at on the weeks it was chosen on is
   labelled so wherever it is quoted. The engine's rules were chosen on weeks 7 to 9 of 2026; its first week is
   `config.ENGINE_LIVE` (2026 week 10). The scoreboard and the record report the weeks from there on by themselves
   ("since the engine"), and a revert condition in the decision register is read on those weeks alone.
5. **Rule 0 as a test.** At a fixed model chance, more agreement from the book must never raise what chooses a
   pick (the cautious edge) or its grade. The smoke test checks it over the whole grid.
6. **Frozen until 2026-12-08** (`config.FROZEN_UNTIL`; weeks 10 to 13). No bar, weight or cap in ENGINE, STAKE,
   FACTORS or GBM changes before then unless a defect is found (wrong arithmetic, a crash, data that is not what
   the code assumes). A candidate is tested in the shadow on the line log and written down as a candidate (open
   issues); its numbers are fixed in `config.SHADOW` before the weeks that test it, and the daily scores it on every
   closing line (decision R6). 100 changelog entries in 17 days against three graded weeks is why: no rule set had
   been left alone long enough to be measured.
7. **After the freeze, one change at a time,** each with its revert condition written before it ships.

Protocol before pushing a change to the model, pricing, bars, stakes, schedule or data sources:

1. `python tests/smoke_test.py` passes. For a change to `docs/index.html`, `python tests/browser_test.py SITE` passes too (the
   site in a real browser at a phone's width and a computer's; SITE is what the smoke test writes with
   `SMOKE_SITE_OUT` set). Both results are read before the commit.
2. A projection change: the full test. The final projection walk-forward by season, corrector retrained, deviance,
   paired by season-week, on regulars and on everyone (the pattern is in Research round 11; `backtest.walk_forward_final`
   and `backtest.paired` are the pieces). The daily `factor_tests` table is the standing version at the factor-model
   level; its flags say when to run the full one.
3. A pricing or pick rule: score it on the line log against the book's fair close (`pipeline/evaluate.py`), weeks as
   the unit, and replay the graded weeks pull by pull through the live functions (`tools/replay_five.py`): record,
   calibration, units at the stakes.
4. Run the real daily in a scratch copy and read the board it makes. The solo-count error of 2026-11-09 and the
   missing-column crash of the rebuild were both found this way, not by the smoke test.
5. Record the change here: changelog entry, register line, revert condition.
6. Never fit a parameter to the weeks used to judge it and call it validated.
7. After the push, read the result of the Test workflow on GitHub. It runs the smoke test on a clean machine with
   only `requirements.txt` installed; a red check there is a failed push, whatever the test said by hand.

## Decision register

Every rule the model runs on: its value, the evidence, since when, and what would revert or re-open it. "Regulars":
players expected at 80%+ of the snaps. "Folds": the final projection out of sample, a fold a season (2024, 2025,
2026), corrector trained on earlier seasons only; deviance per game, t with season-weeks as the unit; negative is
better. "The closing lines": 745 lines of weeks 7 to 9, one per player and market, official box scores, the model
numbers logged at the time; these are the weeks the pricing rules were chosen on, so every figure from them is
in-sample. The full write-up is Research round 11.

**The Baseboard (from 2026 week 16; supersedes SL1 and SL2 for the picks it makes)**
- **BB1. The Baseboard makes the picks** ("The Baseboard" above). Evidence (`tools/baseboard_study.py`, walk-forward:
  each week's plays model and position rates fitted on earlier games only, each week's calibration on earlier weeks'
  out-of-sample calls, settings chosen on 2023 alone; DraftKings' own closing line and price): log-loss against the
  book's no-vig close, book then Baseboard, 2024 0.6837 / 0.6786 on 5,815 lines, 2025 0.6865 / 0.6756 on 5,266,
  2026 weeks 1 to 15 0.6839 / 0.6825 on 5,674 (the first model here to beat the book in all three seasons); on the
  lines both scored, the Slammer 0.6853, 0.6796, 0.6849 against the Baseboard's 0.6773, 0.6748, 0.6849. At the grade
  stakes: 2024 +66.5 units on 470.0 (+14.1%), 2025 +92.4 on 554.0 (+16.7%), 2026 +68.4 on 585.0 (+11.7%); 89%, 89%
  and 87% of weeks up. Weeks 10 to 15 of 2026, at the close: A 17-10, B 196-129, C 71-56. Since 2026-12-22.
  **Revert** to the Slammer (`config.BASEBOARD_ON = False`) if, over the first 150 decided Baseboard picks, the units
  at the stakes are below -10 or the hit rate's likely range lies wholly under 55%.
- **BB2. The A grade: 62%+, a settled role and the second opinion at 62%+.** Above 62% the chance alone stopped
  sorting: picks at 62-64%, 64-66%, 66-70% and 70%+ all hit 62% to 67% (2024-25 and 2026 alike). A settled role
  lifted the 62%+ picks from 63% / 62% to 67% / 69% (2024-25 / 2026); the Slammer agreeing at 62%+ on top made A
  hit 69.1% (68 picks), 72.6% (73) and 75.8% (99) in 2024, 2025 and 2026: +16.6%, +24.2%, +27.6% a bet; about 5 a
  week. B 66.1%, 64.8%, 61.4% (+16.6%, +15.4%, +9.1%); C 52.8%, 61.3%, 55.7% (-1.5%, +16.1%, +5.2%). The rule was
  read on all three test seasons at once (2026 agreed with 2024-25), so its live record is the real test.
  **Revert** to A by the chance alone at 64% if, over the first 40 decided A picks, A hits under 60% or does not beat
  B; re-open the role and second-opinion bars then.
- **BB3. B 60%+, C 58% to 60%; stakes 1, 0.5, 0.25; no combined or solo Over** (as SL2's floor and SL3, re-tested on
  the Baseboard: C stays positive in two of three seasons and small). Revert: a band's live return below -5% over
  100 of its picks. **C off since 2026-12-30 (BB6).**
- **BB6. No C: a chance under 60% is not a pick** (`config.BASEBOARD["c_off"]`; the owner, 2026-12-30, after C went 12-18
  in week 16). C was the weakest band in every test season: hit 52.6%, 60.3%, 55.7% (2024, 2025, 2026 weeks 1-15, refit
  of 2026-12-30) when it said 59.0%; -1.8%, +14.1%, +4.3% a bet. Without it the rest hit 65.9%, 65.3%, 63.1% (from
  62.5%, 63.9%, 60.9%), +15.6%, +15.8%, +11.2% on the units staked (from +13.1%, +15.5%, +10.1%); 14 fewer units over
  the three seasons, the same 83% of weeks up. Week 16 without C: 40-22, +3.60 on 33.0 (as bet 52-40, +1.85 on 40.5).
  No filter rescued C on all three seasons (rejected register). The line log still scores every line in the band.
  **Revert** (C back at 0.25) if the 58% to 60% band, scored on the line log at DraftKings' price on the side the model
  takes, returns above +5% a bet over its next 150 lines.
- **AL1. Alternate solo lines, value legs and two tickets** (`pipeline/altlines.py`, `config.ALTLINES`; the owner,
  2026-12-30; tickets replaced the near-sure parlay the same day). Every defender with 60%+ of the snaps expected gets the
  chance of every solo line 0.5 to 12.5 from the Baseboard's expected count and spread, calibrated per side; grade 5 + 5
  x (chance - 0.5) / 0.48, capped at 9.4 for a role that is not settled. An Under's price: a book's own Under where one
  posts the line, else the complement of DraftKings' alternate Over plus a 5% margin (`under_margin`). A **value leg**:
  an Under, settled role, worth 5%+ more than its price (`edge_min`). **Tickets**, the next Edmonton slate day with two
  or more games, one leg a game, largest edges first: **Steady three** (legs priced -300 to -700) and **Value two** (-150
  to -250); fixed at the day's first kickoff. Overs never: DraftKings' alternate Overs lost at every price in the test.
  Rule 0: the chance never sees a price; the price decides only whether a leg pays (the same test the picks use). Not
  picks: no units, outside the weekly five and its records (`data/alt_value_legs.csv`, the tab's own line).
  **Revert** (the tickets come off the tab; the ladder stays) if over their first 150 graded value legs the legs return
  under 0 at their logged prices, or hit more than 4 points under what they said; or if the Steady three wins under 8 of
  its first 15 tickets.
- **BB4. Settings and calibration frozen** at the 2026-12-22 fit. Refit with `tools/baseboard_study.py` at the start
  of a season or after 300 new graded lines, choosing settings on the earliest season only.
- **BB5. The records apart.** "Since the engine" closed at week 15 (`config.ENGINE_LIVE["last_week"]`) and holds the
  engine's own picks only (`grade.model_of`); "Since the rebuild" is the Baseboard's from week 16; the line log
  says which model made each number (`model`) and the scoreboard scores the engine on its own numbers and the
  Baseboard on its own calibrated chance (open issues 30 and 31, fixed). The E, H and SL conditions are not read on
  Baseboard picks.

**The Slammer (2026-12-21; its picks were week 15's Monday only; since 2026-12-22 only BB2's second opinion)**
- **SL1. The Slammer makes the picks** (count model, calibration, chance bands; "The Slammer" above). Evidence
  (`tools/slammer_study.py`, walk-forward: blocks of four weeks, each trained only on earlier games; calibration of
  each week fitted only on earlier weeks' out-of-sample calls; DraftKings' own closing line and price, no shopping
  across books): at the grade stakes 2024 +43.6 units on 518.0 staked (+8.4%), 2025 +77.5 on 357.5 (+21.7%), 2026
  weeks 1 to 15 +40.0 on 454.8 (+8.8%); 85% of the 48 weeks up. A 64%+: +11.7%, +11.4%, +15.1% a bet; B: +10.7%,
  +25.3%, +2.3%; C: -2.4%, +21.6%, +11.5%. Weeks 10 to 15 of 2026, at the close: +11.2 on 154.8 (+7.2%), against
  the engine's +5.47 on 100.6 (+5.4%) at the prices it took. Since 2026-12-21. **Revert** to the engine's rules
  (config.SLAMMER_ON = False) if, over the first 150 decided Slammer picks, the units at the stakes are below -10,
  or the hit rate's likely range lies wholly under 55%; re-open the bars if A does not beat C over 150.
- **SL2. Bands: A 64%, B 60%, C 58%; nothing under 58%.** Under 58% the picks returned -4.6%, +4.5%, -3.3%
  (walk-forward, one band 56-58% was +9.0%, +5.0%, +4.5% and stays out to keep the slate to about 60 picks a
  week). Revert: a band's live return below -5% over 100 of its picks.
- **SL3. No Over on combined or solo tackles.** In the first test (before the sides were fixed) those Overs lost
  in every season (combined -6.7%, -9.8%, +5.9% only on 181 in 2026; solo -20.6%, -13.2%, -7.1%). Assists Overs
  stay (+2.4%, +11.3%, +9.2%). Re-open: a new season's walk-forward with those Overs positive.
- **SL4. Calibration frozen** at the walk-forward's fit (2026-12-21). Refit with `tools/slammer_study.py` at the
  start of a season or after 300 new graded lines, never on the live record alone.

**Projection**
- **P1. Two bases, 60% per game and 40% per snap.** Removing the per-snap base costs regulars +0.0138 (t +2.9, folds
  2025-26). Since 2026-10-30. Revert: the daily test calls it "hurts" and the full test agrees.
- **P2. Factors in the factor model:** coverage targets and missed tackles (removing it: +0.0058, t +2.6 for
  regulars), next man up x1.10 (+0.0016, t +1.2), spread tilt (+0.0029, t +0.9), opponent volume (+0.0017, t +0.9),
  indoors for corners (+0.0007, t +0.5; +0.0025, t +1.4 over three folds), depth chart (nothing overall, +0.034 on
  the 71 regulars it moves), outlier damping (0.0000). None hurts; at the factor-model level each earns its place on
  the regulars it moves (t -1.5 to -8.2). Revert one: "hurts" in the daily table (t at or above +2) and the full test
  agrees.
- **P3. Factors out since 2026-11-09:** stat crew (adding it back: +0.0024, t +1.4 for regulars), bye (+0.0022,
  t +1.4), injury report (+0.0025, t +1.3), role shift (+0.0031, t +1.9), vacancy rule (+0.0047, t +1.8; +0.32 on the
  46 regulars it moves, t +2.1), snap trend (-0.0008, t -0.4), run/pass mix (-0.0017, t -1.2; +0.0012 over three
  folds). Together, with P5: regulars -0.0089 (t -2.8) and everyone -0.0077 (t -3.2) against the old design, folds
  2025-26; over all three folds -0.0024 (t -0.6) and -0.0050 (t -2.4); the 2024 fold alone, where the corrector had
  one season to learn from, +0.0064 (t +0.9) for regulars. Each stays an input to the corrector. Back in: the daily
  table calls it a "candidate" (t at or below -2 on the regulars it moves) and the full test agrees. **Role shift, full
  test 2026-12-07** (the daily's "candidate" flag of week 13): the final projection with it, corrector retrained
  walk-forward, regulars -0.0011 (t -0.6; 2024 -0.0046, 2025 +0.0009, 2026 +0.0017), everyone +0.0017 (t +1.4): the
  full test does not agree; it stays out.
- **P4. Corrector weight 0.6.** Tested against 0.8: for everyone the best weight by fold is 0.5, 0.9, 1.0; for regulars
  0.4, 0.6, 0.7, and 0.8 is no better than 0.6 on folds 2025-26 (-0.0085 against -0.0089) and worse on the 2024 fold
  (+0.024, t +2.3). Since 2026-10-27, kept 2026-11-09. Re-open: a full 2026 fold in which regulars prefer 0.8 by t -2.
- **P5. The next-man-up flag is an input to the corrector.** New 2026-11-09, adopted with P3 as one design.
- **P6. Shrinkage by position** (LB 0.5 games, S 1, CB 3, DL 3), solo share shrunk over 150 tackles of the
  position's share (CB 0.66, S 0.57, LB 0.49, DL 0.44; 25 tackles and 0.72, 0.62, 0.52, 0.45 until 2026-11-10, 11 am:
  changelog. Back to 25 if the solo deviance on regulars is worse with it over the 2026 season's remaining weeks by
  t +2, or the engine's solo margin over the book on weeks 10 to 13 is worse than the old share's on the same lines),
  league solo drift
  over 3 weeks, solo level per position, the official-count factor (1.024 in 2026, refreshed every morning). Rounds 1
  to 5 and the 2026-11-09 solo-count entry (archive). Re-open with a full extra season.
- **P7. The spread is fitted, not set:** maximum likelihood around the out-of-sample final projection, by position,
  class (60%+ or under) and market, refitted every morning; the new-role addition too (0.45 combined, 0.20 solo). It
  had been 1.57 for linebackers and 1.45 for safeties (now 1.32 and 1.33). The distribution's tails: 5.3% below its
  5th percentile, 4.7% above its 95th. Neutral site +0.15 is a setting (too few games to fit). Since 2026-11-09.

**Pricing**
- **E1. The book's fair chance:** proportional no-vig, averaged over the books quoting both sides of the same line.
  The proportional split is off by about a point at very short or long prices (open issue).
- **E2. Win chance = fair chance moved 0.5 of the way to the model's, in log-odds.** The closing lines: fitted weight
  +0.53 (se 0.20); log-loss 0.6823 against the book's 0.6898, the model alone 0.6865, the old raw-line blend 0.6827;
  better than the book in each week (+0.004, +0.013, +0.005). Honest limits: on solo lines the old blend scored
  better (0.6716 against 0.6753) and on combined the engine barely beats the book (0.6894 against 0.6918); with the
  rebuilt projection's own numbers the margin over the book is +0.0044 (t +1.0). Since 2026-11-09, provisional.
  Revert toward the book (a smaller weight) if the scoreboard's margin is negative by two standard errors after
  week 13; raise only by the same test.
- **E3. Cautious chance = the same at 0.25; a pick has a cautious edge of zero or better; a lean has 2%+ at the win
  chance.** The closing lines: picks 68-45 (60%, +17% a bet); cautious edge 0 to 2%: 37-25; 2%+: 31-20; leans 72-68
  (-1.3%); no pick 264-228 (+0.1%). Provisional (round numbers, looked at on those weeks).
- **H1. The grade follows the book's own solo share; no solo Over pick on a flagged line.** Since 2026-11-10, noon,
  on the owner's go-ahead ("take creative liberty... do whatever you think is best"); it replaces E4 and the A rule
  of R7. A: a solo Under pick on a line the book set at 58%+ of its own combined line, also a sleeper, checklist
  clear. B: any other solo Under pick on such a line. C: every other pick. Evidence: the flag itself is confirmed
  out of sample twice (176-103 on 2026 weeks 1 to 6, 609-363 on 2025, after it was found on weeks 7 to 9); replayed
  on 21 weeks, A 106-35 (75%), B 210-106 (66%), C 621-428 (59%), in that order in each of four stretches, where the
  cautious edge ordered nothing (B 60%, C 60%); the engine's solo Over picks on flagged lines 8-19, losing in each
  stretch. The B and C definitions were drawn on those same 21 weeks: in-sample. Revert, read on weeks 10 to 13
  and on at 30 A, 40 B and 100 C picks ("Rules on trial"): A under 60% or not ahead of B and C, back to the sleeper
  rule (`a_rule="sleeper"`); B not ahead of C, B and C become one grade; C under 52.4%, C picks become leans.
  **Applied 2026-11-24 (owner's go-ahead), for C:** C picks went 45-55 over their first 100 (the count fixed for ties,
  issue 28; it read 46-54 and 47-53 before), and the solo Unders on an unflagged line, every one of them a C, 17-23 over their first 40. C picks are
  shown as leans and not staked (`config.ENGINE["c_as_lean"]`); that takes both, and with them every combined pick
  (combined Unders were 15-7, inside C's failing 100) and so the parlay. A and B stand; their reads at 30 and 40
  continue. Revert: `c_as_lean=False`. Re-read the C leans at the 2026-12-08 review on the line log; a part of them
  that clears 52.4% over 40 more (combined Unders first) can come back as its own grade.
- **H2. Combined Unders priced -140 or longer are staked C picks** (since 2026-11-30, the owner's review after week
  12; `config.ENGINE["c_stake"]`, 0.25 units, the C stake). Evidence, one bet per player, line and side at the best
  price, picks and positive leans as the engine read them: +14.6% a bet on 410 (58.5%) in 2024, the season no rule
  was chosen on; +23.5% on 174 (62.6%) in 2025; +29.6% on 29 (65.5%) in 2026 weeks 4 to 9; +7.9% on 26 (57.7%) live
  in weeks 10 to 12. A profit in 93%, 87% and 100% of the replayed weeks and two of three live weeks. Priced shorter
  than -140 they lost in three of the four (-15.9%, +4.8%, -66.6%, -18.8%; 53 bets in all), so those stay leans: a
  cut that only ever removes a pick when the book agrees more, which rule 0 allows. Added to A and B at the stakes,
  the three seasons read +42.7, +73.7 and +18.4 units against +27.7, +63.5 and +16.2, and live +7.6 against +7.1;
  the hit rate of the staked set falls 3 to 5 points (64.3% to 60.8% in 2024; 70.0% to 65.2% live) because a C hits
  less often than an A or a B and is staked a quarter as much. No parlay comes back with them (S3, parlays). Revert
  ("Rules on trial", read from week 13 on only, since weeks 10 to 12 helped choose it): under 54.5% (the break-even
  at -120, their usual price) over their first 40 graded, they go back to leans (`c_stake=None`).
- **H3. Assists have a level for lined players, and the engine's assists Overs are staked C picks** (since 2026-12-07,
  the owner's go-ahead after week 13: "Build and test"; `config.LINED_LEVEL` kinds combined and assists, the same
  shrink 100 and clip 0.9 to 1.1 as combined, and `config.ENGINE["c_stake2"]`, 0.25 units). Evidence, every closing
  assists line of the replays of 2024, 2025 and 2026 weeks 4 to 9 and the live weeks 10 to 13, the level for each
  week from the same season's earlier weeks only (as the daily sets it), one unit at the best two-way price: the
  engine's assists Overs (cautious edge 0+) **47-49 (+2.4% a bet) in 2024, 47-22 (+40.8%) in 2025, 32-21 (+21.8%) in
  2026 weeks 4-9, 21-19 (+13.8%) live**, against 13-20 (-12.6%), 54-33 (+27.3%), 22-15 (+23.1%) and 11-6 (+39.1%)
  without the level. Positive in all four at a clip of 1.2 (+4.4% in 2024) and at shrinks of 50 and 200 (+4.1%,
  +3.5%): not a tuned setting. The level found 2024's assists running low (1.05 by week 5, the clip of 1.10 from
  week 11); 2025 0.92 early to 1.04 late; 2026 1.00 to 1.08. On the assists scoreboard the level helps in 2024
  (-0.0062 to -0.0025) and 2026 weeks 4-9 (+0.0087 to +0.0095) and costs a little in 2025 (+0.0095 to +0.0091) and
  live (+0.0026 to +0.0022): it is adopted for the Overs it makes, not as a better forecast everywhere. Assists Unders
  with the level stay leans (-6.3% in 2024). Assists stay out of A, the locks and the parlays (trial market). Revert
  ("Rules on trial", from week 14 on): under 48% (the break-even at +108, their usual price) over their first 40
  graded, they go back to leans (`c_stake2=None`); the level stays unless it is found to hurt the assists scoreboard
  by two give-or-takes. Replays of past seasons run with every level at 1 (`tools/season_test.py`: the line log holds
  this season only), so their assists Overs read without it; the evidence above is the closing-line test.
- **H4. The Stack: a solo Under the engine does not stake is a B pick when it scores 3 of 4 points at a price that
  beats the win chance** (since 2026-12-14, the owner's go-ahead after week 14: "some of these picks should have been
  As to reflect our true intel"; `config.ENGINE["stack"]`, 0.5 units). The points: the book's solo line flagged (58%+
  of its own combined), the model's own chance 55%+, expected under 95% of the snaps, the model's number half a tackle
  or more under the line. Written down as an experiment on 2026-12-13 before week 14's Sunday (changelog), where the
  list went 9-0. Evidence, every closing solo line, one unit at the best price: Stack 3+ +12.0 / +19.6 / +13.7 / +8.5%
  a bet (2024 / 2025 / 2026 weeks 4-9 / live weeks 10-13); at a price that beats the engine's win chance +13.4 /
  +21.8 / +19.4 / +12.7%, and worse than it +6.6 / -1.6 / -9.4 / -4.3%. **The ones not already A or B** (what the rule
  adds): 143-83 (63.3%, +10.6%), 81-39 (67.5%, +18.8%), 39-22 (63.9%, +9.6%), 38-24 (61.3%, +11.3%); A and B with
  them gain units in every period at about the same hit rate (63.6 to 63.5%, 67.0 to 67.1%, 71.2 to 68.1%, 63.0 to
  62.0%). Of those added, the flagged ones pay in all four (+10.5 / +21.4 / +16.2 / +4.4%); the unflagged lose in 2026
  weeks 4-9 on 16 (-9.1%) and pay in the other three: adopted as written down. They hit like B, not A: the grade
  is B. Not changed with it: no C pick moves to A (the combined Unders the model is surest of do not hit better: 70%+
  67 / 59 / 25 / 63% against 54 / 67 / 73 / 58% under it). Revert ("Rules on trial", from week 15): under 56.5% (the
  break-even at -130, their usual price) over their first 40 graded, they go back to leans (`stack=None`).
- **E4 (replaced by H1). Grades: B at a cautious edge of 2%+, A with a model chance of 70%+ and a clear checklist.** The closing
  lines: 13-6. Replay of weeks 7 to 9: A 10-6, B 20-21, C 73-58: the order is not there yet (ranges overlap).
  Built only from numbers that cannot improve with the book's agreement (rule 5 above). Provisional.
- **E5. The lock score is the model's own chance; locks are A picks, highest first,** 3 a one-game slate day, 5
  otherwise, two of a kind at most; solo and combined; never an Over; never assists. Replay: locks 6-4. The
  solo-only rule of 2026-11-08 was lifted with the pricer that caused it (combined Unders with a cautious edge of 2%+
  went 14-6 at the closing lines).
  Back to solo only if combined A picks hit under 55% over their first 20.
- **E6. Overs are picks under the same test and never locks.** Live 28-40 before the engine; picks at the closing
  lines 6-9; tackle Overs in the replay 15-20. No separate weight for Over disagreements: +0.18 (se 0.62) against +0.63 (se 0.27) for
  Unders is not a difference. Re-read at 40 further Over picks.
- **E7. Next man up:** never a lock or an A, and his Under is not a pick when the share model expects him under 60%
  of the snaps. Out of sample the final projection runs 12% low on next-man-up backups (918 games), all of it on
  those expected under 60% (16% low, +0.43 tackles, t +3.3 on 710 games; the 208 expected at 60%+ are level; measured at a
  corrector weight of 0.8). New
  2026-11-09. Lift when a correction for it passes the full test.
- **E8. Not a pick:** out, doubtful or on a reserve list; fewer than 3 games.

**Stakes and parlays**
- **S3. The stake is the grade's units: A 1, B 0.5, C 0.25, with no cap** (since 2026-11-16, the owner's decision:
  "I don't want to ever miss a good pick because of caps"). Until then: caps of 5 units a game, 20 a kind a slate
  day and 25 a slate day as a safety net. A cap never took a pick off the board; it cut every stake of a busy game
  or day together, A picks included (week 10, Vikings at Packers: four A picks at 0.8 to 0.95 while ten C picks
  stayed). What the caps did on the record: one game in 36 replayed weeks (2025 week 7, Raiders at Chiefs, 6.25
  units held to 5), none in 2024 or 2026 weeks 4 to 9; 0.8 of 50 units on week 10's logged picks. Without them the
  three replayed seasons read +179.8 units on 866.5 staked against +180.0 on 865.25 (20.7% against 20.8%). What is
  given up is the limit on one game or one day going wrong together: week 10's Sunday carried 31.3 units as bet
  (open issue 27), and a day like it now stands in full. S3's own test is unchanged and is now read on the ladder
  alone. Raised with the owner, not restored without him, if one slate day loses more than 15 units; a cap is put
  back by giving it a number in `config.STAKE`.
  The ladder itself: since 2026-11-10, noon (owner's go-ahead, as H1); it replaces S1 and S2. On 21
  replayed weeks the Kelly stakes returned what one size did (+19.9% against +20% a unit) and lost on 2026 weeks 4
  to 6 where flat bets won; replayed with the ladder: +131.0 units on 560 staked (+23.4%) against +143.1 on 719
  (+19.9%), a worst week of -0.1 units against -4.5, +18.8% against +6.5% on the 2026 weeks, a staked profit in 20
  of 21 weeks against 18. Fewer units are out (27 a week against 34), so the same bankroll wins a little less in
  total and risks less; a larger unit restores it. A stake is now a round number on 99% of picks. Revert to
  `mode="kelly"` if, over weeks 10 to 13, the ladder's return per unit is under the same picks' return at one size.
- **S1 (replaced by S3). A quarter of Kelly at the cautious chance, 0.1 to 3 units.** Sized on the cautious chance because no edge
  is proven: a pick that only just passes gets the minimum. Move to the win chance when the scoreboard's margin
  over the book is two standard errors positive.
- **S2 (replaced by S3). The slate as one book:** divide by 1 + (N - 1) x 0.02 per kind per slate day; caps of 4 units a game, 10 a
  kind a day, 15 a day. 0.02 is the weekly shock as a correlation (6.5 points of hit rate against a binomial
  spread of 49). Week 9 as bet: 59.9 of 100 units on one Sunday. Replay under these rules: 19.5, 20.1 and 29.5
  units a week, -0.0 units on 69.1 staked, against +17.7 at one unit a bet: the stakes did not help, because C
  picks out-hit B picks in those weeks.
- **S3. Parlays:** legs are picks, combined only, lock-eligible, model chance 60%+ (56% if short), 2 or 3 legs; a
  same-game price is the product divided by the correlation ratio, flagged as an estimate. Replay: 0-4 at 0.1 unit.

**Sleepers, records, operations**
- **R1. Sleeper rules frozen** as of 2026-11-09 (archive: changelog of 2026-11-08 and 2026-11-09). Each kind comes
  off if it hits under 55% over its next 40; the A rule is reviewed if A sleepers hit under 70% over their next 20.
  **Applied 2026-11-24 (owner's go-ahead):** the combined-Over sleepers came off (`config.SLEEPER["comb_over_off"]`),
  21-19 over their first 40. The solo-Under sleepers stay (15-12, running; 21-15 at 36 of 40 on 2026-11-27). **Met 2026-11-27: the A sleepers 13-7 (65%) over their first 20, under 70%: the A rule is due for review** (owner's decision; week 12 post-mortem, point 5). **Read 2026-11-30: the solo-Under sleepers 23-17 (57.5%) at their 40th, over 55%: they pass and stay** (week 12 post-mortem, Sunday, point 5).
  **Amended 2026-12-05 (owner's go-ahead): a solo-Under sleeper graded C (role not settled) is no longer listed**
  (`config.SLEEPER["c_under_off"]`): 4-3 (-6% a bet) in 2024, 5-8 (-35%) in 2026 weeks 4-9, 1-3 (-57%) live; only
  2025 paid (68-34, +17%). 2024 out of sample and the live weeks agree, the evidence rule's second road. No A or B
  pick moves (no A has ever leaned on a C sleeper; the drop comes after the grade). **The A-sleeper review (due since
  2026-11-27) read the same day: no change.** Neither road to an A (70%+ model chance, or under 50 expected
  opportunities) beats the other in every period, and A sleepers paid in all four (+16%, +18%, +23%, +3% a bet), as
  did B (+22%, +22%, +39%; -17% on 12 live). Revert: `c_under_off=False`. Read again at the season's end on the
  line log (the C sleepers can be rebuilt from it): restored if they paid in the live weeks by then.
- **R2. One bet per player, market and side; late and phantom picks void; a bet settles once.**
- **R3. The odds-credit budget:** the richest schedule the credits can pay for; the pull an hour before kickoff is
  the last thing to go. The Sunday 10 am look duplicates that pull since the clocks changed (the early games kick
  off at noon Edmonton now) and is the first to go.
- **R4. Frozen until 2026-12-08** (rule 6 above). Lifted once by the owner on 2026-11-09 for six named changes
  (changelog, 10 pm), before week 10 had a line. On 2026-11-10 the solo share was corrected as a defect (P6), on the
  owner's instruction to test on the season's past lines and correct what they show, again before week 10 had a
  line. Lifted again by the owner at noon on 2026-11-10 ("take creative liberty... do whatever you think is best")
  for H1 and S3, with two seasons of past lines behind them and week 10 still without a line. It stands again
  from there: the weights, the pick test, the caps and the grades do not move before 2026-12-08 unless a defect
  is found or a revert condition is met. Lifted once more by the owner on 2026-11-16, for the stake caps alone: he
  asked for them to be removed (S3). It is his rule to lift; nothing else moved. **Lifted by the owner on
  2026-11-30, after week 12** ("I personally think we have had enough data after this week... make changes where
  necessary to have a better hit rate"), eight days early: the review ran that night on three replayed seasons and
  weeks 10 to 12, and one change cleared the bar (H2). One change at a time still holds (rule 7); the shadow
  candidates keep R6's own test (two standard errors and three of four weeks), which none met.
- **R7. Changed 2026-11-09, 10 pm, at the owner's instruction** (they amend E2, E4 and E5 above; evidence in the
  changelog, all of it in-sample):
  - *E2:* the weight is 0.65 on solo lines and 0.35 on combined (assists 0.5); the cautious chance is half of it.
    Same revert test as E2, read on weeks 10 to 13; the flat 0.5 is in the shadow.
  - *E4/E5:* an A is a pick that is also a sleeper on the same side, checklist clear; locks are A picks, the
    model's own chance highest first. It stays only if A picks hit 60% or better over their first 30 and beat B and
    C; else back to the old rule (cautious edge 2%+ and a model chance of 70%+), which is counted beside it.
  - *Combined level:* combined projections of the week times actual over projected on the season's earlier lined
    games (shrunk n / (n + 100), clipped 0.9 to 1.1). Off if that ratio falls inside 0.99 to 1.01 over four weeks
    or the scoreboard's combined margin is worse with it. Solo has no level. Since 2026-11-10 the line log holds
    weeks 2 to 6 as well (replayed on their closing lines), so the level is read on the whole season: 1.008 for
    week 10, where weeks 7 to 9 alone gave about 1.03.
  - *Misfit:* one book alone on the player and market and a model chance of 93%+ is no pick.
  - *Role news:* a pull rebuilds the projections when a player expected at 30%+ of the snaps is newly out or
    newly cleared.
- **R5. The record and the scoreboard are split at the engine's first week** (`config.ENGINE_LIVE`: 2026 week 10).
  Weeks 7 to 9 chose the rules and test nothing. The conditions of E2, E4, E5, E6 and S1 are counted by the daily on
  the weeks since (`grade.engine_era`, the scoreboard's `since` and `watches`) and shown on the site ("Rules on
  trial") and in `data/weekly_five.md`. E2 and S1 are read after week 13, on weeks 10 to 13. Since 2026-11-09.
- **R6. Three candidates run in the shadow** (`config.SHADOW`, `evaluate._shadow`), scored on every closing line and
  never used for a pick. Since 2026-11-09, 10 pm (R7): the flat weight of 0.5 that the weight per market replaced;
  the combined gap centred on the week's own mean; the level for lined players on solo lines too. Until then: a
  weight per market (0.35 combined, 0.65 solo); the centred gap; a level for lined players. On weeks 7 to 9,
  where they were found (880 lines): +0.0012 (t +1.9), +0.0009 (t +7.7: the same small gain three weeks running)
  and +0.0012 (t +1.0) of log-loss against the engine. Adoption is decided after 2026-12-08, on the weeks from week
  10 on only: the gain over the engine positive by two standard errors with weeks as the unit, and positive in at
  least three of the four weeks. One at most is adopted at a time, and the rule it replaces then runs in the shadow
  against it. Four weeks make a t of 2 a weak bar (the 95% point at three degrees of freedom is 3.2), so an adopted
  candidate is provisional. Changing a number in `config.SHADOW` restarts that candidate's test.
- **O-link. The transfer link carries each open bet's projection** (index 19 of the short form, rounded to a tenth; ignored on restore). Since 2026-11-19 (changelog), so the owner's IPTV player and TV app pace a bet where My board does. Revert: links too long to share.

## Rejected experiments register

- **Rescuing the C band with a filter** (2026-12-30; the walk-forward's C picks of 2024, 2025, 2026 weeks 1-15, then
  week 16 live): a settled role (+6.6%, +11.5%, +9.8% a bet against -13.0%, +26.0%, -1.8% without; but 7-12 in week 16),
  the Slammer agreeing at 58%+ (+1.1%, +25.1%, +6.5% against -4.0%, +11.2%, +4.5%), combined and assists Unders only
  (+6.6%, +9.2%, +0.2% for combined; assists Unders 10, 32 and 38 bets). None held in every season and week 16 together;
  C was turned off instead (BB6). Re-open with a season of the band scored on the line log.
- **A parlay of near-sure legs** (2026-12-30, the Alt lines tab's first version; changelog of that evening): five Unders
  at grade 9.8+ won 17 of 18 and 15 of 16 test weeks, but each leg is worth -2000 to -5000 and a book sells it near
  there, so five together pay about +30% at best, and the record says nothing about the price. Replaced by tickets of
  value legs priced -150 to -700. Re-open only with a book that prices far Unders as if they were coin flips.

Everything measured or tested and not adopted, one line each, so nothing is repeated by accident. The round or entry
named in each line is in MODEL_LOG_ARCHIVE.md unless it is round 11 (below). Do not repeat one without new evidence
(new data, a new season, or the condition the line names). Figures from before 2026-11-09 are on the uncorrected
record where they concern picks.

- **The busy-game stress test as an A condition** (2026-12-22): among picks at 62%+, the chance of the side with the
  defence facing a busy game (plays at the plays model's miss above its forecast) did not sort winners: bands 55-58%,
  58-60%, 60-62%, 62-65%, 65%+ hit 67.5%, 65.8%, 61.2%, 58.2%, 70.1% (2024-25). Shown on the card, not a gate.
- **A higher chance bar as the A grade** (2026-12-22): Baseboard 66%+ with a settled role 66.1% / 69.6%; the
  chance alone at 70-75% 63.1% / 72.4% and at 75%+ 77.8% / 62.5% (2024-25 / 2026): no bar gives a steady 70%.
- **The average of the Baseboard's and the Slammer's chances** (2026-12-22): at 64%+ 68.5% / 66.9%, at 66%+
  70.1% / 63.8%; the two-gate A (BB2) was steadier.
- **The Slammer alone at 64%+** (2026-12-22, its own A): 63.5% / 65.4% on the same lines.
- **The Slammer trained on every defender-game rather than lined games** (2026-12-21): +7.4%, +17.9%, +7.0% at the
  stakes against +8.4%, +21.7%, +8.8%, and its A band only +3.2% in 2026. Kept only as the fallback for synthetic
  data.
- **A direct classifier of the Over from features and the line** (2026-12-21, the first walk-forward): -3.1%,
  +4.9%, +3.0% at the edge bar where the count model made +1.0%, +8.6%, +5.1%.
- **Picking by return at the price after calibration** (2026-12-21): it picks long prices, -2% to +3% in two of
  three seasons; ranking by win chance (the rule) made +4.5% to +19.8%.
- **A guard on picks far from the line** (2026-12-21, after Sam Williams Under 4.5 solo at an expected 1.2): picks
  2+ tackles from the line returned +21.8%, +2.8%, +21.4%; no guard, and one would choose by the book (rule 0).

### Projection: inputs and factors
- **Wind and temperature** (2026-10-26, round 1; 2026-10-30, round 4): wind 15+ mph DL +3%, CB flat; 40F or below DL +2%, CB -2%; no test gain. By position again: DL +1% in 2023-24 but +11% in 2025-26; the halves disagree.
- **Opponent run share as a per-position slope** (2026-10-26; round 1): per +10 points DL +8.5%, LB +6%, CB -4.8%, S -1.4%; no out-of-sample gain (+0.09% MAE). Round 2 then adopted a damped mix factor. Re-open if: another season of data.
- **Indoor games (CB and LB)** (2026-10-26; round 1): CB +3%, LB -4% fitted; test gain 0.06%, not worth a parameter. Round 4 adopted corners in domes x1.05 only.
- **Removing the spread tilt** (2026-10-26; round 1): the tilt slightly overshoots (underdog rows 0.98, favourites 1.005) but removing it costs 0.04% MAE. Left as is.
- **Game total and opponent implied points** (2026-10-26, round 1; 2026-10-31, round 5): the total shows nothing; total slope -0.006 per 10 points, held-out miss -0.009%; implied points +0.004 per 5 points, -0.027%.
- **Home/away, rematches, week of season** (2026-10-26, round 1; 2026-10-30, round 4): ratios 0.986-1.000 (division games included); nothing there. Home/away again in round 4: 1.007 vs 1.008.
- **Divisional games** (2026-10-26, round 1; 2026-11-01, round 5; 2026-11-09, football logic): actual over model 0.987 / 0.986 against 0.982 / 0.992 in the rest; LB -0.07 (se 0.10), corners -0.17 (se 0.08), about -4%. Nothing added.
- **Recency weighting** (2026-10-26; round 1): exponentially weighted average, half-life 3/5/8 games; -0.2% at 8, overlaps with the position shrinkage. Not adopted; candidate.
- **Opponent yards after catch** (2026-10-26; round 1): for DB tackles; nothing. Rejected.
- **Bigger role bump** (2026-10-26; round 1): flagged backups beat the model by 15-18% after the 10% bump (1,204 games), but raising it to 1.2-1.35 worsened out-of-sample MAE; kept at 1.10. Re-open if: 4 weeks with the snap trend live.
- **Opportunity-volume factor without a cap** (2026-10-26; round 1): the extreme adjustments were wrong (ratio 1.00 to 0.95 on the most-moved rows); capped at +/-10%.
- **Snap-trend exponent 0.45 on drops** (2026-10-26; round 1): rises want exponent 0.45, but 0.45 overcorrected drops; drops use a gentler 0.35.
- **Opponent starting QB or lead rusher out, as a factor** (2026-10-27; round 2): the fitted effect (-6 to -9% for LB/S/DL) pointed the other way on the test years. Shown on cards as context only.
- **FTN box counts** (2026-10-27; round 2): a defence's box-count tendency lifted corners (+8.5% per extra box defender fitted) and linebackers, but no out-of-sample gain in the joint fit. Not loaded.
- **Years of experience (rookies)** (2026-10-27; round 2): from weekly rosters; rookies run 3-8% under the model through week 10 and above it late; no out-of-sample gain.
- **Opponent offensive EPA and first downs** (2026-10-27; round 2): nothing beyond the volume factor already in the model.
- **Short weeks** (2026-10-27; round 2): 4 days' rest, own or opponent's; nothing.
- **Promotion on the depth chart as a factor** (2026-10-27; round 2): +2% only; kept as a tag (the same round's adopted list still names a promoted x1.02 factor).
- **Demotion at the full joint fit** (2026-10-27; round 2): the -20% joint fit overcorrected the test years (demoted players ran 17% under the model over 397 games, test years 7%); damped to x0.90.
- **Zone matchups** (2026-10-27; round 3): his tackle rate by run direction and pass depth times the opponent's zone mix; a 2% raw spread between fifths, but as a factor worse at half strength (+0.09%) and much worse at full (+1.03%).
- **Opponent tendencies and FTN charting** (2026-10-27, round 3; 2026-11-02, week 8 post-mortem): nine rates as per-position multipliers, not one moved test error by more than 0.04%; then 28 FTN tests, none consistent in both halves.
- **Own-team starters out, by position group** (2026-10-27; round 3): fitted +7% DL, +14% LB, +12% S, +14% CB, +8% CB when a safety is out, +6% LB when a corner is out; every one was worse on the test years (LB +0.39%).
- **Blitz rate** (2026-10-27; round 3): PFR def_times_blitzed, LB and S; heavy blitzers ran 2% under the model, light ones 2% over, but the fitted slope rounded to zero out of sample (-0.00%).
- **Did-not-practise status** (2026-10-27; round 3): nothing (550); questionable (6% under the model) and limited practice (4% under) were the parts adopted.
- **New-role multiplier** (2026-10-30; week 8 Thursday post-mortem, retired in round 4): projection x (last-game share / season share)^0.25; with the per-snap base in the blend it double-counted (new-role bias -0.44 with it, -0.02 without).
- **Tackles the opponent allows to the position group** (2026-10-30; round 4): +0.06% on the per-game model, then slightly worse on both halves once the per-snap base was in. Kept as a corrector feature only.
- **Opponent pace and forecasting plays faced** (2026-10-30, round 4; 2026-11-02, week 8 post-mortem): pace slope negative and tiny; with spread, no-huddle, plays per drive and pass rate the held-out residual was 7.65 to 7.77 against 7.66 without.
- **Opponent QB scramble rate** (2026-10-30; round 4): nothing for any position (within 0.03%).
- **Opponent sack rate allowed** (2026-10-30; round 4): for DL; buckets inconsistent in the middle, 0.02% gain. Not worth its code.
- **Refitting the role-shift factor sizes** (2026-10-30; round 4): on the new core the existing sizes are MAE-optimal; softer absence factors trade a few hundredths of bias for worse error. Unchanged.
- **Lineman pressure profile** (2026-10-31; round 5): two buckets (+6%, +3%) for low-pressure linemen; the backtest rejected it: miss 1.6217 without, 1.6260 with; DL bias -0.033 without, -0.122 with. Kept as a card tag only.
- **Playing surface** (2026-10-31; round 5): actual over model 0.997 / 1.004 on grass, 0.988 / 0.994 on turf. Nothing.
- **Opponent pass rate over expected** (2026-10-31; round 5): by position, held-out miss +0.045% (LB) to -0.013% (DL), biases unmoved.
- **Opponent shotgun rate** (2026-10-31; round 5): -0.011% to +0.014%. Nothing.
- **Opponent plays per drive, third-down rate, plays gaining 3 yards or fewer** (2026-10-31; round 5): -0.039% / -0.042% / -0.016%, biases unmoved; below the bar (about -0.1% or a bias it fixes).
- **Next Gen Stats for the opponent** (2026-10-31; round 5): rushing (yards over expected, efficiency) -0.009% to +0.002%; QB time to throw and completion over expected -0.029% to +0.016%, CB bias moved the wrong way.
- **Corner coverage quality** (2026-11-02; round 6): yards per target allowed under 6 ran 1.084 (2023-24) and 0.956 (2025-26) of the model; as slopes held-out error got worse (+0.13% yards per target, +0.32% rating allowed); no lift on our picks.
- **Steeper PFR target factor** (2026-11-02; round 6): targets per game is consistent at the extremes (3 or fewer 1.107 and 1.069; more than 7.5, 0.905 and 0.904), but a steeper refit gains 0.1% on corners only. Not adopted.
- **Opponent passing quality** (2026-11-02; round 6): EPA per dropback vs that season's league, LB and DL; level-matched miss improves only 0.06% in both halves (LB and DL 0.11%). Re-open if: the two-bucket form clears the 0.1% bar on a full 2026 season.
- **Rain and linebacker Overs** (2026-11-02; round 7): an LB Over at his season-average line hit 45.2% in rain against 45.6% dry (321 and 5,313 games). Re-open if: measured precipitation (mm) and a season of rain games with lines.
- **Wind 18 mph or more** (2026-11-02; round 7): 11 games; linemen ran over the model in both halves (1.119, 1.169); too few to act on. A candidate to watch.
- **Opponent completions by receiver position** (2026-11-03; round 9): his tackle rate per completion to a back, tight end and receiver times the opponent's mix; factor sd 0.009, level-matched miss 1.6185 to 1.6185 in every season at every power.
- **Remaining starters absorb an absent starter's tackles** (2026-11-09; changelog, football logic): LB +0.34 tackles (+5%, se 0.19, n=255), CB +0.19 (+4%), S -0.16, DL noise; the backup who takes the snaps takes the tackles.
- **Recent form (last three games)** (2026-11-09; changelog, football logic): veterans best weight 0.10, out-of-sample error unchanged; rookies weight 0.15, 2% lower error out of sample, but slightly worse in the 2026 corrector fold. Not added.
- **Press-man corner read** (2026-11-09; changelog, football logic): corners allowing under 2 completions a game run +0.67 tackles above their season average next game, 4+ a game -0.92, in all three seasons; the low average regresses up.
- **Football reads as corrector features** (2026-11-09; changelog, football logic): completions allowed, catch rate, rookie, last-three trend; 2025 fold MAE 1.5887 to 1.5883, 2026 fold 1.5769 to 1.5765. Re-open if: a new data source (e.g. charted press/man coverage).
- **Separate next-man-up bump for trades** (2026-11-09; changelog, trades): 28 mid-season moves of regulars since 2023; backups rose 6-14 points of snap share and 0.2-1.4 tackles; too few trades to size a separate bump, so ROLE_BUMP applies.
- **The game total and the opponent's implied points as corrector inputs** (2026-11-10; changelog): final projection, corrector retrained per fold. Regulars 2025-26 +0.0002 (t +0.3), all folds +0.0032 (t +1.4): no gain, worse in 2024. The spread and the opponent's volume already carry it. Re-open if: a play-count projection from another source.
- **A backup quarterback for the opponent** (2026-11-10; changelog): the opponent's starter is not the one who started most of its earlier games (21% of games). Regulars 2025-26 -0.0002 (t -0.3); on the games it touches -0.0065 (t -1.7, 1,247 rows). Raw: linebackers 3.9% over their projection against a backup, corners and safeties 1.5% under. The right direction, short of the bar (t -2 on the rows it moves). Re-open if: a full extra season, or as a factor by position.
- **Wind and cold as corrector inputs** (2026-11-10; changelog): regulars 2025-26 -0.0010 (t -1.7), 2026 alone -0.0029 (t -2.1), all folds +0.0007, and worse on the windy games themselves (+0.014, 346 rows). Raw, wind 15 mph+: linebackers +6%, corners -7% (about 100 rows each). The schedule feed has no forecast before the game, so it could not run live anyway. Re-open if: a forecast feed, with a season more of windy games.
- **Recent form (last three games against the season average) as a corrector input** (2026-11-10; validation pass): regulars 2025-26 +0.0005 (t +0.5), all folds -0.0013 (t -0.7). Over 2024 and 2025 the final projection is level on hot players (actual over projected 0.99 to 1.01); only 2026 shows them 5 to 7% over, as it shows cold players 5% over: that is the season's level, not a lag. The books' lag on hot players (tools/holes.py) is theirs, not the model's.
- **Rotowire's weekly projection as a corrector input or a blend** (2026-11-10; validation pass): through Sleeper's public feed, 2024 to 2026, 5,575 regular games. Its deviance is 1.81 level-matched against 1.31 for the final projection (t +10.8), it runs 16 to 22% under the box score, and any blend is worse. As a corrector input: regulars 2025-26 -0.0026 (t -1.5), everyone -0.0061 (t -4.0): it helps on the players no book prices. Past weeks are served as they stood at the week's end, so even that may flatter it. Re-open if: its number captured at each pull for a season.
- **Stadium stat crews, again** (2026-11-10; validation pass): a stadium's lean toward solo or assisted credit carried from 2023 to 2024 (correlation 0.46) and 2024 to 2025 (0.31), and is gone in 2026: 2025 to 2026 -0.02, the first half of 2026 against the second 0.04. Nothing to price this season.

### Projection: structure and shrinkage
- **Per-snap rate as the whole base** (2026-10-26, round 1; 2026-10-30, round 4): rate per snap x expected snaps alone was worse (+1.7% MAE); with no per-game blend 1.7306 train / 1.7258 test. Adopted only as 40% of a blend in round 4.
- **Run/pass split model as a replacement** (2026-10-27; round 2): tackle credits on run and pass plays times the opponent's mix; the split model alone was 6.5% worse than the full model, so it is a damped correction only.
- **Play-by-play solo share** (2026-10-27; round 3): his own run/pass solo shares weighted by the expected mix; MAE 1.1406 vs 1.1276 for the current solo share, a 50/50 blend still worse (1.1327). Kept the current solo method.
- **Corrector weight above 0.6** (2026-10-27, round 3; 2026-10-30, audit; 2026-11-09, round 11): 0.7 marginally better in sample; in round 11 the best weight by fold was 0.5, 0.9, 1.0 for every defender but 0.4, 0.6, 0.7 for regulars, and 0.8 was no better than 0.6 for them (-0.0085 vs -0.0089) and worse on the 2024 fold (+0.024, t +2.3). Re-open if: a full 2026 fold where regulars prefer 0.8.
- **Per-snap rate at the last-game share for every jump** (2026-10-30; round 4): bias -1.0 to -1.2 (over-projection); most one-game spikes regress, so the rule is conditional on a vacancy or a listing.
- **Vacancy rule at full weight** (2026-10-30; round 4): at full weight the rule overshoots (-0.46); at half weight +0.05 to +0.11 with the lowest error of the three.
- **Per-snap definition of the outlier fade** (2026-10-30; round 4): a big game only if his per-snap rate was 1.5x his norm; identical results to the raw-count definition (0.981 vs 0.979), so the simpler one stays.
- **Separate OLB position group** (2026-10-30; audit): nflverse labels 1,226 of 1,316 linebacker rows "LB" in 2026; the few OLB rows have a DL-like rate (0.079 per snap vs 0.123). Too few to split.
- **Other solo drift windows** (2026-10-31, changelog; 2026-11-04, round 10): 1-4 weeks tested, no difference; three weeks has the lowest error (rmse 0.0363 against 0.0391 season-to-date, 0.0388 two weeks, 0.0410 last week). Stays 3.
- **Team tackle budget** (2026-11-03; round 9): scale a defence's projections to plays faced x 1.28 tackles per play; raw miss 1.6216 to 1.6089 but level-matched only 1.6185 to 1.6178, and 1.6194 with players expected to play. Removed the same evening.
- **Dropping the league solo drift** (2026-11-08; changelog, deep review): tested as the cause of week 9; drift was 0.973 that week, and without it the solo projection still ran 0.31 low (0.39 with it). Not the culprit; kept.
- **Training the solo series on the official count** (2026-11-09; changelog, two solo counts): solo + tackle with assist lifted every solo projection about 7% (Turner 1.79 to 2.06), far more than this season's 2.4%. Corrected within the hour.
- **In-season level by snap-share class** (2026-11-09; round 11): actual over projected for the season's earlier weeks per share class, shrunk over 300 to 10,000 tackles; the bias of the 60%+ class falls (2025: -0.095 to -0.005; 2026 at 80%+: +0.131 to +0.082) but its deviance does not (+0.0004, t +0.3). Candidate for the shadow test.
- **A level correction for next-man-up backups** (2026-11-09; round 11): the final projection runs 12% low on them out of sample, but a ratio fitted on earlier folds (1.13, 1.08) over-corrects the next: deviance +0.010 (t +0.3), bias +0.18 to -0.20. A guard instead (decision E7).
- **A bigger next-man-up bump (1.20)** (2026-11-09; round 11): bias on those rows +0.25 to +0.22, but deviance worse for everyone (-0.0121 against -0.0135) and for the 60%+ class.
- **The vacancy rule at half or quarter weight on the final projection** (2026-11-09; round 11): with it the final number over-projects its rows (-0.28 at 0.5, -0.11 at 0.25, +0.15 without); with against without +0.038 (t +0.6) on 213 rows. Out.
- **A minimal factor set** (2026-11-09; round 11): also dropping volume, spread tilt, indoors and depth chart loses the gain for the 60%+ class (+0.0000 against -0.0033); feeding the corrector the season rate alone is worse again (+0.0032).
- **Opponent and game effects on the solo share** (2026-11-10; hour's search): added to the recalibrated share one at a time, regulars 2024-26: the opponent's solo share allowed -0.0021 (t -0.9; the raw gradient is 0.538 to 0.574 across fifths and grows each season, so re-open with a season more), the defence's own lean, run share faced, spread, home, implied points, indoors, week, snaps: none at t -2.
- **An in-season level by position** (2026-11-10; hour's search): the season's actual over projected so far, shrunk over 300 to 2,000 tackles: +0.0029 to +0.0008 (worse) over 2024-26, better only in 2026 (-0.003), where linebackers run 5% over. A season's level by position is noise in a normal year.
- **The league's recent tackle volume as a level** (2026-11-10; hour's search): volume rose from 63.9 a team-game in 2023 to 66.2 in 2026, but the last three weeks' volume says nothing about next week's level (correlation 0.04 over 47 weeks).
- **Correcting the snap forecast's biases** (2026-11-10; hour's search): non-starters on the depth chart expected at 50%+ play 5 points less than forecast, demoted players 9, after a bye 2, heavy favourites 2. Removing the bias (walk-forward) leaves the tackle projection no better (+0.0010, t +1.0): the corrector already knows.
- **The corrector's weight, or the games of prior, by position** (2026-11-10; hour's search): 0.6 is the best weight for linebackers in every season and inside noise for the rest (corners at 0.45: -0.0038, t -1.8); more prior for safeties, corners or linebackers: nothing at t -2 on its own position.

### Spread and distribution
- **Player-level dispersion** (2026-10-26; round 1): per-player variance shrunk to the position value had worse likelihood than the position value at every shrinkage tried. Phi stays by position.
- **A free Under from skew, by position** (2026-10-31; "Why the CB Unders hit"): 45% of games land below the player's own average at every position; a half-point line at the average goes under 48% of the time for CB, DL, LB and S alike.
- **Wider spread for divisional games** (2026-11-01; round 5): about 5% more spread (residual var/mean 1.41 vs 1.34; miss 1.64 vs 1.62); too small for a parameter.
- **Plays-faced mixture for the count shape** (2026-11-03; round 9): the single negative binomial is already calibrated (5.1% below its 5th percentile, 4.8% above its 95th) and the mixture changes nothing (4.9%/4.8%, Brier 0.2413 in both).
- **Snap-share variance in the dispersion** (2026-11-03; round 9): fitted slope 0.01, -0.04, 0.06 and -0.01: nothing; tails two-bin 5.4%/5.4%, four share buckets 5.0%/5.4%, continuous form 4.9%/5.4%. The two-bin split stays.
- **Narrower count spread for starters** (2026-11-09; changelog, audit round): Brier 0.23786 (current) vs 0.23837 (starters, noise-corrected) vs 0.23794 (starters, raw); 2026 real combined lines 0.25079 vs 0.25046 vs 0.25052. Kept.
- **Variance = mean + a x mean^2** (2026-11-09; open issues A7): the current form (variance = spread x mean) scores slightly better out of sample than this one.
- **A wider spread for thin histories** (2026-11-09; round 11): best-fit spread around the final projection by prior games 1.28 (2 games), 1.27 (3-4), 1.26 (5-7), 1.25 (8+): nothing to allow for.

### Pricing, calibration and pick rules
- **Overs, any market, to recover the early edge** (2026-12-07, owner: "I'm fine to bet wherever you think there is
  an edge ... solo overs or combined overs"). Every closing line of the replays of 2024, 2025, 2026 weeks 4-9 and the
  live weeks 10-13, one unit at the best two-way price, pushes out; return a bet by period. The edge itself, for
  reference: solo Unders on a flagged line (58%+), no model, +5.6 / +14.9 / +16.6 / +1.5% (58 / 63 / 66 / 59%;
  live by week 62, 68, 61 and 37% in week 13, when the unflagged Unders also hit 42%: the board's level, not the
  flag fading). Every Over idea fails in one period or more: combined Overs on a flagged line -11 / -19 / -7 / -5%;
  solo Overs at a book share of 50% or less -1 / -7 / -7 / +2%; combined Unders at 50% or less -14 / -2 / +4 / +1%;
  the engine's solo Overs (cautious edge 0+) -17 / +16 / 0 / -15%, its combined Overs -1 / -2 / -48% (8) / none; the
  model alone at 60%+ on solo Overs -5 / -4 / -8 / -11%, on combined Overs +3 / +15 / -3 / -5%; every solo, combined
  and assists Over loses in all four. **The engine's assists Overs** are the exception that is not one: -12.6% (33)
  in 2024, +27.3% (87), +23.1% (37), +39.1% (17 live). 2024 is the season the assists projection ran 13% low (open
  issue 21); a level for lined players on assists, tested on all three seasons, is the candidate that could make
  2024 comparable. Not adopted; they stay leans.
- **The solo weight toward the book after week 13** (2026-12-07, owner: "let's update the model, this week sucked";
  E2's read). On every closing solo line, book log-loss minus the engine's at solo weights 0.65 / 0.5 / 0.35 / 0.25,
  clustered by week: 2024 +0.0074 / +0.0073 / +0.0063 / +0.0050; 2025 +0.0217 / +0.0190 / +0.0150 / +0.0115; 2026
  weeks 4-9 +0.0074 / +0.0068 / +0.0056 / +0.0043; **live weeks 10-13 -0.0062 (t -6.8) / -0.0032 / -0.0011 / -0.0002**,
  negative in each of the four weeks at 0.65. On the solo market alone E2's condition is met (negative by over twice
  its give or take); pooled, as E2 is written, it is not (-0.0009, give or take 0.0019). The picks decide: replayed at
  solo 0.35, A and B together went 35-10 (+10.5u) in 2024, 110-50 (+30.9u) in 2025, 11-8 (+2.5u) in 2026 weeks 4-9 and
  8-6 (+1.0u) in weeks 10-13, against 180-96 (+32.0u), 256-120 (+63.8u), 68-30 (+18.8u) and 36-23 (+2.9u) at 0.65:
  most picks gone, the hit rate up in 2024 only, units down in all four. Not changed. The solo forecast on the whole
  board has slipped live while the flagged lines the picks come from still pay; open issue 1 carries it. Weeks 10-12
  went Under on solo lines (Over 48%, 45%, 46%) with the model's mean near the line, so the slip is in which players
  it disagrees on, not its level; week 13 ran Over (60%).
- **Sleepers and A/B picks as one staked list** (2026-12-05, owner: "amalgamate sleepers and A&B graded pics"; the
  replays rewritten that afternoon and weeks 10 to 12). The sleepers that are not already A or B picks (grade A or B,
  solo Unders), at one unit: 31-17 (+12% a bet) in 2024, 36-26 (-0.1%) in 2025, 27-8 (+23%) in 2026 weeks 4-9,
  8-8 (-15.5%) live. Added to A and B at half a unit, the list wins more bets but its hit rate falls in 2025 (68.1% to
  66.7%) and live (66.0% to 62.3%), and units fall in both (+63.8 to +63.7; +5.7 to +4.5). Split by the book's solo
  share: flagged lines -1% (2025) and -17% (live), unflagged +3% and -15%; neither holds in every period. Not
  merged: the A grade already takes the sleepers worth staking (a sleeper on a flagged line the engine also prices as
  a pick); the rest stay on the sleepers' list, unstaked.
- **Twelve filters on the A and B picks for a higher hit rate** (2026-12-01, owner: "How can we improve hit rate on A
  and B"; 753 A and B picks of the three replays, 2024 with its assists lines, and the 53 live ones of weeks 10 to
  12; each split fixed before looking). Only two raised the hit rate in all four periods. **Expected snaps under 95%:**
  68.1 / 68.8 / 71.7 / 71.1% kept against 65.0 / 68.0 / 68.4 / 66.0% for all, but the picks it drops still paid in
  every replayed season (+8%, +25%, +12% a bet; only live -32% on 8), so units at the stakes fall in all three
  (2024 +31.1 to +27.1, 2025 +63.4 to +34.8, 2026 weeks 4-9 +17.6 to +14.3); at 93% and 97% the same. Hit rate is
  bought with money: not a rule. The 97%-plus band is the weakest in every period (50 / 66 / 62 / 60%), as open issue
  24(b) said, but dropping it alone loses units in 2025 and 2026. On legs a tackle up (the owner's parlays) the split
  does nothing in the replays (82.7 / 80.7 / 83.3% against 80.2 / 83.0 / 81.6%). **Under the line in two of his
  last three games:** +2 to +6 points, too small to matter. Failed in one period or more: opponent volume under 50,
  the line a tackle above the model's mean (3 of 4; 9 and 6 picks in 2026), the book's solo share at 62%+, the
  book's share 8 points above his own, linebackers, safeties and corners, lines of 3.5 or lower, the model's own
  chance 70%+, prices of -140 or longer, a cautious edge of 3%+, a lock score of 70+. With twelve splits about one
  passes all four by chance. The hit-rate lever that holds is the line itself: the same A and B Unders a tackle up
  hit 82% (changelog 2026-12-01, alternate lines).
- **The flag at over 60% in place of 58%** (2026-11-10, owner's question; three seasons of closing lines, one unit on every solo Under, no model): strictly over 60%, 1,554-1,043 (59.8%, +7.9% a bet); at 58% or more, 1,939-1,272 (60.4%, +9.8%). What the stricter cut drops is almost entirely the lines at exactly 60% (a solo line of 4.5 against a combined line of 7.5: 585 of 614), and those were the best of the lot: 385-229 (62.7%, +18.1%), and 125-56 where the engine also picked the Under. "60% and up" is the flag as it stands, to within 29 lines. Left at 58%.
- **Combined weight 0.5 in place of 0.35, by replay** (2026-11-10, noon; 21 weeks): 289 more picks (14 a week), nearly all combined Unders, 158-131 between them: +4.0 units on 71 more staked (+5.6% against +23.4% for the rest), and 36-46 on the 2026 weeks. More to bet for less a unit. The scoreboard's small gain (+0.0018, t +2.3) does not turn into picks worth taking.
- **A wider A** (2026-11-10, noon): every flagged solo Under with a clear checklist as an A: 229-97 (70%) on 15 a week, against 106-35 (75%) on 7 with the sleeper margin as well. The sleeper margin separates within the flag (73% against 65%), so it stays in the A.
- **Part-time players' solo Unders and Rotowire's confirmation** (2026-11-10 candidates; rejected 11:40 am on the 2025 season): under 85% of the snaps 188-142 (57%) against 59% for the rest of the solo board; the share-gap or part-time lines with Rotowire's solo number well under the line 123-73 (63%) against 421-283 (60%) without. Off the card; `tools/holes.py` still scores them.
- **A different weight on the model** (2026-11-10, 11:40 am; 25 weeks of two seasons): nothing clears t 2 leaving one week out (open issue 22). Solo 0.65 confirmed.
- **The hot player's combined Over** (2026-11-10, 8:30 am candidate; rejected 11 am): last three games half a tackle over his season average. 75-47 on weeks 7 to 9 where it was found, 36-45 (-13% a bet) on weeks 1 to 6. Off the card; still scored by `tools/holes.py`.
- **The book-share correction inside the engine** (2026-11-10, 11 am): the fair chance of a solo Under moved up when the book's solo line is 58%+ of its combined line. Fitted on weeks 7 to 9 and scored on weeks 2 to 6: -0.0090 (the shift is three times too large); leave one week out +0.0028 (t +0.7), worse in weeks 2, 4 and 5; a fixed small shift (0.15 to 0.2) +0.0015 to +0.0019 (t 2) on all weeks but +0.0005 (t 0.6) on weeks 2 to 6. The signal is real as a bet (issue 15) and too uneven week to week to be a probability. Re-open with weeks 10 to 13.
- **The solo-share gap as its own signal** (2026-11-10, 11 am): once the book's share is known the player's own share adds nothing: gap of -0.04 or lower without a book share of 58%: 44-42 on weeks 1 to 6; a book share of 58% without the gap: 41-26.
- **A level by position for lined players, solo or combined** (2026-11-10, 11 am): walk-forward on weeks 3 to 9, solo +0.0003 (t +0.1), combined -0.0037 (t -1.4, all of it weeks 8 and 9). Corners' solo ran 21% under the model on weeks 7 to 9 and 1% under on weeks 2 to 6.
- **Pricing from the model's number alone** (2026-10-26; week 7 post-mortem): claimed 62%, hit 53%; old rules on week 7 closing lines 59-57, -3.1 units against 50-41, +11.8 with the blend (partly in-sample). Re-open if: over 4+ weeks the pure model beats the blend.
- **Shrinking the probability toward the market on top of the blend** (2026-10-26; backlog): by 0.25-0.5; fewer picks and worse results on week 7 at every bar. The blend alone did the work (PROB_SHRINK left off). Superseded, not contradicted: that was week 7 picks on the raw-line blend; the engine of 2026-11-09 anchors on the fair price and was chosen on every closing line of three weeks.
- **Consistency as a filter** (2026-10-26, backlog; 2026-11-09, open issues A9): cleared the line in 67%+ of games: no lift on week 7; on 778 lines "cleared this line in his games" adds nothing (-0.21, t = -0.5).
- **Snap-share change, games of history and blowouts as miss explanations** (2026-10-26; week 7 post-mortem, backlog): snap-share changes were the same for winners and losers; small effects, inconsistent sign. None.
- **Market agreement in the lock score** (2026-10-26; changelog): the 40% component was removed on the owner's principle, though week 7 picks the book also favoured hit 60% and picks against it 45%.
- **Locks below the A bar** (2026-10-26 and 2026-11-02; changelog): on a two-player board the top three were C grades flagged as locks (floor 55 added); later locks at 55-72 went 2-1 against 5-1 at 72+ (floor now 72; uncorrected record, A10).
- **Outlier fade on new-role players** (2026-10-30; week 8 Thursday post-mortem): on new-role players actual was under the model only 45% (56% for settled players) and 18% over it on average; the fade now fires only in a settled role.
- **Over fade after a low game** (2026-10-30; week 8 Thursday post-mortem): after a low game actual ran 4.5% under the model for settled players, 18% under after fewer snaps, 13% under after an absence. Signal removed.
- **Line weight 0.3 or 0.4 in the pricing blend** (2026-10-30; audit): log-loss 0.6835 at 0.4 and 0.6844 at 0.3 against 0.6827 at 0.6 and 0.7 (0.6830 at 0.5); round 9 later estimated the weight per market (0.49). (Moot since 2026-11-09: the raw-line blend, its level corrections and the segment correction were retired.)
- **Overs as locks or parlay legs** (2026-10-30; risk pass): live Over picks 28-40 (41%); where the model sat above the market overs hit 32-46% (uncorrected record, A10). Removed. Re-open if: forty further Over picks at 55%+.
- **Spreading locks across games** (2026-10-30; risk pass): same-game residual correlation is +0.02 for teammates, so five Unders from one game are not materially correlated. Accepted as is.
- **Upward adjustments as the cause of Over misses** (2026-10-31; "Why the Overs miss"): ruled out; when the model projects 25%+ above his average he delivers 4-6% more than projected; over chances near the projection are honest (0.438 vs 0.456 observed).
- **Solo Unders as a blind rule** (2026-10-31; "Is the solo Under our play?", "Luck or skill"): our solo-Under picks hit 66%, every solo Under blind 67%; in week 7 they hit 64% because 67% of solo lines went under. Withdrawn as a finding.
- **Lower pick bar for signal-backed picks** (2026-11-02; week 8 post-mortem): SIGNAL_BAR 0.04 went back to 0.06; the 12 picks taken at 4-6% return went 3-9 (-6.5 u) (uncorrected record, A10). (The bars were replaced by the cautious edge on 2026-11-09; signals no longer touch a pick.)
- **One fitted calibration map** (2026-11-03; round 9): logistic map, fit on week 7 and scored on week 8: Brier 0.2433 (per market 0.2391) against 0.2299 for the layered claim; slope swung from 0.51 to 1.14 between fits. Re-open if: 600 picks.
- **Least-squares line weight** (2026-11-03; round 9): one weight for every market from a least-squares fit on week 7; unstable (the line's coefficient was 0.69 on week 7 and 0.08 on week 8). The inverse-variance weight replaced it. (Moot since 2026-11-09: the raw-line blend, its level corrections and the segment correction were retired.)
- **Middles and a slow or soft book** (2026-11-04, round 10; 2026-11-09, audit round): 25 middles in two weeks: 15 combined (hit both sides 0%, -0.31 units per middle), 10 solo (40%, +0.18); theScore Bet picks 75-76 vs DraftKings 140-116, inside the noise.
- **Regime-robust solo price** (2026-11-08; changelog, deep review): better Brier in all three weeks (0.2337 vs 0.2347, 0.2296 vs 0.2323, 0.2452 vs 0.2485) but as an A gate 11-8 against 15-8. Re-open if: tested as the solo pricer on out-of-sample lines (A12).
- **Level corrections only where every week agrees in sign** (2026-11-08; changelog, deep review): walk-forward solo Brier 0.2276 to 0.2322 (worse) in week 8, 0.2598 to 0.2571 in week 9; combined slightly worse both weeks. Kept as is. (Moot since 2026-11-09: the raw-line blend, its level corrections and the segment correction were retired.)
- **Segment correction as a gate** (2026-11-08; changelog, deep review): solo Unders that cleared the bars only because of it went 33-36 against 55-46 for the rest; suggestive, not decisive. Re-read due at the week 10 post-mortem. (Moot since 2026-11-09: the raw-line blend, its level corrections and the segment correction were retired.)
- **Pricer +EV filter on combined-Over sleepers** (2026-11-08; changelog, deep review): inside the combined band the Overs the pricer also called +EV went 7-10, the whole band 35-21. No price filter.
- **Wider sleeper bands** (2026-11-09; changelog, sleepers): combined Overs 1.0-1.5 over the line went 9-11 (whole board 47% of 19); solo Unders more than a tackle from his season median went 17-16 against 44-9 within. Cut.
- **Sleeper-grade features** (2026-11-09; changelog, sleepers): consistency (non-monotonic; 0.7-0.9 Unders hit 59% vs 81% below 0.7), spread, stat crew, opponent tackles allowed, snap trend, position: all mixed across weeks. Not adopted.
- **Season-median history check on ordinary picks** (2026-11-09; changelog, sleepers): it does not separate our ordinary picks (A 75% within a tackle vs 78% beyond), so it is a sleeper rule only.
- **Level corrections by position** (2026-11-09; changelog, audit round): walk-forward combined Brier flat to worse (0.2432 to 0.2439, 0.2510 to 0.2510), solo worse in week 8 (0.2276 to 0.2299), better in week 9 (0.2598 to 0.2534). Kept market-wide. (Moot since 2026-11-09: the raw-line blend, its level corrections and the segment correction were retired.)
- **Re-scaling claims that run 5 points high** (2026-11-09; changelog, audit round): claimed 59.0%, hit 53.8%, se 3.2; the solo-share regime, not a slope; claims of 67%+ hit 15 of 16. No re-scaling. (Moot since 2026-11-09: the raw-line blend, its level corrections and the segment correction were retired.)
- **Re-ordering B and C grades** (2026-11-09; changelog, audit round): replay of weeks 7-9: B 53% (+1%/bet), C 59% (+24%/bet); the hit-rate gap is inside the noise (se ~7 points), the return gap is price. Grades were redefined on 2026-11-09; the order is re-read at 30 graded A picks.
- **Further rules for Over picks** (2026-11-09; changelog, audit round): 7-12 solo, 14-17 combined, mostly week 7; already rare (3 in the replay of weeks 7-9); the solo model's 60%+ Over probabilities hit 6 of 21. Left as is.
- **A ceiling on large disagreements** (2026-11-09; round 11): the gap squashed at 0.5 to 1.5 log-odds scored worse than the plain form at every ceiling (0.6841 to 0.6855 against 0.6823). The weight of 0.5 already discounts big gaps.
- **A weight per market, or fitted on the other weeks** (2026-11-09; round 11): combined prefers about 0.35, solo 0.65 to 0.8, but the fits are 0.48 (se 0.27) and 0.57 (se 0.28); the weight fitted on two weeks and scored on the third (0.72, 0.43, 0.47) scored 0.6832 against 0.6823 fixed. Shadow candidate.
- **A separate weight for Over and Under disagreements** (2026-11-09; round 11): +0.18 (se 0.62) where the model is above the book, +0.63 (se 0.27) below; fixed pairs (0.25/0.5, 0/0.5) score 0.6818-0.6819 against 0.6823: no difference.
- **Mean blend with the book's implied mean** (2026-11-09; round 11): 0.6830 against 0.6823 for the log-odds form; same idea, more machinery. Not used.
- **Centring the model's gap on the book's level** (2026-11-09; round 11): the model sits below the book in both markets every week (gap -0.19 combined, -0.21 solo); centring on other weeks scores 0.6857, on earlier weeks 0.6821, on the same slate 0.6838, against 0.6823: helps combined, costs solo, a wash. Shadow candidate.
- **The win chance in the grade** (2026-11-09; round 11): A at a win chance of 60%+ went 15-6 on the closing lines, but a pick can then move from B to A because the book agrees more (model 68%: B at a fair 50%, A at 53%). Breaks rule 0; the model's own chance is used instead (13-6).
- **Ranking by the cautious edge or by Kelly** (2026-11-09; round 11): thirds of the picks by cautious edge hit 66%, 51%, 63%; by cautious Kelly 66%, 54%, 61%; by the model's own chance 53%, 54%, 74%. The lock score is the model's own chance.
- **Books on different lines** (2026-11-10; changelog): 82 of 914 closing player-markets had books a tackle apart. The Under at the higher line 27-20 but -5.1% a bet (it costs about -155); the Over at the lower line 45-37, -7.6%; both sides as a middle -0.20 on 2 units (both won 4 of 47). The half tackle is priced in. No signal, no rule.
- **A price better than the other books' fair chance on the same line** (2026-11-10; changelog): of 2,356 sides not one cleared the other books' no-vig chance; the best 37 (within 3%) went 15-22. Line shopping saves vig; it is not an edge by itself.
- **A stale line after another book moved** (2026-11-10; changelog): between pulls, one book moved 4+ points and another did not: 13 chances in three weeks, 4-9. Pulls are hours apart, so most moves are seen at every book at once. Re-open if: pulls minutes apart around news (credits).

- **The owner's review of 2026-11-30: candidates not adopted** (three replayed seasons, 2024 out of sample, and weeks 10 to 12; one bet per player, line and side at the best price; return a bet in 2024 / 2025 / 2026 weeks 4-9 / live). (b) *A and B as one grade:* A beat B in every period (70.6/74.0/80.6/76.9% against 64.9/66.3/62.2/66.7%; +24.7/+30.9/+34.8/+30.7% against +20.8/+24.6/+18.7/+23.2%). Kept apart. (c) *The model's own chance capped at 75% among A and B:* the picks above it +10.7/+33.6/-22.1/-6.2%: no consistent sign. (d) *Role-flag picks (new role, next man up, reduced role) out of A and B:* 2024 the opposite of 2025. (e) *A price ceiling on A and B:* every price bucket positive in every period. (f) *The flag at 55-57% instead of 58%:* mixed. (g) *Overs as leans:* already so (every Over is a C and a lean since 2026-11-24). Unflagged solo Unders back as picks: +19.4/+21.6/-6.8/-0.3%, losing on the 2026 weeks and live; they stay leans. (h) *The flat weight of 0.5 (shadow):* +0.0004 of log-loss over the engine since week 10 (give or take 0.0002; t +1.8) on three weeks, short of R6's two standard errors and three of four weeks; still in the shadow. Re-open each with week 13 on, or a new season.
- **Assists Unders as a staked grade** (2026-11-30, the same review): +20.1% on 169 (2025), +34.2% on 55 (2026 weeks 4-9), +12.1% on 39 live, but no 2024 (no past assists lines: the plan has no historical access), so not three seasons; left to open issue 21's decision after week 13 with this beside it.

### Stakes and parlays
- **5 units on one high-conviction pick** (2026-11-02; round 6): Williams solo Under 3.5 at -155: quarter-Kelly 3% at a 65.5% claim, but without the +8 point segment correction the claim is 57.5%, below the 60.8% break-even. Stake follows the grade.
- **Solo-tackle legs in the recommended parlay** (2026-11-02; changelog): books refuse solo legs in a same-game parlay, so legs are combined only, though solo Unders went 65-38 in week 8 against 25-27 combined.
- **Grade-ladder, flat and uncapped Kelly stakes** (2026-11-03; round 9): at 136.5 units staked the ladder made +18.1, flat +10.8, quarter Kelly +15.9, against +21.2 with the game cap (uncorrected record, A10). Re-open if: Kelly trails the ladder over the next 300 picks.

### Other markets and data sources
- **Alternate tackle lines** (2026-11-10; week 9 of 2026 at DraftKings, 2,219 prices): Over-only ladders, so the flagged solo Under cannot be bet on them; every Over returned -5.7% (combined) and -13.8% (solo). Re-open only if a book posts two-way alternates.
- **ESPN QBR** (2026-10-31; round 5): no loader in nflreadpy; not reachable as a table. Skipped.
- **Special-teams tackles** (2026-10-31; round 5): the player stats have no separate column and the books settle on the same box-score total, so there is nothing to separate.
- **PrizePicks and Underdog projection APIs** (2026-10-31; round 5): refused to scripts (HTTP 403 and HTTP 426); their lines cannot be read, so no pick-'em cross-check.
- **Other prop markets from this data** (2026-11-03; round 8): yards, pass attempts, completions, carries, interceptions, kicking, touchdowns; volume and yardage stats add only +1 to +3 points on disagreement. Not worth pursuing; no lines were pulled.
- **Past lines for an assists replay** (2026-11-03; changelog, assists): The Odds API historical endpoint answered 401 on the first game; the key's plan has no historical access, nothing charged. Re-open if: the plan is upgraded.

### Operations
- **Pull slots matched to the cron minute** (2026-10-27; changelog): the 14-minute match window missed the Monday 5:30 pm pull (GitHub ran the job at 5:03 and 5:54); a slot is now served once by the first run after its time.
- **Hourly pull windows and Friday pulls** (2026-10-31, changelog; trimmed 2026-11-03): week 8 cost 162 credits at two markets, about 240 a week at three, against 500 a month; Friday pulls found nothing in week 8. Re-open if: the key is upgraded.
- **Earlier pulls to catch the first line** (2026-11-04, round 10; 2026-11-09, audit round): solo open vs close error 3.69 vs 3.61 and 3.76 vs 3.83; only 11-13% of lines ever move; by hours to kickoff no pattern (0-2 h 68%, 2-6 h 48%, 6-14 h 48%, 14-24 h 55%).
- **GitHub crons starting each job** (2026-11-05; changelog): the scheduler started the pull job four times overnight instead of every fifteen minutes and ran the daily hours late; the ticker replaced them as the only scheduled workflow.
- **theScore Bet slip links** (2026-11-08; changelog): the lines come from the US feed (the espnbet key) and its links cannot open in the Alberta app; the site no longer shows them.
- **Straight-line live pace on My board** (2026-11-08; changelog): predicting the rest of the game after the first quarter: error 14.0 the old way against 4.3; prior weights 0.5 game 5.2, 1 game 4.6, 2 games 4.4, 4 games 4.30 (kept).

## Open issues

What is not settled, most consequential first. The register of the 2026-11-09 review (items A1 to D3) is in the
archive with its evidence; the rebuild closed A1, A2, A3, A4, A6, A7, A9, A10, C6, C8 and D1 to D3, and partly A11
and C9. What remains, and what the rebuild itself turned up:

1. **An edge is shown on two seasons of closing lines; grades and stakes are half shown.** Fetched on 2026-11-10,
   after every pricing rule was chosen on weeks 7 to 9 of 2026 (changelog, 11 am and 11:40 am). The engine against
   the book's fair closing price: 2025, 3,843 lines, +0.0143 of log-loss (t +5.5), better in 16 of 17 weeks, in solo
   (+0.0219), combined (+0.0114) and assists (+0.0098); 2026 weeks 2 to 6, +0.0075 (t +1.7); weeks 2 to 9, +0.0081
   (t +2.7; +0.0068 once the lines that are not the player's are left out, changelog 2026-11-16, 12:30 pm). The picks, replayed under the current rules: 2025 weeks 4 to 18, 726-422 (63%), +260.9 units at 1 a
   bet, +132.4 on 553 staked; 2026 weeks 4 to 9, 219-166, +44.0 and +10.7 on 166. A flat profit in 20 of the 21
   weeks; at DraftKings' prices alone 595-369. A picks 134-53 (72%) against B 433-283 and C 378-252 (60% each): A is
   above the rest, B is not above C. Stakes returned what flat bets did (+19.9% against +20%): they add nothing yet.
   What tempers it: 2025 was a soft year (every solo Under at the best closing price won 58% and returned +10.8%,
   every combined Under 55%), the 2026 weeks are thinner (54% on weeks 4 to 6), the replays read one snapshot an
   hour before kickoff with the final injury report, the projection's constants were tuned with 2025 in the data,
   and the best price is taken across three books of which Alberta has one or two. Weeks 10 to 13 are still the
   live test, and the record as bet before the engine is still 200-183.
   Live so far (week 10, closed 2026-11-17): the engine worse than the book by 0.0018 on 380 lines (solo -0.0060,
   combined +0.0002, assists +0.0003), picks 52-46 (+3.12 on 34.8 staked), the flagged solo Unders 16-6 and the
   rest 36-40. No information yet on the engine; the flag held. Week 11's Thursday (2026-11-20): 9 C bets, 4-5;
   since the engine -0.0027 (give or take 0.0017; t -1.6) on 406 lines, solo -0.0095; picks 56-51, +2.75 on 37.1
   staked. Week 11 through Sunday (2026-11-23): since the engine -0.0005 (give or take 0.0014; t -0.4) on 696
   lines, solo -0.0065, combined +0.0022, assists +0.0026; week 11 alone +0.0010, the first live week above the
   book; picks 87-77, +4.35 on 54.8 staked. Week 11 closed (2026-11-24): since the engine +0.0000 (give or take
   0.0019; t +0.0) on 718 lines, solo -0.0048, combined +0.0023, assists +0.0026; week 11 +0.0021; picks 91-77,
   +10.13 at 1 a bet, +5.54 on 56.1 staked. Week 12's Wednesday and Thursday (2026-11-27; A and B staked only):
   since the engine -0.0004 (give or take 0.0015; t -0.3) on 832 lines, solo -0.0083, combined +0.0015, assists
   +0.0052; week 12 so far -0.0034; picks 6-6 on the slates, 97-83 to date, +8.00 at 1 a bet, +4.64 on 65.1 staked.
   Week 12 through Sunday (2026-11-30): since the engine +0.0002 (give or take 0.0010; t +0.2) on 1,156 lines, solo
   -0.0033, combined +0.0011, assists +0.0028; week 12 +0.0005; picks 6-0 on Sunday, 103-83 to date, +13.32 at 1 a
   bet, +7.99 on 69.1 staked. Week 12 closed (2026-12-01): since the engine -0.0004 (give or take 0.0011; t -0.4)
   on 1,188 lines, solo -0.0056 (give or take 0.0009), combined +0.0008, assists +0.0034; week 12 -0.0012; picks
   103-86, +10.32 at 1 a bet, +5.74 on 71.3 staked. Week 13's Thursday (2026-12-04; no pick): since the engine
   -0.0006 (give or take 0.0010; t -0.6) on 1,217 lines, solo -0.0054, combined +0.0005, assists +0.0030.
   Week 13 through Sunday (2026-12-07): since the engine -0.0009 (give or take 0.0009; t -1.0) on 1,476 lines,
   solo -0.0048, combined -0.0003, assists +0.0022; week 13 -0.0029; picks 3-7 on Sunday (the solo board ran Over
   61% against the book's 50%), 106-93 to date, +5.80 at 1 a bet, +4.01 on 74.8 staked. Week 13 closed (2026-12-08):
   since the engine -0.0007 (give or take 0.0008; t -0.8) on 1,520 lines, solo -0.0054 (give or take 0.0007),
   combined -0.0006, assists +0.0038; week 13 -0.0015; picks 5-9 in the week, 108-95 to date, +5.73 at 1 a bet,
   +3.44 on 76.8 staked. E2 read after week 13: holds (-0.0007, give or take 0.0016). Week 14's Thursday
   (2026-12-11): since the engine -0.0009 (give or take 0.0008; t -1.1) on 1,550 lines, solo -0.0059, combined
   -0.0009, assists +0.0040; picks 1-0 on the slate (H3's first assists Over), 109-95 to date, +7.12 at 1 a bet,
   +3.78 on 77.1 staked. Week 14 through Sunday (2026-12-14): since the engine +0.0007 (give or take 0.0015;
   t +0.5) on 1,887 lines, solo -0.0019 (give or take 0.0036), combined +0.0006, assists +0.0033; week 14 +0.0063;
   picks 14-4 on Sunday, 123-99 to date, +16.13 at 1 a bet, +7.03 on 83.1 staked. Week 14 closed (2026-12-15):
   since the engine +0.0008 (give or take 0.0016; t +0.5) on 1,916 lines, solo -0.0020, combined +0.0008, assists
   +0.0035; week 14 +0.0063; picks 15-5 in the week, 123-100 to date, +15.13 at 1 a bet, +6.78 on 83.3 staked.
   Week 15's Thursday (2026-12-18): since the engine +0.0009 (give or take 0.0015; t +0.6) on 1,943 lines, solo
   -0.0019, combined +0.0011, assists +0.0033; picks 0-2 on the slate, 123-102 to date, +13.13 at 1 a bet, +5.53 on
   84.6 staked. The flat weight of 0.5 in the shadow: +0.0003 over the engine (t +2.4), at R6's bar on its face.
   Week 15 through Sunday (2026-12-21): since the engine +0.0017 (give or take 0.0015; t +1.2) on 2,306 lines, solo
   -0.0010, combined +0.0011, assists +0.0049; week 15 +0.0057; picks 20-19 on Saturday and Sunday, 143-121 to date,
   +12.35 at 1 a bet, +5.47 on 100.6 staked. The flat weight back to t +1.5: under R6's bar.
   Week 15 closed (2026-12-22): since the engine +0.0016 as logged (give or take 0.0014; t +1.1) on 2,342 lines, about
   +0.0018 on the engine's own numbers (open issue 31); the engine's last picks are Sunday's, final record 143-121,
   +5.47 on 100.6 staked. The Slammer's first two picks (Monday, week 15) lost. From week 16 the edge to show is the Slammer's.
   **The Baseboard, from week 16.** Week 16's Thursday (2026-12-25): -0.0232 against the book on 30 lines of one game (no
   give or take); picks 3-6, -3.84 at 1 a bet, -1.42 on 4.0 staked. No information yet. Week 16 through Sunday (2026-12-28):
   +0.0017 on 372 lines (assists +0.0059, solo +0.0059, combined -0.0069; one week, no give or take); picks 45-31 since
   Thursday, 48-37 to date, +0.48 at 1 a bet, +1.51 on 37.5 staked. Week 16 closed (2026-12-29): +0.0027 on 393 lines
   (assists +0.0090, solo +0.0056, combined -0.0066; one week, no give or take); picks 52-40, +1.07 at 1 a bet, +1.85 on
   40.5 staked. Week 17's Thursday (2027-01-01): +0.0087 on 420 lines (give or take 0.0050; t +1.7; by game t +1.0; assists
   +0.0156, solo +0.0132, combined -0.0027); week 16's own figure is now +0.0060, restated by the league's stat corrections;
   picks 1-0 on the slate, 53-40 to date, +1.83 at 1 a bet, +2.23 on 41.0 staked.
2. **The model sits below the book, in both markets, every week.** Mean gap -0.19 (combined) and -0.21 (solo) in
   log-odds: the model gives the Over 45% where the book gives 49.6%. On solo the book was the one that was wrong in
   weeks 7 and 8 (Overs hit 33% and 39%) and right in week 9 (50%). On combined the model was wrong all three weeks
   (Overs hit 51.6%). So the board is mostly Unders (98 of 113 picks at the closing lines), and that lean is a
   position on the level of the whole market, not selection. The slate sizing limits what it can cost (10 units a
   kind a day). Related: the projection runs low on the regulars of 2026 (+0.14 tackles a game; -0.06 in 2025,
   +0.03 in 2024) and lower still on the players who had lines in weeks 7 to 9 (+0.26).
   Candidates, to be scored in the shadow through week 13 and not adopted before: (a) the combined gap centred on
   the same slate's mean; (b) a level for lined players from the season's earlier lined games; (c) a weight per
   market (0.35 combined, 0.65 solo); (d) the in-season level by share class. (a) to (c) are scored by the daily
   since 2026-11-09 with their numbers fixed (decision R6). (d) changes the projection, not the price: it is not in
   the shadow and needs the full test (it is in the rejected register with its numbers).
   The Baseboard, week 16 (2026-12-29): it gives the Over 48% on combined (book 50%, it won 56%), 44% on solo (50%, 44%),
   52% on assists (50%, 58%): under the book on combined and solo, over it on assists, wrong on combined only.
3. **Grades order in the replay; the live weeks have to show it.** Under H1 the 21 replayed weeks give A 75%, B 66%,
   C 59%, in order in each of four stretches, at DraftKings' prices too (65-18, 117-61, 409-279). B and C were
   defined on those weeks. C on the 2026 weeks alone is 153-131 (54%, about +9% a bet at the logged prices): the
   thinnest part of the board, and the first to become leans if weeks 10 to 13 do not hold it up. Live since the
   engine (through week 11's Thursday): A 7-4, B 9-2, C 40-45 (47%, 85 of the 100 at which H1 reads it).
   Through week 11's Sunday: A 8-5, B 14-5, C 65-67. **Met on 2026-11-23:** H1 C at its 100th, 47-53 (C picks
   become leans); the solo Unders off the flag at their 40th, 17-23 (they stop being picks); R1 for the
   combined-Over sleepers at their 40th, 21-19 (52.5%, under 55%: that kind comes off); E6 at 40, Overs 18-22.
   Not applied: the owner's decision (week 11 post-mortem, Sunday). Week 11 closed: A 8-5, B 15-5, C 68-67; the
   H1 C count now reads 46-54 (issue 28: its first 100 are cut inside a tied kickoff; "fails" either way).
   Applied 2026-11-24 (C to leans). Week 12's Wednesday and Thursday: A 4-2, B 2-4; to date A 12-7 (19 of 30), B
   17-9 (26 of 40), level, ranges overlapping. The C leans 15-14 on the slates (combined Unders 3-2). Through
   Sunday (2026-11-30): A 14-7 (21 of 30), B 21-9 (30 of 40), C 68-67: B ahead of C, A not ahead of B; the C leans
   34-35 in week 12 (assists Unders 12-6, combined Unders 4-5). Week 12 closed (2026-12-01): A 14-9 (23 of 30), B
   21-9 (30 of 40), C 68-68; the C leans 36-40 in week 12 (assists Unders 14-7, combined Unders 4-5). Week 13's
   Thursday: no pick (grades unchanged); C leans 2-2, no assists Under; H2's count 0 of 40. Week 13 through
   Sunday (2026-12-07): A 14-9 (no A pick), B 22-12 (34 of 40; Sunday 1-3, the flagged solo board Under about 7 of
   25), H2's combined-Under C picks 2-4 (6 of 40); C leans 21-15 on Sunday (assists Unders 8-8; 22-15 since 11-24).
   Week 13 closed (2026-12-08): A 14-10 (24 of 30; Jobe lost Monday), B 23-12 (35 of 40), C 71-73; H2 3-5 (8 of
   40); C leans 25-21 in week 13, 61-61 since 11-24 (assists Unders 23-15, +4.74). Week 14's Thursday: no A or B;
   C 72-73 (H3's first assists Over won; 1 of 40); H2 unchanged (8 of 40); C leans 0-3 (all Overs), 61-64 since
   11-24. Week 14 through Sunday (2026-12-14): A 14-10 (no A), **B 28-13; H1 B read at its 40th, 27-13 (68%)
   against C's 45-55: holds, B and C stay apart**; C 81-76; H2 8-7 (15 of 40); H3 5-1 (6 of 40); C leans 17-11 on
   Sunday, 78-75 since 11-24 (assists Unders 27-18, +5.24). Week 14 closed (2026-12-15): A 14-10, B 28-13, C 81-77;
   H2 8-8 (16 of 40; Everette lost Monday); H3 5-1 (6 of 40); H4 0 of 40 (from week 15); C leans 0-2 on Monday,
   78-77 since 11-24 (assists Unders 27-19, +4.24). Week 15's Thursday (2026-12-18): A 14-11 (25 of 30; Sigle lost;
   at 5-0 it would be 63%, behind B's 68%), B 28-13, C 81-78; H2 8-8 (16 of 40); H3 5-2 (7 of 40; Buckner lost); H4
   0 of 40; no C lean. Week 15 through Sunday (2026-12-21): A 17-12 (29 of 30; a win at 30 gives 60% but not "beat
   B"), B 34-20, C 92-89; H2 16-15 (31 of 40, needs 6 of 9); H3 8-6 (14 of 40); H4 5-5 (10 of 40); C leans 22-8 on the
   weekend, 100-85 (+5.68) since 11-24 (assists Unders 38-23, +10.98).
   Week 15 closed (2026-12-22): no engine pick on Monday, so these are final: A 17-12 (29 of 30, never read), B 34-20, C
   92-89, H2 16-15, H3 8-6, H4 5-5. The grades to watch are now the Slammer's (SL1, SL2).
   The Baseboard's grades (BB2, BB3), week 16's Thursday (2026-12-25): no A, B 3-4, C 0-2.
   Through Sunday (2026-12-28): A 2-2 (4 of 40), B 35-18 (53 of 100, +15.4% a bet), C 11-17 (28 of 100, -24.4%).
   Week 16 closed (2026-12-29): A 2-2 (4 of 40), B 38-20 (58 of 100, +15.4% a bet), C 12-18 (30 of 100, -23.3%).
   Week 17's Thursday (2027-01-01): B 39-20 (59 of 100, +16.4%), no A; C off since 2026-12-30 (BB6: its band 5 of 150 lines).
4. **The profit in the replay is a pocket.** (Four of those lineman wins were the mis-posted Sam Williams lines,
   now barred; under the rules of 2026-11-09, 10 pm, linemen are 13-2, linebackers 48-44, safeties 34-25, corners
   22-14.) Linemen 16-2 (+14.4 units of +17.7), the assists trial 17-11;
   linebackers 42-39 and safeties 29-32, most of the board, are at break-even. Either the books hang linemen's
   lines too high or three weeks were kind. Watch by position. The Baseboard's week 16 (2026-12-29): linemen 1-0,
   linebackers 31-19, safeties 16-15, corners 4-6.
5. **Next man up.** The final projection is 12% low on these backups out of sample (16% on the ones it expects
   under 60% of the snaps), and no correction holds from one season to the next. Guarded (decision E7), not solved.
   The share model does not know which backup takes the snaps; a depth chart read the same morning would.
   Under the Baseboard the E7 guard is gone (open issue 32): Jake Hansen's three Unders in week 16 all lost (2026-12-25).
   No other pick in week 16 carried the flag (2026-12-29).
6. **Overs.** 6-9 as picks at the closing lines, 15-20 in the replay, 28-40 live before the engine. Same test as
   Unders, never locks. Candidate: Overs as leans only. Re-read at 40 further Over picks.
   The Baseboard's Overs are assists only: 13-7 in week 16 (2026-12-29).
7. **Odds credits and the key's end date.** About 1,890 of the paid key's 20,000 are left (2026-11-10, 1 pm) after
   the 2024 season and a sample of alternate lines; a live week with the assists market costs 200 to 300, so weeks 10 to 12 are covered. The plan
   resets on 2026-12-01 (owner; `config.ODDS_RESET_DAY = 1` is right) and **the owner's access ends on 2026-12-10**.
   From 12-01 to 12-10 there are 20,000 more: "The December exploration" below is the plan for them. After 12-10
   the live pulls need another key in `ODDS_API_KEY` (the free plan's 500 a month pays for the pre-kickoff pulls in
   two markets and little else; the budget governor handles it): owner's decision before 12-10.
8. **The standing post-mortem task: working.** Its first run under the instructions of 2026-11-09 (Tuesday
   2026-11-10, 8:24 am) read the plain weekly log, ran the daily in a scratch copy, wrote the close of week 9 in the
   set order and pushed it to this branch itself (commit 6f35256, `MODEL_LOG.md` only), in eight minutes. Nothing
   to merge. Its Friday entry of 2026-11-13 (week 10, Thursday's slate) is the first with engine-era picks in it.
9. **The repository is public (owner).** Picks, projections, every odds snapshot and this file are readable without
   the site's password. A private repository needs paid Actions minutes for a ticker that runs all day.
10. **The closing price is an hour old** (the last pull before kickoff): closing-line value and the scoreboard are
    against that price, not the close.
11. **Prices are not Alberta prices.** theScore Bet's lines are its US feed; three books post tackle lines on the
    feed; bet365 is not carried. That a tackle made with an assist settles as solo at the book is inferred from
    ESPN, not confirmed: one settled slip would do it (Nohl Williams Under 2.5 solo, week 9).
15. **The book's own solo share (candidate, confirmed twice out of sample).** Solo Under where the book's solo line is
    58% or more of its own combined line: 117-49 on weeks 7 to 9 of 2026 where it was found, then 176-103 on weeks 1
    to 6 and 609-363 on the 2025 season (up in 16 of 18 weeks; t +4.5 with weeks as the unit), both fetched
    afterwards: 902-515 (64%) in all, where the rest of the solo board is 52%. It needs no model. It splits the
    engine's own picks in every stretch of the 21 replayed weeks: solo Under picks on a flagged line 316-141 (69%),
    on an unflagged line 207-165 (56%; 48-54 in 2026); solo Over picks on a flagged line 8-19, losing in each of
    four stretches; A picks on a flagged line 106-35 (75%), the other A picks 28-18. As a correction inside the
    engine it did not hold week to week on 2026 (rejected register). So it is a flag on the card and three lines
    under "Rules on trial" (H1), in no grade. Put to the owner on 2026-11-10 as a pick rule (no solo Over pick on
    a flagged line; the flag as an input to the A grade): frozen until they say (R4).
    Two sharper forms, found on the two seasons together and so in-sample: the book's share less the position's
    own (CB 0.66, S 0.57, LB 0.49, DL 0.44) at +0.08 or more, 540-251 (68%; 57% to 80% in each of four stretches),
    and a flagged line of 4.5 solo tackles or more, 305-122 (71%). Linebackers carry most of it (flagged 215-94).
    Dropped on the 2025 season: part-time players' solo Unders (188-142, 57%, against 59% for the rest), Rotowire's
    confirmation (123-73 with it, 63%, against 60% without), the hot player's combined Over (201-241).
16. **Closed 2026-11-10: the solo share was over-dispersed.** Adopted (P6; changelog, 11 am).
18. **Stakes: now by grade (S3).** The Kelly stakes added nothing over one size on 21 replayed weeks; the ladder
    does, because the grade orders and the cautious edge did not. The live count is under "Rules on trial".
19. **Overs.** Combined Over picks at the closing lines of 2026 were 3-11; in the 21 replayed weeks 44-37 (+9% a
    bet), so no case against them. Solo Over picks are 37-43 (-6%), and all of that loss is the flagged lines
    (8-19; unflagged 29-24): issue 15.
20. **Lines open about a day before kickoff.** In the week 8 sample nothing was posted 96 hours out, one book at 72
    and 48, DraftKings in part at 24, the board at 6. On weeks 1 to 6, 91% of the closing board was up 16 hours
    before kickoff at the same line (89% of solo lines, 79% of combined did not move) and the same price: the
    book-share Unders went 159-93 at the early line. So the Wednesday early look (weeks 10 and 11) will most
    likely find nothing, at no cost; and there is no price to be had by waiting for the last hour or by going
    early. When a line did move it moved the right way (Under the early line 34-18 when a combined line fell,
    29-48 when it rose): the model's side at the early line against the later move is the test still to run.
    The first live early look (Wednesday 2026-11-11, 10 am) found no line for any week 10 game, as expected.
21. **The assists market has earned a look at promotion.** Engine against the book: +0.0098 (t +3.7) on 1,299 lines
    of 2025, +0.0066 (t +2.9) on 709 of 2026. Picks in the replays: 195-117 (62%; Unders 144-87, Overs 51-30). It
    is still the trial market (no A, no lock, no parlay leg: `config.LOCK_MARKETS`). An A needs a sleeper rule,
    and there is none for assists. Owner's decision after week 13 with the live record beside this. On 2026-11-30
    (owner's review): assists Unders +20.1% a bet on 169 in 2025, +34.2% on 55 in 2026 weeks 4-9, +12.1% on 39 live
    (picks 12-12, leans 12-6); assists Overs small and mixed. No 2024 to test on. Week 12 closed: assists-Under
    leans 14-7 (+5.95). **2024 fetched and replayed on 2026-12-01 (the December exploration): assists Unders
    246-289, -8.3% a bet on 535, out of sample.** The projection ran 13% low on 2024's lined players (1.90 against
    2.19). Under the evidence rule this does not qualify; the candidate left is a level for lined players on
    assists, tested on all three seasons before any promotion is put to the owner. **Built and tested 2026-12-07
    (decision H3): with the level the engine's assists Overs paid in all four periods (+2.4%, +40.8%, +21.8%, +13.8%)
    and are staked C picks from week 14; assists Unders with the level still lose in 2024 (-6.3%) and stay leans.**
22. **The engine's weight, on 25 weeks.** Solo 0.65 stands: the book alone is worse by 0.0179 (t -4.3), 0.5 by 0.0020
    (t -2.2), 0.8 no better. Combined 0.35 looks low: 0.5 is better by 0.0018 (t +2.3), the best weight leaving
    one week out is 0.70 (+0.0021, t +1.2), but weeks 7 to 9 of 2026 point the other way (-0.0010 at 0.5). Not
    changed: E2 is read on weeks 10 to 13, and the flat 0.5 runs in the shadow for exactly this. The centred
    combined gap in the shadow failed on both fetched samples (t -2.5 and -3.1): expect it rejected at the read.
23. **Closed 2026-11-10: the 2024 season is fetched and tested** (changelog, 12:40 pm). `data/odds/2024`.
24. **Built-in leans, measured 2026-11-11** (changelog, 2:30 pm; `tools/bias_audit.py`). Nothing changed: the rules
    are frozen to 2026-12-08 and none of this is a defect. To read at that review, on weeks 10 to 13 first:
    (a) the model's own sureness stops paying above about 75% (picks at 75%+ hit 64%, at 70 to 75% hit 70%), and
    locks, which are chosen by it, hit like any A (40-14 against 127-41): should a lock be chosen another way, or
    the label dropped? (b) An Under needs the player to miss part of the game: at 95%+ of the snaps the combined
    Under hits 48.6% and the solo Under 52.6%. Is there anything known before kickoff that says who plays every
    snap? (c) The flag lives on the book trailing a falling league solo share (0.64, 0.60, 0.55, 0.54): track the
    share of solo lines flagged and the break-even price each week; the A and B grades need both. (d) Picks are
    counted as independent and are not (a solo and a combined Under on one player agree 79% of the time; weeks
    swing 1.18 times wider): count a player once a game in the evidence and widen the ranges. (e) Overs on
    corners and linemen (33-45 on 78 picks) and the solo Over in general (the engine's chance is 3 to 6 points
    high on most buckets of 1,162 lines). (f) The model runs about 3% low on combined for linebackers and
    safeties and 7% low on linebackers' assists.
17. **Corners and safeties are too spread out on combined** (candidate): a slope for the two positions and the
    opponent's implied points for safeties, -0.0085 (t -3.1) on regulars 2025-26, worse for part-time backs. Re-test
    as one pre-stated variant, applied to regulars only, before anything is built.
12. **Closing-line value and the prices disagree.** On the replay's picks the price logged beat the closing price
    of the same line (+29.9 units against +25.0 on 186 picks), yet the no-vig closing-line value of the same picks
    is -2 points. One of the two is measured wrong (the vig widening near kickoff, or the conversion through the
    mean in `grade.no_vig_clv`). Until it is settled, do not read the CLV tile as "we bet too early".
13. **Role news is untested.** The rebuild at pull time (R7) is a mechanism with no record: watch the first Sunday
    for a rebuild in the ticker's log and what it changed. The same goes for lines that do not fit the player:
    count how many the guard removes a week.
25. **Closed 2026-11-16: "Rules on trial" showed S3 as "read it now" from the first graded pick.** `watch` now
    keeps a condition read after a week "running" until that week has no pick pending (post-mortem of week 10,
    point 9).
26. **Closed 2026-11-16: the scoreboard scored lines that are not the player's.** `evaluate.closing_frame` now leaves
    out the lines the pricing guard bars (changelog, 12:30 pm). 13 lines this season, all theScore's "Sam Williams".
27. **Closed 2026-11-16: the caps are gone, so no recorded stake exceeds one** (changelog, 3 pm). The owner chose to
    remove the caps rather than have them repaired. Week 10's logged stakes stay as the site showed them at the
    time (49.2 units over the 137 logged rows against 50.0 at the bare ladder: 20 rows had been trimmed, 0.8 units).
    As found: **the recorded stakes exceed the caps** (2026-11-16, standing post-mortem). `grade.size_stakes` caps the
    picks on one pull's board; `grade.log_picks` keeps each pick's stake from the last board it was a pick on. So
    the logged stakes add up across boards: Sunday of week 10 31.3 units against 25 a day, Vikings at Packers 6.31
    against 5 a game. S3 is read on these stakes. Fix for the owner's session (the cap rule itself is frozen, the
    arithmetic is not): cap against the slate day's picks already logged, and say in S3 which stakes it is read on.
28. **Closed 2026-11-24: the first N of a condition are now the same picks on every run** (`watch` sorts by kickoff,
    then player, market, side and line, stably). As found: **the first N of a condition are cut arbitrarily inside a tied kickoff** (found 2026-11-24, standing
    post-mortem; a defect, not fixed: for the owner's session). `grade.engine_era`'s `watch` sorts by kickoff with no
    tie-break (`sort_values("_t")`) before `head(of)`. H1 C's 100th pick falls inside Sunday 2026-11-22 18:00 UTC
    (32 graded C picks at one kickoff, 17-15; 85 before it, 40-45), so the count can read 40 to 55 of 100 by row
    order: 47-53 on 11-23, 46-54 on 11-24. The fair reading is about 48 and all 117 through that kickoff are 57-60:
    "fails" stands. Fix: a stable sort with a tie-break (pulled_at, player), or count the whole kickoff that crosses
    N; then say in H1 which.
29. **Fixed 2026-11-30 (see the changelog): a lean or sleeper on a player who did not play is now Void.** Was: **A C
    lean on a player who did not play stays "Pending" for good** (found 2026-11-30, standing post-mortem; a
    defect in the record). `grade.grade_leans` marks a lean Pending whenever the
    player has no box-score row, with no did-not-play branch; `grade.py` voids a pick in the same case (line 858:
    the team has stat rows, the player none). Case: Will Anderson Jr. solo Under 1.5 (+133), week 12 Sunday; the
    Texans' box score is in, his row is not. Leans are unstaked and W-L counts leave Pending out, so no record is
    wrong; the leans' pending count never clears. Fix: void a lean as a pick is voided (team in the books, player
    absent).
30. **"Since the engine" does not end where the Slammer starts** (found 2026-12-22, standing post-mortem; a defect in the
    record. **Fixed 2026-12-22, decision BB5:** the engine's record ends at week 15 and holds its own picks only; the
    Slammer's two week 15 picks count in neither model's record; the Baseboard's starts at week 16.) `grade.engine_era` takes a first week and no last one, and its conditions
    select on grade, market and side alone, so every Slammer pick is counted in the old engine's record. Already in it:
    Monday's Bolton (B) and Byard (C), 0-2, which made 143-121 into 143-123 and +5.47 into +4.72. Shown on a scratch copy:
    one Slammer A win and nine combined-Under C losses in week 16 turn H1 A into "30 of 30, 18-12, holds" and H2 into "40
    of 40, 16-24, fails", verdicts on rules that made none of those picks. Fix: an end to the era (picks before the
    Slammer's first, by `pulled_at`, since week 15 holds both), and SL1 and SL2 counted under "Since the rebuild". Decide
    with it whether the two week 15 picks are the Slammer's (`config.SLAMMER_LIVE` is week 16: today they are not).
31. **The scoreboard prices the Slammer's count as if it were the engine's** (found 2026-12-22, standing post-mortem; a
    defect in the measurement. **Fixed 2026-12-22, decision BB5:** the line log's `model` column says whose numbers a
    row holds (week 15's Monday rows backfilled as the Slammer's); the engine's scoreboard and the lined-player level
    read the engine's rows only; the Baseboard is scored on its own calibrated chance, `scoreboard["baseboard"]`.) `slammer.reprice` overwrites `proj_model`, the line log
    keeps it, and `evaluate.scoreboard` turns it into a chance with the engine's spread, no calibration, and the engine's
    blend with the book's price. The result is neither model. Monday's 36 lines, log-loss: book 0.7132, the engine's own
    0.7038, the Slammer's calibrated chance 0.7073, the mixture as logged 0.7214. It moves the total by 0.0002 to 0.0003 now
    and will be all of it from week 16: E2, the shadow candidates and "Model alone" then read a number nobody bets on, and
    the Slammer's own chance is never scored against the book. The level for lined players reads the same column (1.010
    combined either way today; it divides by a level the Slammer's count never had). Fix: log both models' numbers in
    their own columns, end the engine's scoreboard at week 15, and score the Slammer's `p_claim` from week 16.
32. **The Baseboard never reads a player's status or role news** (found 2026-12-25, standing post-mortem; not fixed: for the
    owner's session). `run.priced` runs the engine, which passes a line on a player who is out or doubtful, on a next man up
    expected under 60% of the snaps (Unders), or that does not fit the player (`misfit`); `baseboard._reprice` then resets
    every row and sets pick, grade and stake from the chance and the price alone.
    (a) *Out or doubtful: a defect.* The site says such a player is "never a pick". Shown on a scratch copy: with Nate
    Landman's status set to Out, the engine passes his lines ("His own status is Out") and `run.priced` still returns three
    B picks at 0.5. No harm so far: no player ruled out has a pick in week 16, and the grader voids a bet on a man who does
    not play. Fix: pass those lines after the Baseboard's call, with a smoke check.
    (b) *The next man up (E7) and the misfit guard: dropped without a line in the log saying so.* On week 16's Thursday the
    engine's own read of Jake Hansen was "No pick: he is the next man up ... expects him at 57% of the snaps"; the Baseboard
    staked three Unders on him at 70% to 79% and all lost (he played 100%). Whether to bring either back is a rule for the
    owner, on the walk-forward, not on one player. The smoke test's check on E7 does not catch it: it looks for "next man
    up" in `lock_block`, which the Baseboard overwrites with "not an A".
14. **Smaller.** The proportional no-vig split is off by about a point at very short and long prices. The solo
    share's own uncertainty is not in the solo spread. A same-game parlay's price is our estimate, not the book's.
    The regime-robust solo price (archive, 2026-11-08) has not been tried as the solo model. ESPN spells 9 of 528
    names differently from the stats feed. An outside heartbeat for the scheduler would cover a failed hand-over.
    When the model rates a side below the book's fair chance, the cautious chance sits above the win chance (by
    design), so a price gap between books can make a pick of a side the model likes less than the book does: 3
    staked C combined Overs in weeks 10 and 11, 5 C leans since (week 13 post-mortem, closed, point 10c). With H3
    staking assists Overs from week 14, the owner's call whether a pick should need the model's own chance at or
    above the book's.

## The December exploration (plan; credits reset 2026-12-01, access ends 2026-12-10)

**Run on 2026-12-01** (changelog of that day): items 1, 3 and 4 done, 2023 holds combined lines only, about 9,150
credits left over the 1,500 kept for the live pulls.

Written 2026-11-10 at the owner's request ("Dec 1 can plan for another big exploration"). A scheduled task wakes the
owner's session on 2026-12-01 at 9 am Edmonton to run it; any session can run it from this section. It measures and
logs; it changes no rule (the rules are read after week 13, on 2026-12-08, by their own conditions).

Budget: 20,000 credits from 12-01. Keep 1,500 for the live pulls of 12-01 to 12-10 (weeks 13 and 14). Check the count
first ("Check odds keys" workflow) and after every fetch. A historical snapshot costs 10 credits a market a game
(nothing when no line is posted). Fetch with the "Fetch past lines for a market" workflow (`run.py history`), one run
at a time; test with `python tools/season_test.py --season S` in a scratch copy.

In this order, each with what it would change:
1. **When to bet** (about 10,600): the 2025 season 24 hours and 6 hours before each kickoff, solo and combined, into
   `data/odds_early` (never into `data/odds`: the closing lines must stay the last snapshot). For the A and B
   picks of the replay: the price and the line at 24 h, 6 h and 1 h. Does the flagged solo Under pay more early or
   late, does the line move toward the model, and is a pick made at 24 h still a pick at the close? Decides the
   pull schedule and when the owner bets. This season's weeks 1 to 6 already say "no difference between 16 h and
   1 h" on six weeks.
2. **Alternate lines: answered on 2026-11-10, dropped** (the Unders the owner bets at Stake were graded on the replays
   instead on 2026-12-01: see that day's changelog). Week 9 was sampled (`data/odds_alt`, 280 credits):
   DraftKings' alternates are Over-only ladders ("4+ tackles"), with no Under to bet the flag at, and every Over on
   them returned -5.7% (combined) and -13.8% (solo) that week. Nothing to fetch.
3. **Assists, 2024** (about 2,700): the third season for open issue 21 (the trial market's promotion).
4. **Assists at the close, 2026 weeks 7 and 8** (about 300): completes this season's scoreboard in three markets.
5. **2023** (31 to probe, about 5,300 if it is there): a fourth season for the book-share flag with no model (the
   projection has no season before 2023 to train on, so no replay). Only if credits remain after 1 to 4.
6. **Anything the live weeks 10 to 12 raise**: read "Rules on trial" and the post-mortems first; a question they
   open outranks 5.
7. **The follow-ups of the bias audit of 2026-11-11** (no credits; `tools/bias_audit.py` on the three seasons plus
   the live weeks): the questions listed in open issue 24, read on weeks 10 to 13 first.
By 12-09: spend what is left on the next item down, log the results under the changelog, and remind the owner that
the key ends on 12-10 (open issue 7).

## Research round 11: the rebuild (2026-11-09, evening and night MST, at the owner's request)

Owner: "Take full creative liberty in how to make this the most rigorous model and scientifically optimal model to
estimate tackle lines for the nfl, adjust the memory file as needed." Scripts are in the session scratchpad
(`rev2_*` to `rev8_*`, `replay_new.py`); the pieces they use are now in the code (`backtest.walk_forward_final`,
`backtest.paired`, `backtest.deviance`, `evaluate.scoreboard`, `tools/replay_five.py`). Two data sets: the closing
lines (745 lines of weeks 7 to 9, one per player and market, official box scores, the model's numbers as logged)
and the history (31,467 defender-games since 2023; 22,434 of them with an out-of-sample corrector over 47 weeks).

### 1. How two opinions become one chance (the closing lines)

Log-loss, lower is better; in brackets how much better than the book's fair price by week.

| Rule | Both markets | Combined (370) | Solo (375) |
| --- | --- | --- | --- |
| The book's fair chance | 0.6898 | 0.6918 | 0.6877 |
| The model alone | 0.6865 (-0.002, +0.015, -0.004) | 0.6979 | 0.6752 |
| The old form: mean blended with the raw line | 0.6827 (+0.009, +0.011, +0.001) | 0.6939 | 0.6716 |
| Mean blended with the book's implied mean | 0.6830 | 0.6901 | 0.6759 |
| **Fair chance + 0.5 x the gap, in log-odds** | **0.6823 (+0.004, +0.013, +0.005)** | 0.6894 | 0.6753 |
| the same at 0.25 | 0.6842 (+0.004, +0.008, +0.005) | 0.6888 | 0.6797 |
| at 0.35 / 0.65 / 0.8 | 0.6831 / 0.6826 / 0.6837 | 0.6887 / 0.6911 / 0.6936 | 0.6775 / 0.6742 / 0.6741 |
| 0.5 with a ceiling on the gap (0.5 to 1.5) | 0.6855 to 0.6841 | | |
| weight fitted on the other two weeks (0.72, 0.43, 0.47) | 0.6832 | | |

The fitted weight with a level per week is +0.53 (se 0.20): +0.48 (0.27) combined, +0.57 (0.28) solo; +0.18 (0.62)
where the model is above the book and +0.63 (0.27) where it is below. None of those splits is a difference. What
the engine fixes is not the pooled score, which the old blend nearly matched: it is that the old blend's solo
score came from ignoring the price (every plus-money Under lifted, which paid while the whole solo market ran high
and stopped in week 9), that it lost to the book on combined, and that everything built on it (the claim shrunk
toward 50%, the lock score, the stake) was off: claims of 59% hit 53%.

Tiers at the closing price, the engine's side on every line: cautious edge 2%+ 31-20 (+20% a bet; by week 10-6, 7-5,
14-9); 0 to 2% 37-25 (+15%); leans 72-68 (-1%); no pick 264-228 (+0.1%). Calibration of the win chance: said 43%,
hit 45%; 48% / 52%; 53% / 50%; 57% / 56%; 62% / 65%; 71% / 70%. By market and side among picks: solo Unders 41-20,
combined Unders 21-16, Overs 6-9. By position: linemen 17-1, linebackers 28-20, corners 11-8, safeties 12-16.

Grades: every definition tried on the cautious-edge 2%+ lines gave 60% to 75% on 12 to 32 lines (win chance 60%+
15-6; model's own chance 70%+ 13-6; cautious Kelly 6%+ 12-4; cautious edge 6%+ 11-4): no way to choose among them
on the record, so the choice was made on rule 0. On a grid of model chances from 51% to 98% and book chances from
5% up to the model's, at a fixed margin, the cautious edge and the grade never rise as the book moves toward the
model; the win chance does, and so, at absurd disagreements (model 90%, book 30%), does the Kelly stake by a hair.

The level: the model is below the book in both markets in every week (see open issue 2). Centring the gap on the
book's level scored 0.6857 (other weeks), 0.6821 (earlier weeks, shrunk) and 0.6838 (the same slate) against 0.6823
as built: it helps combined (+0.0057 against +0.0024 over the book) and costs solo (+0.0063 against +0.0124).
Not adopted; a shadow candidate.

### 2. The projection (the history)

Each factor of the old factor model on the rows it moves (both variants at the same level, deviance, weeks as the
unit): supported: coverage targets and missed tackles (t -9.5), next man up (-5.9), outlier damping (-3.1), per-snap
base (-2.6), depth chart (-1.8), opponent volume (-1.5), indoors (-1.4), spread tilt (-1.2). Not supported: injury
report (-0.3; it over-corrects: bias +0.13 with it, -0.16 without), bye (-0.2), snap trend (+0.4), vacancy rule
(+0.4; it fixes a +0.53 bias on 325 rows at the factor-model level), stat crew (+0.9), role shift (+1.6), run/pass
mix (+1.7).

The final projection under candidate designs, against the old design (every factor, corrector 0.6):

| Design | Regulars, folds 2025-26 | Regulars, 3 folds | Everyone, folds 2025-26 | Everyone, 3 folds |
| --- | --- | --- | --- | --- |
| **Adopted: seven factors out, next-man-up input, weight 0.6** | **-0.0089 (t -2.8)** | -0.0024 (t -0.6) | -0.0077 (t -3.2) | -0.0050 (t -2.4) |
| the same at weight 0.8 | -0.0085 (t -2.5) | +0.0051 (t +1.0) | -0.0140 (t -4.5) | -0.0051 (t -1.6) |
| the same at 0.4 / 0.5 / 0.7 / 0.9 | -0.0062 / -0.0079 / -0.0091 / -0.0071 | -0.0037 / -0.0039 / +0.0005 / +0.0113 | | |
| every factor, weight 0.8 | -0.0010 (t -0.6) | | -0.0064 (t -4.0) | +0.0003 |

The weight was first set to 0.8 on the "everyone" column and corrected the same night on the regulars' column:
the gain from a heavier corrector is all on part-timers, who never have a line (best weight by fold: everyone 0.5,
0.9, 1.0; regulars 0.4, 0.6, 0.7; 2024 fold, regulars, at 0.8: +0.024, t +2.3). With the adopted set at 0.6 every
factor was then flipped one at a time on the final projection for regulars: none of the seven that are out helps
when added back (the nearest, run/pass mix, -0.0017, t -1.2, and +0.0012 over three folds); none of the eight that
are in hurts (decision register, P2 and P3).

Other results. The vacancy rule on the final projection over-projects its rows at any weight (-0.28 at 0.5, -0.11 at
0.25, +0.15 without). A next-man-up bump of 1.20 is worse overall. A minimal factor set loses the gain. The in-season
level by share class removes the seasonal bias of the 60%+ class without improving its deviance. The spread around
the out-of-sample final projection is tighter than the one in use for linebackers and safeties (1.34 and 1.33 against
1.57 and 1.45) and needs no allowance for thin histories. Next-man-up backups: the final projection runs 9% to 12%
low out of sample (by season 14%, 2%, 16%), all of it on the ones expected under 60% of the snaps (16% low on 710
games); a level fitted on earlier folds over-corrects the next.

### 3. Validation

- Smoke test: 168 checks, among them rule 0 on the whole grid, the engine's arithmetic on every priced line, the
  slate's caps, a bet settling once, the credit budget walked through a month, the daily factor tests.
- The real daily in a scratch copy: runs in two minutes; no protocol flag; the final projection beats the factor
  model out of sample by -0.0467 a game (t -10.6) and by -0.0144 for regulars (t -2.8); calibration of the model's
  own chance at lines around the projection within 2 points in every bucket (the Over a point or so likelier than
  it says); the scoreboard on 880 closing lines: book 0.6913, model 0.6876, engine 0.6845 (+0.0068, t +1.9).
- The rebuilt projection on the lined players of weeks 7 to 9, against the numbers logged at the time: model alone
  0.6910 against 0.6868, through the engine 0.6860 against 0.6833. Inside the noise of 746 lines (the backtest's
  verdict rests on 6,092 regulars), and most of the solo part is the official-count factor, which raises solo
  numbers 2.4% in weeks when the whole solo market ran high (the old numbers times 1.024: 0.6769 against 0.6792
  rebuilt). On regulars in 2026 weeks 7 to 9 alone the adopted design is +0.0047 (t +0.6) against the old.
- Replay of weeks 7 to 9 (`tools/replay_five.py`): the projection rebuilt from games before each week, every pull
  fed through the live functions with the clock set to the pull. Found a crash the smoke test had not (a pull where
  no line could be priced left a column out; fixed, with a check).

| | Week 7 | Week 8 | Week 9 | All |
| --- | --- | --- | --- | --- |
| As bet (old rules, corrected record) | | | | 200-183 (52%), +0.1 u at one unit a bet |
| Replay: all picks | 21-26 | 31-22 | 51-37 | 103-85 (55%; range 44% to 65%), +17.7 u |
| Replay: units at the stakes (staked) | -6.1 (19.5) | +3.9 (20.1) | +2.2 (29.5) | -0.0 (69.1) |
| Replay: locks | 1-1 | 3-1 | 2-2 | 6-4 |
| Replay: A / B / C | 2-2 / 2-6 / 17-18 | 5-1 / 6-6 / 20-15 | 3-3 / 12-9 / 36-25 | 10-6 / 20-21 / 73-58 |

  By market and side: solo Unders 45-29, combined Unders 26-25, tackle Overs 15-20, assists 17-11. By position:
  linemen 16-2, corners 16-12, linebackers 42-39, safeties 29-32. The win chance claimed 55.6% and 54.8% hit. No-vig
  closing-line value -1.97 points on 186 (as bet: -2.75); 63% of the 113 that moved beat the close.
  Read it for what it is: half the bets, and about as much staked over three weeks (69 units) as went out on the
  one Sunday of week 9 as bet (60), with the pricing weight chosen on these same weeks. It shows the rules do what
  they say. It does not show an edge.

## Weekly post-mortems

Each post-mortem starts from the luck table (Track record tab; `data/weekly_five.md`): per kind of pick, our hit
rate against the whole board's base rate and the beat-the-close share. Only where lift and the close agree with
the record is the week evidence about the model.

Post-mortems of weeks 7 and 8 are in the archive. From week 10 a post-mortem starts from the scoreboard (Track
record, "Against the market") and the luck table, reads every record with its likely range, and changes nothing
inside the freeze unless it finds a defect.

### Week 17, opened Friday 2027-01-01 with Thursday's slate (standing post-mortem; measures only, nothing changed)

**Thursday's slate (written Friday 2027-01-01, 8:30 am MST). One game, Bengals 37, Ravens 30 (Thursday 7:15 pm), and one
pick, the first slate with C off (BB6): Barrett Carter solo Under 3.5 (-132, DraftKings; B, 0.5) won with 3. +0.76 at 1 a
bet, +0.38 on 0.5 staked. One bet says nothing about the model, and it rode a solo board that went Under 7 of 9. To date the
Baseboard is 53-40 (57%, likely range 43% to 70%), +1.83 at 1 a bet, +2.23 on 41.0 staked. Its margin over the book now
reads +0.0087 on 420 lines (give or take 0.0050; t +1.7): better than Tuesday's +0.0027, and still not distinguishable from
nothing. About half of that rise is not new games: week 16's own margin moved from +0.0027 to +0.0060 after the league's
midweek stat corrections (point 1). No condition reached its count, no slate day lost 15 units, no new defect; open issue
32(a) is still open.** Grading had landed: `data/weekly_five.md` generated 2027-01-01 10:16 UTC, nine hours after kickoff
(01:15 UTC). Checked against a scratch daily (results.json): its weekly log is the repo's, line for line.

1. **The Baseboard against the market since week 16: 420 lines, book 0.6877, Baseboard 0.6790: better than the book by
   0.0087, give or take 0.0050 (t +1.7).** That give or take rests on two weeks, one of them a single game; with the 17 games
   as the unit (my count) it is 0.0087, t +1.0. **Not distinguishable from nothing.** By market, 140 lines each, the log's
   give or take, then mine by game: assists +0.0156 (0.0040; 0.0130), solo +0.0132 (0.0063; 0.0144), combined -0.0027
   (0.0048; 0.0053). The assists figure looks like four give-or-takes only because two weeks happened to agree.
   - Thursday's 27 lines: +0.0477 (book 0.6707, Baseboard 0.6230), up in all three markets, on nine players. Three of the
     lines are Bryan Cook's, who played 15 of 65 snaps (23%) against 91% forecast; without him +0.0415 on 24.
   - **Week 16's margin was restated, +0.0027 to +0.0034 (Wednesday's daily) to +0.0060 (Thursday's), on the same 393
     lines.** The logged numbers, the closing prices and the scoring code are unchanged since Tuesday, so what moved is the
     box scores: the scoreboard reads the official stats as they stand, and the log's count of later corrections to our own
     bets went from 1 to 21 rows between Wednesday and Thursday (weeks 7 to 16). Not a defect, but a margin quoted on a
     Tuesday is provisional until the corrections are in. The bets' record does not move (R2: a bet settles once).
     As corrected, one of the Baseboard's bets would flip: Drake Thomas combined Under 6.5 (C; 7, now 6), a loss to a win.
2. **The record.**
   - **Thursday 1-0.** Carter: expected 3.1, win chance said 61%, the second opinion 59%, so a B. Logged at the 7:44 am pull
     and still a pick at the last one (-121). No A, so no lock.
   - **To date: 53-40 (57%, 43% to 70%), +1.83 at 1 a bet, +2.23 on 41.0 at the stakes (+5.4%); the chance said 63%.**
   - **By grade:** A 2-2 (50%, 14% to 86%; -0.87, -0.87 at the stakes); B 39-20 (66%, 50% to 79%; +9.68, +4.84); C 12-18
     (40%, 22% to 62%; -6.98, -1.75; closed, off since 2026-12-30). B is 26 points ahead of C and the ranges still overlap;
     A is behind B on four picks, which says nothing. The walk-forward gave A 69% to 76%, B 61% to 66%, C 53% to 61%: B is at
     the top of its range, C well under.
   - **Without the C picks (what is bet now): 41-22 (65%, 49% to 78%), +8.82 at 1 a bet, +3.97 on 33.5.** A cut made after
     week 16 was seen, so a description, not a test.
   - By side and market: Over assists 13-7 (65%, 40% to 84%; +2.47), Under combined 10-8 (56%, 31% to 78%; +0.62), Under
     solo 24-19 (56%, 39% to 72%; +0.42), Under assists 6-6 (50%, 24% to 76%; -1.67).
   - By position: LB 32-19 (63%, 46% to 77%; +6.81), S 16-15 (52%, 31% to 72%; -2.69), CB 4-6 (40%, 16% to 71%; -3.11), DL
     1-0 (+0.81).
   - Locks: none on Thursday; 1-1 since the rebuild (-0.38). Every lock to date 18-6, +7.10 (all but two under old rules).
   - **Stakes by slate day:** Thursday 0.5 units, all on its one game, +0.38. No slate day lost more than 15 units.
   - For reference only: the old engine's final record is 143-121, +5.47 on 100.6 (weeks 10 to 15, closed).
3. **Calibration, to date.** 58% to 60%: said 59%, hit 40% of 30 (22% to 62%; no longer bet); 60% to 65%: said 62%, hit 62%
   of 42 (44% to 77%); 65% to 70%: said 66%, hit 75% of 12 (44% to 92%); 70% and up: said 73%, hit 67% of 9 (33% to 89%).
   Overall said 63%, hit 57%. From 60% up it said 64% and hit 65%.
4. **Luck or skill.** Thursday's board, no model (9 lines a market, one game): the Over won 22% on solo (the book's fair
   chance 49%), 44% on combined (48%), 44% on assists (51%). **Carter's Under was on the side that won 7 of 9: the market's
   level, not selection**, and the price moved against it (-132 to -121). To date, each bet against its own week's board:

   | Kind | Picks | Hit | The whole board | Lift | Beat the close |
   | --- | --- | --- | --- | --- | --- |
   | Over assists | 20 | 65% | 56% | +9 | 83% |
   | Under combined | 18 | 56% | 44% | +12 | 57% |
   | Under solo | 43 | 56% | 56% | 0 | 42% in week 16, Carter did not |
   | Under assists | 12 | 50% | 44% | +6 | 56% |

   **At the boards' own rates these 93 bets win about 48; they won 53.** Selection added about five, inside a week's shock.
   Assists Overs and combined Unders still have lift, the close and the record on one side, on 20 and 18 bets of week 16
   alone: no evidence yet. Solo Unders, nearly half the bets, add nothing to the board's rate. The close itself is not read
   until open issue 12 is settled.
5. **Conditions on trial (counted by hand from the Baseboard's picks): none at its count.**
   - BB1: 93 of 150 decided, +2.23 at the stakes (bar -10), likely range 43% to 70% (bar: wholly under 55%). Running; week 16
     had 62 picks at 60%+, so a week like it brings the count in by about Tuesday.
   - BB2: 4 of 40 A picks, 2-2 (50%; bar 60%), behind B's 66%. Running.
   - BB3: B 59 of 100, +16.4% a bet. C stopped at 30 of 100 (-23.3% a bet): no longer bet, so never read; BB6 replaces it.
   - The watch on B picks at under 70% of the snaps lately: 19 of 40, 13-6 (68%; bar 55%), unchanged (Carter was forecast at
     92%). The other B picks 26-14 (65%).
   - **BB6 (C comes back if the 58% to 60% band returns above +5% a bet over its next 150 lines): 5 of 150, 5-0, +73% a bet**
     at DraftKings' last prices (Cook combined Under 6.5, Demetrius Knight Jr. combined Under 7.5 and solo Under 3.5, DJ
     Turner II assists Over 0.5, Malaki Starks solo Under 3.5). Three of the five paid on the model's chance and would have
     been C picks: 3-0. One game, and Cook's line won on 15 snaps.
   - AL1: 3 of 150 value legs, 3-0 (Cook solo Under 4.5 and 5.5, Carter solo Under 5.5; prices estimated from DraftKings'
     Overs), two of them on Cook's 15 snaps. No ticket: they need a day with two or more games.
6. **The misses: none.** The one win, piece by piece (box score and snaps from the stats feed, the forecast from the
   pre-kickoff `baseboard_feats.csv`): the Bengals' defence faced 55 plays against 48 forecast, Carter played all 65 snaps
   against 92%, and he made 3 solo (0.055 a play) against a rate of 0.071. With the true plays and share the card's sum is
   3.9, over the line: **volume and role both went against the bet and his rate won it**, by half a tackle. The Ravens'
   defence faced 52 against 55.
7. **Open issues 1 to 6:** (1) +0.0087 (t +1.7; t +1.0 by game) on 420 lines, +2.23 on 41.0 staked; no information yet. (2)
   The Baseboard sat under the book on solo (45% against 49%) and combined (47.5% against 48%), and the Over won less than
   either said (22%, 44%); on assists it sat just over (51.4% against 50.7%) and the Over won 44%. (3) B 39-20, A 2-2, C
   closed at 12-18. (4) Linemen: no bet. (5) Next man up: no pick. (6) Overs: no pick; assists Overs 13-7.
8. **What changed:** nothing; rule changes are the owner's. The daily's one protocol flag is unchanged (role shift "a
   candidate again"; the full test of 2026-12-07 did not agree, P3). **For the owner:**
   - (a) **Open issue 32(a), the defect, is still open:** the Baseboard never reads a player's status, so a man ruled out can
     still be a staked pick. It has cost nothing so far. Fourteen games are still to come this weekend: check the picks
     against the inactives.
   - (b) Rows for BB1 to BB3, BB6 and the low-share watch are still missing from the weekly log, and `rebuild.watches` in
     results.json still counts the old H, E and S rules on the Baseboard's picks: not to be read (BB5).

   Watch Saturday (Commanders at Jaguars 3:30 pm, Chiefs at Chargers 7 pm) and Sunday (twelve games): the first full board
   without C; the first A picks since week 16's Sunday; BB1 nearing 150; whether combined, the one market where the Baseboard
   trails, turns; and the first tickets of AL1.

### Week 16, opened Friday 2026-12-25 with Thursday's slate, Friday to Sunday added Monday 2026-12-28, closed Tuesday 2026-12-29 (standing post-mortem; measures only, nothing changed)

**The week closed: Monday night (written Tuesday 2026-12-29, 8:35 am MST). Lions 17, Giants 10. Seven bets on three
players, 4-3: +0.59 units at 1 a bet, +0.34 on 3.0 staked. The Baseboard's first week closed 52-40 (57%, likely range
40% to 72%): +1.07 units at 1 a bet, +1.85 on 40.5 staked (+4.6%); the win chance said 63%. It is 0.0027 better than the
book on 393 lines: one week, not distinguishable from nothing. B won (38-20), C lost (12-18), A has four picks (2-2). At
the whole board's own rates the same bets win about 47 of 92, so most of the record is the market's level. No revert
condition (BB1 to BB3) reached its count, no slate day lost 15 units, no new defect; open issue 32 still stands. ONE
COUNT IS REACHED: BB4 allows a refit of the settings and the calibration "after 300 new graded lines", and there are 393
(it had already passed on Sunday, at 372, and yesterday's entry did not say so). The refit is the owner's call.** Grading
had landed: `data/weekly_five.md` generated 2026-12-29 10:16 UTC, nine hours after kickoff (01:15 UTC). Checked against a
scratch daily (results.json): its weekly log is the repo's, line for line, and all 92 results match my own count from
`data/picks.csv` and `data/settled.csv`. 97 rows logged in the week, 92 counted bets.

1. **The Baseboard against the market since week 16: 393 lines, book 0.6854, Baseboard 0.6827: better than the book by
   0.0027** (one week, so the log gives no give or take; with the 16 games as the unit, my count, it is 0.0086, three times
   the margin). By market, 131 lines each, my give or take in brackets: assists +0.0090 (0.0113), solo +0.0056 (0.0154),
   combined -0.0066 (0.0053). Monday's 21 lines alone: +0.0203, on seven players. **Not distinguishable from nothing, in
   any market.**
2. **The record.**
   - **Monday, 4-3, all at DraftKings, the actual in brackets.** B (0.5 each): Chuck Clark assists Under 2.5 (-144; 1),
     solo Under 2.5 (-115; 0) and combined Under 4.5 (+119; 1) won; Jevon Holland combined Under 6.5 (-138; 10) and solo
     Under 3.5 (-107; 8) lost. C (0.25 each): Holland assists Under 2.5 (-119; 2) won; Micah McFadden assists Over 3.5
     (-111; 1) lost. No A, so no lock. All seven were logged at the 9 am pull; at the last pull Clark's three and Holland's
     solo were still picks (3-1).
   - **The week, and to date: 52-40, +1.07 at 1 a bet, +1.85 on 40.5 at the stakes.**
   - **By grade:** A 2-2 (50%, 14% to 86%; -0.87, -0.87 at the stakes); B 38-20 (66%, 47% to 80%; +8.92, +4.46); C 12-18
     (40%, 22% to 62%; -6.98, -1.75). B is 26 points ahead of C and the ranges still overlap; A is behind B on four picks,
     which says nothing. The walk-forward gave A 69% to 76%, B 61% to 66%, C 53% to 61%: B is where it should be, C well
     under.
   - By side and market: Over assists 13-7 (65%, 40% to 84%; +2.47), Under combined 10-8 (56%, 31% to 78%; +0.62), Under
     solo 23-19 (55%, 35% to 73%; -0.34), Under assists 6-6 (50%, 24% to 76%; -1.67). All Unders 39-33 (-1.39).
   - By position: LB 31-19 (62%, 43% to 78%; +6.05), S 16-15 (52%, 31% to 72%; -2.69), CB 4-6 (40%, 16% to 71%; -3.11),
     DL 1-0 (+0.81).
   - Locks: none on Monday; 1-1 since the rebuild (-0.38). Every lock to date 18-6, +7.10 (all but these two under the old
     rules).
   - **Stakes by slate day:** Thursday 4.0 units, -1.42 (one game); Friday 9.75, +1.88; Saturday 4.75, +1.72; Sunday 19.0,
     -0.67 (largest game Cardinals at Saints, 4.5, -0.24); Monday 3.0, +0.34 (one game). No slate day lost more than 15 units.
   - For reference only: the old engine's final record is 143-121, +5.47 on 100.6 (weeks 10 to 15, closed).
3. **Calibration, the week.** 58% to 60%: said 59%, hit 40% of 30 (22% to 62%); 60% to 65%: said 62%, hit 61% of 41 (41% to
   78%); 65% to 70%: said 66%, hit 75% of 12 (44% to 92%); 70% and up: said 73%, hit 67% of 9 (33% to 89%). Overall said
   63%, hit 57%. From 60% up it said 64% and hit 65% (40-22, +8.06 at 1 a bet): the whole gap is the C band.
4. **Luck or skill (luck table, week 16 closed).** The board, no model: the Over won 57% on assists (the book's fair chance
   49%), 57% on combined (50%), 45% on solo (50%). The level ran against combined and assists Unders and with assists Overs
   and solo Unders.

   | Kind | Picks | Hit | The whole board | Lift | Beat the close |
   | --- | --- | --- | --- | --- | --- |
   | Over assists | 20 | 65% | 57% | +8 | 83% |
   | Under combined | 18 | 56% | 43% | +13 | 57% |
   | Under solo | 42 | 55% | 55% | 0 | 42% |
   | Under assists | 12 | 50% | 43% | +7 | 56% |

   **At the board's own rates these 92 bets win about 47; they won 52.** Selection added about five wins, five points,
   inside a week's shock (about 6.5). Assists Overs and combined Unders have lift, the close and the record on the same
   side, on 20 and 18 bets of one week: things to watch, not evidence. Assists Unders have lift and lost money at their
   prices. The solo Unders, nearly half the bets, hit exactly the board's rate: selection added nothing there. The close
   itself is not read until open issue 12 is settled.
5. **Conditions on trial (counted by hand from the Baseboard's picks): BB1 to BB3 and the watch, none at its count.**
   - BB1: 92 of 150 decided, +1.85 at the stakes (bar -10), likely range 40% to 72% (bar: wholly under 55%). Running; at this
     pace week 17 brings it to its count.
   - BB2: 4 of 40 A picks, 2-2 (50%; bar 60%), behind B's 66%. Running.
   - BB3: B 58 of 100, +15.4% a bet; **C 30 of 100, -23.3% a bet (bar -5% over 100)**. Running; C must make about +2.0 units
     over its next 70 bets to clear its bar.
   - The watch on B picks at under 70% of the snaps lately: 19 of 40, 13-6 (68%, 42% to 86%; bar 55%), +4.75 at 1 a bet; they
     said 67%. Clark's three are in it. The other B picks 25-14 (64%).
   - **BB4 (settings and calibration frozen; a refit with `tools/baseboard_study.py` "at the start of a season or after 300
     new graded lines", settings chosen on the earliest season only): 393 new graded lines, so its count is reached.** It
     is a permission, not a verdict: nothing in the record asks for a refit, and the new lines are one week. SL4 has the
     same clause for the second opinion. A refit during BB1's count would mix two calibrations in one trial.
6. **The misses (box score, snaps and plays faced from the stats feed, forecasts from the cards and Monday's
   `data/cache/baseboard_feats.csv`).**
   - **Monday's three were all blown (three or more over the line).** The miss from his expected count, split into plays and
     share, then rate: Holland solo (8 against 3.1; +0.7, +4.2), Holland combined (10 against 5.0; +1.2, +3.8), McFadden
     assists (1 against 4.2; +0.3, -3.5). **The rate was the larger part of all three;** why cannot be shown.
   - The Giants' defence faced 57 plays against 53 forecast, the Lions' 40 against 49. Holland played 100% of the snaps
     against 87%, McFadden 100% against 100%, Clark 54% against 55%.
   - Clark's three wins: his share was right and his defence faced nine plays fewer. With the true plays and share his
     combined number is 2.8 on a line of 4.5, so the fewer plays helped and did not decide.
   - **The week's 40 losses: 15 within one tackle, 13 by two, 12 by three or more.** With the true plays and snap share in
     the card's own sum, the count was already on the losing side for 18 of the 40, against 7 of the 52 wins: volume and
     role explain about half of the losses, the rate the rest.
   - Plays faced missed by 8.1 (root mean square, 27 teams with a pick; the plays model says 7.5) and by +0.6 on average: no
     lean. Snap share: 11 of 63 players were 15 or more points from the forecast.
7. **Open issues 1 to 6:** (1) +0.0027 on 393 lines, +1.85 on 40.5 staked; no information yet. (2) The Baseboard gives the
   Over 48% on combined (book 50%, it won 56%), 44% on solo (50%, 44%) and 52% on assists (50%, 58%): right side of the book
   on solo and assists, wrong on combined, which is where it trails. (3) B 38-20 over C 12-18; A 2-2. (4) Linemen: no bet on
   Monday, 1-0 to date. (5) Next man up: no pick on Monday; nothing since Hansen. (6) Overs: all assists, 13-7.
8. **What changed:** nothing; rule changes are the owner's. The daily's one protocol flag is unchanged (role shift "a
   candidate again"; the full test of 2026-12-07 did not agree, P3). **For the owner:**
   - (a) **Open issue 32(a), the defect, is still open:** a ruled-out player can still be a staked pick. It cost nothing in
     week 16 (Monday's three players had no status). Week 17's statuses are still moving: the 10:16 UTC file lists 49 players
     out and 2 doubtful, the scratch daily four hours later 5 and 6 (why is not in the data read here), so check the picks
     against the list after Thursday's pulls.
   - (b) **BB4's refit count is reached** (point 5): refit now, or leave the calibration alone until BB1 is read at 150.
   - (c) C is the weak band, 70 bets from its bar; one week does not move the rule.
   - (d) Rows for BB1 to BB3 and the low-share watch are still missing from the weekly log, and `rebuild.watches` in
     results.json still counts the old H, E and S rules on the Baseboard's picks (it now reads "holds" and "read it now" on
     two of them): not to be read (BB5).
   - (e) **The alternate solo lines experiment (changelog 2026-12-27), settled on the official box score; nothing moved
     from Monday's first look.** Legs graded 9.8 or better: 481 of 485 hit (99.2%; said 99.1%). The four misses are three
     players of 106 player-sides (Byard twice, Watts, Dean), about one in 35: inside the one-in-thirty test, but narrowly
     once a player counts once. By band the Unders hit 84% (said 84%), 72% (73%), 77% (64%) and 66% (54%) from 8.0 down to
     5.0, the Overs 83% (83%), 72% (73%), 66% (64%) and 58% (55%). One week; the entry asks for a few.

   Watch in week 17 (Ravens at Bengals, Thursday 7:15 pm; the rest Sunday): BB1 reaching 150; the first A picks since Sunday;
   whether C keeps losing; combined, the one market where the Baseboard trails; and that no pick is on a player ruled out.

**Friday to Sunday (written Monday 2026-12-28, 8:40 am MST). Fourteen games (three on Friday, two on Saturday, nine on
Sunday); Monday's game (Giants at Lions) is added on Tuesday and has no pick yet. 45-31 (59%, likely range 42% to 75%):
+4.32 units at 1 a bet, +2.93 on 33.5 staked; the win chance said 62%. A 2-2, B 32-14, C 11-15. To date the Baseboard is
48-37, +1.51 on 37.5 staked, and +0.0017 better than the book on 372 lines: one week, not distinguishable from nothing.
B carried it; C lost; A has four picks, the first of 40. Two parts looked like selection (assists Overs 12-6 on the
slate, combined Unders 8-6 on a board that ran Over); the solo Unders, the largest part, hit at the board's own rate. No
condition reached its count, no slate day lost 15 units (the worst, Sunday, -0.67 on 19.0), no new defect; open issue 32
still stands.** Grading had landed: `data/weekly_five.md` generated 2026-12-28 10:16 UTC, nine hours after the last
Sunday kickoff (Jaguars at Cowboys, 01:20 UTC). Checked against a scratch daily (results.json; Python 3.13 venv with
`requirements.txt`): its weekly log is the repo's, line for line, and no bet was changed by a stat correction. 90 rows
logged in the week, 85 counted bets (five were a second line of the same bet).

1. **The Baseboard against the market since week 16: 372 lines, book 0.6862, Baseboard 0.6845: better than the book by
   0.0017** (one week, so the log gives no give or take; with games as the unit, my count, it is about 0.009, five times the
   margin). By market, 124 lines each: assists +0.0059, solo +0.0059, combined -0.0069. Friday to Sunday alone: +0.0038 on
   342 lines, after Thursday's -0.0232 on 30. **Not distinguishable from nothing, in any market.**
2. **The record.**
   - **To date: 48-37 (56%, 39% to 72%), +0.48 at 1 a bet, +1.51 on 37.5 at the stakes (+4.0%); the chance said 63%.**
   - **By grade, to date** (Friday to Sunday in brackets): A 2-2 (50%, 14% to 86%; -0.87 at 1 a bet) [2-2]; B 35-18 (66%,
     47% to 81%; +8.17, +4.09 at the stakes) [32-14, +10.01]; C 11-17 (39%, 21% to 62%; -6.83, -1.71 at the stakes)
     [11-15, -4.83]. B is ahead of C by 27 points, though the ranges still overlap; A is behind B on four picks, which says
     nothing. The walk-forward gave A 69% to 76%, B 61% to 66%, C 53% to 61%: B is where it should be, C well under.
   - The four A picks (1 unit): Josh Metellus assists Over 1.5 (-195; 2) and Mack Wilson Sr. solo Under 4.5 (-161; 2) won;
     Julian Blackmon solo Under 3.5 (-171; 5) and Quay Walker solo Under 4.5 (-144; 6) lost.
   - By side and market, to date: Over assists 13-6 (68%, 42% to 86%; +3.47), Under combined 9-7 (56%, 31% to 79%;
     +0.43), Under solo 22-18 (55%, 35% to 73%; -0.21), Under assists 4-6 (40%, 16% to 71%; -3.20). Friday to Sunday:
     12-6 (+2.80), 8-6 (+0.60), 21-15 (+2.13), 4-4 (-1.20).
   - By position, to date: LB 31-18 (63%, 44% to 79%; +7.05), S 12-13 (48%; -4.28), CB 4-6 (40%; -3.11), DL 1-0 (+0.81).
     Friday to Sunday: LB 29-15, S 11-11, CB 4-5, DL 1-0.
   - Locks: 1-1 (Wilson won, Blackmon lost), -0.38. Metellus and Walker were A picks that were no longer picks at the last
     pull, so they were bets and not locks. Every lock to date 18-6, +7.10 (all but these two under the old rules).
   - **Stakes by slate day:** Friday 9.75 units, 15-8, +1.88 (largest game Rams at Seahawks, 4.5, +1.49); Saturday 4.75,
     9-3, +1.72 (Commanders at Vikings, 2.75, +0.19); Sunday 19.0, 21-20, -0.67 (Cardinals at Saints, 4.5, -0.24; the worst
     was Titans at Raiders, 0-4, -2.00 on 2.0). No slate day lost more than 15 units.
   - For reference only: the old engine's final record is 143-121, +5.47 on 100.6 (weeks 10 to 15, closed).
3. **Calibration, to date.** 58% to 60%: said 59%, hit 39% of 28 (21% to 62%); 60% to 65%: said 62%, hit 63% of 38 (42% to
   80%); 65% to 70%: said 66%, hit 70% of 10 (37% to 90%); 70% and up: said 73%, hit 67% of 9 (33% to 89%; 6-0 since
   Thursday's three Hansen losses). Overall said 63%, hit 56%. From 60% up it said 64% and hit 65%: the whole gap is the C
   band.
4. **Luck or skill (luck table, week 16 so far).** The board, no model: the Over won 58% on assists (the book's fair chance
   49%), 58% on combined (50%), 46% on solo (50%). So the level ran against combined and assists Unders and with assists
   Overs and solo Unders.

   | Kind | Picks | Hit | The whole board | Lift | Beat the close |
   | --- | --- | --- | --- | --- | --- |
   | Over assists | 19 | 68% | 58% | +10 | 82% |
   | Under combined | 16 | 56% | 42% | +14 | 50% |
   | Under solo | 40 | 55% | 54% | +1 | 38% |
   | Under assists | 10 | 40% | 42% | -2 | 43% |

   **At the board's own rates these 85 bets win about 44; they won 48.** So most of the record is the market's level, and
   selection added about four wins, five points, inside a week's shock (about 6.5). **Assists Overs are the one kind where
   lift, the close and the record agree**: 19 bets of one week, a thing to watch and not yet evidence. Combined Unders have
   the lift and the record and an even close. The solo Unders, nearly half the bets, added nothing to the board's rate. The
   close itself is not read until open issue 12 is settled.
5. **Conditions on trial (counted by hand from the Baseboard's picks): none at its count.**
   - BB1: 85 of 150 decided, +1.51 at the stakes (bar -10), likely range 39% to 72% (bar: wholly under 55%). Running.
   - BB2: 4 of 40 A picks, 2-2 (50%; bar 60%), behind B's 66%. Running. At four or five a week it is not read this season
     without a playoff run: about nine more weeks of picks.
   - BB3: B 53 of 100, +15.4% a bet; **C 28 of 100, -24.4% a bet (bar -5% over 100)**. Running; C must make about +1.8
     units over its next 72 bets to clear its bar.
   - The watch on B picks at under 70% of the snaps lately: 16 of 40, 10-6 (62%, 36% to 83%; bar 55%), +2.00 at 1 a bet;
     they said 67%. The other B picks 25-12 (68%).
6. **The misses, Friday to Sunday (31; box score, snaps and plays faced from the stats feed, forecasts from the cards):** 12
   within one tackle, 11 by two, 8 by three or more.
   - **The eight blown ones, the miss over his expected count split into plays and share, then rate:** Christian Benford
     combined (9 on 4.5; +0.2, +5.2), Kevin Byard solo (8 on 3.5; +0.5, +4.3), Blake Cashman solo (9 on 4.5; +0.8, +3.9),
     Ernest Jones combined (13 on 9.5; -0.9, +5.6), Nakobe Dean solo (9 on 5.5; -0.5, +4.4), Xavier Watts solo (7 on 3.5;
     +0.7, +3.1), Justin Strnad solo (5 on 2.5; +0.8, +1.9), Dre Greenlaw solo (6 on 3.5; +1.1, +1.6). **The rate was the
     larger part of all eight:** more tackles per play on the field than his history. Why he made them cannot be shown.
   - **The near ones were more often volume.** With the true plays faced and the true snap share put into the card's own
     sum, the expected count was already on the losing side of the line for about 16 of the 31 losses, against 7 of the 45
     wins.
   - Plays faced missed by 8.3 on the week's 25 teams with a pick (the plays model says 7.5) and by +0.8 on average, so
     no lean. The big ones: the Jets faced 29 against 50 (it took two assists Overs, Azareye'h Thomas and Dane Belton), the Patriots 67
     against 51, the Browns 66 against 51 (both Quincy Williams losses), the Falcons 62 against 51, the Titans 64 against 53.
   - Snap share: nine players were 15 or more points from the forecast. Trey Amos played 24% against 96% and lost his Over;
     why is not in the data read here. **Kaden Elliss, 100% against 59% (19% in his last game), won two of three Unders and
     Dante Trader Jr., 89% against 64%, two of three:** the Hansen error of Thursday again, without the cost.
   - The two A losses: Blackmon played 98% (forecast 96%) of 45 plays (49), Walker 100% of 46 (51). Role and plays were as
     forecast or lower; both misses are the rate.
7. **Open issues 1 to 6:** (1) +0.0017 on 372 lines, +1.51 on 37.5 staked; no information yet. (2) The Baseboard gives the
   Over 48% on combined (book 50%, it won 56%), 44% on solo (50%, 45%) and 52% on assists (50%, 59%): right side of the
   book on solo and assists, wrong on combined, which is where it trails. (3) B 35-18 over C 11-17; A 2-2. (4) Linemen: one
   bet, won (Jeffery Simmons assists Over 1.5; 7). (5) Next man up: no pick since Hansen carried the flag. (6) Overs: all
   assists, 13-6, the week's best kind.
8. **What changed:** nothing; rule changes are the owner's. The daily's one protocol flag is unchanged (role shift "a
   candidate again"; the full test of 2026-12-07 did not agree, P3). **For the owner:**
   - (a) Open issue 32(a) is still open: a ruled-out player can still be a staked pick. It has cost nothing (none of the 85
     bets was on a player listed out or doubtful in this morning's file), and tonight's game is the next chance for it to.
   - (b) C is the weak band. Its bar is 72 bets away; one week does not move the rule.
   - (c) Rows for BB1 to BB3 and the low-share watch are still missing from the weekly log.
   - (d) **The alternate solo lines experiment (changelog 2026-12-27), a first look; Tuesday's close can settle it.** Legs
     graded 9.8 or better: 481 of 485 hit (said 99%), and the near-sure five all hit. Unders said 84% hit 84% (117 at 8.0
     to 9.0), 73% / 72% (89 at 7.0 to 8.0); Overs 83% / 83% (76) and 73% / 72% (76). Most of the top band is several lines on
     the same player (75 players on the Under side), so the 485 are far fewer than they look. The four misses: Byard Under
     6.5 and 7.5 (8), Watts Under 6.5 (7), Jamel Dean Over 0.5 (0).

   Watch tonight (Giants at Lions, 7:15 pm): the first pull is at 9 am, so no pick is up yet; any A pick; whether C keeps
   losing; and that no pick is on a player ruled out.

**Thursday's slate (written Friday 2026-12-25, 8:40 am MST). One game, Texans 17, Eagles 13 (Thursday 7:15 pm): the
Baseboard's first graded picks. 3-6: -3.84 units at 1 a bet, -1.42 on 4.0 staked; the win chance said 65%. B 3-4, C 0-2,
no A, so no lock. Nine bets from one game mean nothing about the model yet. Three of the six losses are one player, Jake
Hansen (B, B, B, -1.50 at the stakes): the Baseboard had him on the field for 47% of the plays and he played all 59.
ONE DEFECT, for the owner's session (open issue 32): the Baseboard never reads a player's status, so a player ruled out
stays a staked pick, which the site says never happens; no ruled-out player is among this week's picks. The same step
drops the old guard on Unders for a backup standing in for an absent regular (E7), which refused all three Hansen lines.
No condition met; no slate day lost 15 units.** Grading had landed: `data/weekly_five.md` generated 2026-12-25 10:16 UTC,
nine hours after kickoff (01:15 UTC). Checked against a scratch daily (results.json): its weekly log is the repo's, line
for line, and the nine results, settled on ESPN's final, match the stats feed's box score. Eighteen picks are pending on
today's three games.

1. **The Baseboard against the market since week 16: 30 lines, book 0.7405, Baseboard 0.7637: worse than the book by
   0.0232** (one week, so no give or take). Assists -0.0247, combined -0.0230, solo -0.0219, 10 lines each. **Not
   distinguishable from nothing: one game.** Hansen's three lines cost 2.04 of log-loss between them, more than the whole
   deficit (0.70); the other 27 lines read +0.050 in the Baseboard's favour (a cut made after looking).
2. **The record, for the slate and to date (the same nine bets): 3-6 (33%, likely range 11% to 67%), -3.84 at 1 a bet,
   -1.42 on 4.0 at the stakes.**
   - By pick, the actual in brackets. B (0.5 each): Jeremiah Trotter Jr. solo Under 6.5 (-151; 1) and combined Under 11.5
     (-121; 2), Jalen Pitre assists Over 1.5 (-149; 2) won; Jake Hansen combined Under 7.5 (-149; 9), solo Under 3.5
     (-139; 5) and assists Under 3.5 (-105; 4), Cooper DeJean solo Under 3.5 (-152; 4) lost. C (0.25 each): Andrew Mukuba
     assists Under 2.5 (-128; 5), Reed Blankenship solo Under 3.5 (-147; 4) lost. All at DraftKings.
   - By grade: A none; B 3-4 (43%, 15% to 76%; -1.84 at 1 a bet, -0.92 at the stakes); C 0-2 (0% to 66%; -2.00, -0.50).
     B is ahead of C and the ranges overlap almost entirely. The walk-forward gave A 69% to 76%, B 61% to 66%, C 53% to 61%.
     No A among the week's 27 picks so far, today's 18 included; the study expects about five a week.
   - By side and market: Under solo 1-3 (-2.34), Under combined 1-1 (-0.17), Under assists 0-2 (-2.00), Over assists 1-0
     (+0.67). By position: LB 2-3 (-1.51), S 1-2 (-1.33), CB 0-1 (-1.00), DL none. Locks: none.
   - Nine bets on six players: Hansen carried three and Trotter two.
   - **Stakes by slate day:** Thursday 4.0 units, all on its one game, -1.42. No slate day lost more than 15 units.
   - For reference only: the old engine's final record is 143-121, +5.47 on 100.6 (weeks 10 to 15, closed).
3. **Calibration:** said 65%, hit 33%. 58% to 60%: said 59%, 0 of 2; 60% to 65%: said 62%, 3 of 4; 70% and up: said 75%,
   0 of 3 (all Hansen). Too few to read.
4. **Luck or skill (luck table):** Unders 8 picks hit 25% where 45% of 30 lines went Under: lift -20, beat the close 29%,
   "we picked badly"; Overs 1 of 1 where 57% went Over. By kind: solo Unders 25% against a board of 50%, assists Unders 0
   of 2 against 30%, combined Unders 1 of 2 against 50%. **The board, no model: the Over won 50% on solo (the book's fair
   chance 52%), 50% on combined (50%), 70% on assists (50%), 10 lines each.** So the solo and combined boards were level
   and the losses there were selection; the assists board ran Over by twenty points and took the two assists Unders with
   it. Lift, the close and the record agree against the Unders, on eight bets from one game: no evidence yet.
5. **Conditions on trial (counted by hand from the Baseboard's picks): none at its count.**
   - BB1: 9 of 150 decided, -1.42 at the stakes (bar -10), likely range 11% to 67% (bar: wholly under 55%).
   - BB2: 0 of 40 A picks.
   - BB3: B 7 of 100, -26% a bet; C 2 of 100, both lost (bar -5% over 100).
   - The watch on B picks at under 70% of the snaps lately: **3 of 40, 0-3**, all Hansen (47%).
6. **The misses (six; box score and snaps from the stats feed, forecasts from the cards and
   `data/cache/baseboard_feats.csv`):** three within one tackle (Hansen assists, DeJean, Blankenship), two by two (Hansen
   combined and solo), one blown (Mukuba).
   - **Plays faced was not the cause:** the Texans' defence faced 45 (28 carries, 14 completions, 3 sacks) against 47.5
     forecast, the Eagles' 53 (37, 16, 0) against 51.2.
   - **Hansen: his snap share.** 59 of 59 snaps against 47%. At his own rate, on the plays there were, a full share gives
     7.4 combined, 3.3 solo and 4.1 assists against the 3.7, 1.6 and 2.1 expected: about 70% of the combined miss, half of
     the solo and all of the assists; the rest was his rate. **It was in the data before the first pull:** the morning file
     of 12-24 (10:17 UTC) had him the listed starter, practising in full, with Henry To'oTo'o (75% of the snaps in his last
     game) out. The Baseboard reads past snap shares only, and his last game (week 12, before four weeks away) was 29%.
     The old engine's number for him that day was 4.8 combined, also low.
   - **Mukuba, 5 assists on 2.5: his rate.** 100% of the snaps against 98%, the plays as forecast; the three pieces with the
     true snaps give 2.1.
   - DeJean (99% against 92%; the pieces give 3.5 solo) and Blankenship (93% against 81%; 3.5) landed half a tackle over.
   - The other way round: **both Trotter wins came from a missed snap share too.** 18 of 68 snaps (26%) against 82%
     expected, listed questionable; why he played so little is not in the data read here. So five of the nine bets were
     settled by a snap share the model had wrong, three against it and two for it.
7. **Open issues 1 to 6:** (1) the Baseboard starts at -0.0232 on 30 lines and -1.42 on 4.0 staked; no information. (2)
   Eight of nine picks were Unders on a board level on solo and combined and Over on assists. (3) B 3-4, C 0-2, no A. (4)
   Linemen: no graded pick; Jeffery Simmons assists Over is pending. (5) **Next man up: the slate's story;** three Unders
   on a flagged stand-in, all lost (open issue 32). (6) Overs: one assists Over, won.
8. **What changed:** nothing; rule changes are the owner's. The daily's one protocol flag is unchanged (role shift "a
   candidate again"; the full test of 2026-12-07 did not agree, P3). **For the owner:**
   - (a) Open issue 32: a ruled-out player must stop being a pick. That part is a defect, to fix before Sunday.
   - (b) Whether the Baseboard should pass an Under on a next man up, or lift his snap share, is a rule. It needs the
     walk-forward first (`tools/baseboard_study.py` never split those rows out); one player's three bets are not evidence.
   - (c) Rows for BB1 to BB3 and the low-share watch are still missing from the weekly log, and the Baseboard's own
     `watches` in results.json still holds the old engine's H and E rules, counting its B and C picks.

   Watch today and Sunday: the 18 pending picks (7.25 units; Rams at Seahawks 4.0 of it, on ten picks, three of them
   Nate Landman Unders at 65% of the snaps, so B picks for the low-share watch); none of the 18 is on a player flagged next
   man up or ruled out as of this morning. Then the first A pick, and whether the margin turns once there is more than a game.

### Week 15, opened Friday 2026-12-18 with Thursday's slate, Saturday and Sunday added Monday 2026-12-21, closed Tuesday 2026-12-22 (standing post-mortem; measures only, nothing changed)

**The week closed: Monday night (written Tuesday 2026-12-22, 8:50 am MST). Patriots at Chiefs, and the Slammer's first
two picks, both lost by one tackle: Nick Bolton solo Under 4.5 (B; 5) and Kevin Byard solo Under 3.5 (C; 4). 0-2, -2.00
at 1 a bet, -0.75 on 0.75 staked; two bets say nothing about the Slammer. Week 15 closed 20-23 (47%), -4.79 at 1 a bet,
-2.06 on 18.0 staked: the engine's own picks 20-21 (-1.31 on 17.25), the Slammer's 0-2 (-0.75 on 0.75). The scoreboard
since week 10 is +0.0016 (give or take 0.0014; t +1.1): still not distinguishable from nothing. TWO DEFECTS IN THE
MEASUREMENT, both from the change of model, neither in a pick, grade or stake, and both to grow from Thursday's game
on: (1) "Since the engine" has no last week, so the Slammer's picks count in the old engine's record and conditions
(open issue 30); (2) the line log now holds the Slammer's count, which the scoreboard prices through the old engine's
blend, so the "Engine" row is becoming neither model (open issue 31). No condition met, no slate day lost 15 units.**
Grading had landed: `data/weekly_five.md` generated 2026-12-22 10:16 UTC, nine hours after kickoff (01:15 UTC). Four
pulls priced the game (15:00 UTC under the engine; 16:58, 19:00 and 00:15 UTC under the Slammer): 36 closing lines on 12
players. Checked against a scratch daily (Python 3.13 venv with `requirements.txt`): its weekly log is the repo's, line
for line.

1. **Scoreboard since week 10 (out of sample), as logged: 2,342 lines, book 0.6837, model alone 0.6891, engine 0.6821:
   better than the book by 0.0016, give or take 0.0014 (t +1.1).** Week 15 closed (426 lines): +0.0045. By market since
   week 10: assists +0.0054 (give or take 0.0020; 804), combined +0.0010 (0.0014; 759), solo -0.0017 (0.0027; 779). Not
   distinguishable from nothing overall; assists ahead by over two give-or-takes. Background, in-sample: all weeks
   +0.0046 (give or take 0.0016; t +2.9) on 5,153 lines.
   **Monday's 36 lines in that figure are not the engine's** (open issue 31). Rebuilt here with the engine's own numbers
   for them (logged at 15:00 UTC, commit 0a20fc6; my rebuild matches 2,336 of the 2,342 lines): +0.0019 (give or take
   0.0015; t +1.2) against +0.0016 as logged, so the verdict is the same. Log-loss on the 36 (book 0.7132): the engine's
   own chance 0.7038, the Slammer's calibrated chance 0.7073, the logged mixture 0.7214. Both models beat the book on
   the game and the mixture lost to it. One game is no evidence for either. The engine's own final read is therefore
   about +0.0018 (t +1.2) over six weeks: never shown to beat the book, never shown not to.
2. **The record.** Monday 0-2. Bolton solo Under 4.5 (-134, DraftKings; B, 0.5; the Slammer expected 3.7, win chance
   61%) lost with 11 combined, 5 solo, 6 assists. Byard solo Under 3.5 (-130, DraftKings; C, 0.25; expected 3.0, 60%)
   lost with 4 combined, 4 solo. No A, so no lock.
   - **The Slammer to date: 0-2, -0.75 on 0.75 staked.** They are week 15 picks and `config.SLAMMER_LIVE` starts at week
     16, so "Since the rebuild" reads "No pick graded yet" and SL1's first 150 do not include them.
   - **Since the engine, as logged: 143-123 (54%, likely range 46% to 62%), +10.35 at 1 a bet (+3.9%), +4.72 on 101.3
     staked (+4.7%); the win chance said 58%.** A 17-12 (59%, 40% to 75%; -0.12), B 34-21 (62%, 48% to 74%; +8.61), C
     92-90 (51%, 42% to 60%; +1.85). B ahead of C, A behind B, all ranges overlapping. The replays gave A 75%, B 66%,
     combined-Under C 59%. **The engine's own picks, its final record (weeks 10 to 15): 143-121, +12.35 at 1 a bet,
     +5.47 on 100.6 staked; A 17-12, B 34-20, C 92-89.**
   - Side and market, as logged: Under solo 73-59 (+5.07), Under combined 31-23 (+7.09), Under assists 12-12 (-0.35),
     Over assists 17-16 (+2.07), Over solo 6-9 (-3.18), Over combined 4-4 (-0.35). Position: LB 72-64 (+2.11), S 34-26
     (+8.27), CB 29-23 (+2.58), DL 8-10 (-2.62).
   - Combined-Under C picks (H2, from week 13): none on Monday; 16-15 (52%, 34% to 69%; 31 of 40). H3 8-6 (57%, 31% to
     80%). H4 5-5 (50%, 22% to 78%). Assists picks since the engine 29-28.
   - Locks: none on Monday. 7-1 since the engine; 17-5 to date, +7.48.
   - Sleepers: none (off under the Slammer). Final since frozen: 56-46, -5.15; solo Unders 34-24, combined Overs 22-22.
   - **The C leans: none counted on Monday** (the Slammer makes none). Final since 2026-11-24: 100-85, +5.68. By kind:
     **assists Unders 38-23 (+10.98)**, assists Overs 3-2 (+0.48), solo Unders 35-31 (+4.05), combined Unders 5-5
     (-1.16), solo Overs 17-16 (-2.87), combined Overs 2-8 (-5.80). Week 15 22-8 (+13.35). For the record: the engine
     had logged two leans on this game at 15:00 UTC, taken out of `data/leans.csv` by the rebuild's commit: Craig
     Woodson solo Over 2.5 (4) and Christian Elliss solo Over 3.5 (5). Both would have won; not counted.
   - **Stakes by slate day, week 15:** Thursday 1.25 (-1.25), Saturday 2.25 (-0.35), Sunday 13.75 (+0.29), Monday 0.75 on
     its one game (-0.75). No slate day lost more than 15 units.
3. **Calibration since the engine, as logged (266 bets, the Slammer's two among them).** The win chance said 47 / 52 / 57
   / 62 / 67 / 73% and hit 41 / 57 / 61 / 53 / 53 / 55% (41 / 65 / 56 / 59 / 34 / 11); overall said 58%, hit 54%. The
   model's own chance said 51 / 58 / 63 / 67 / 75 / 84% and hit 40 / 56 / 58 / 53 / 61 / 33% (43 / 41 / 53 / 59 / 64 / 6);
   overall said 64%, hit 54%. The engine ends four points high on the win chance and ten on its own, the gap at 60% and
   above (open issue 24a). The Slammer's bands start at 58%, where the engine stopped ordering: watch that first.
4. **Luck or skill (luck table, week 15 closed):** Unders 35 picks hit 49% where 45% of 432 lines went Under: lift +4,
   beat the close 42%, "nothing added"; Overs 8 picks hit 38% where 52% went Over: lift -14, beat the close 80%, "we
   picked badly". **The board, no model (week 15): the Over won 54% on solo (the book's fair chance 49%), 56% on combined
   (49%), 45% on assists (50%).** Monday's board alone ran Over in every market: solo 58% (fair 48%), combined 67% (50%),
   assists 75% (47%), 12 lines each. So Monday's two Unders lost with the board, and over the week the tackle markets'
   level cost the Unders five to seven points; selection gave back about four. No kind of pick has lift, the close and
   the record agreeing; the close is not read until open issue 12 is settled.
5. **Conditions on trial** (weekly log). Nothing newly at its count.
   - The engine's: H1 A 29 of 30, 17-12, running; H1 B 27-13 at 40, holds; H1 C and the unflagged solo Unders, applied
     2026-11-24; H2 31 of 40, 16-15, running; H3 14 of 40, 8-6, running; H4 10 of 40, 5-5, running; E4 28 of 30, 17-11;
     E5 7-1; E6 18-22 and S3, "read it now" (E6's candidate was in effect since 11-24; S3 not met: +4.7% a unit staked
     against +3.9% at one size); E2 holds (+0.0016, give or take 0.0028). **The engine makes no more picks, so H1 A, H2,
     H3 and H4 stop where they are and can no longer be read. Any count that moves from here is the Slammer's (open issue
     30): do not act on it.** Monday's note that H1 A was "one pick away" is overtaken.
   - **The Slammer's (SL1 to SL4): 0 of 150 from week 16.** The daily does not count them: "Since the rebuild" gives a
     record by week and grade, and no line for SL1's -10 units and 55%, or SL2's -5% a band.
6. **Candidates in the shadow, since week 10** (2,342 lines, 6 weeks, Monday's lines on the Slammer's count): the flat
   weight of 0.5 +0.0003 (give or take 0.0001; t +1.9; the same t on the engine's own numbers), five of six weeks
   positive or level but under R6's two standard errors; the centred combined gap -0.0001 (t -0.2); the solo level for
   lined players -0.0004 (t -1.6). None adopted. They amend an engine that no longer picks.
7. **The misses (two; box scores from the grading and the stats feed, snaps from the stats feed, projections as of the
   pre-kickoff run):** both within one tackle, none blown. **Bolton, 5 solo on 4.5:** 76 snaps (100%) against about 62
   expected (96% of 64), 23% more, worth about 0.9 of the 1.3 solo over the Slammer's number: at the expected snaps his
   rate gives about 4, under the line. The Chiefs' defence was on the field 76 snaps against 64 expected, which nothing forecasts (pitfall: plays
   faced). **Byard, 4 solo on 3.5:** 65 snaps (98%) against about 60 (95% of 63), 8% more, worth about 0.25 of the 1.0
   over; the rest cannot be shown. Neither had a role flag.
8. **Internal validation** (scratch daily, 34,958 games, 830 projections for week 16; level for lined players combined
   1.010, assists 1.036; the Slammer trained on 19,528 lined rows). This tests the old projection, which now only fills
   the card; **nothing in the daily validates the Slammer's count or its calibration out of sample.** Final projection
   against the factor model, deviance: 2024 1.4055 against 1.4420, 2025 1.3420 against 1.3926, 2026 1.3189 against 1.3757;
   overall -0.0473 (t -12.7), regulars -0.0182 (t -4.2). Regulars' bias +0.021 overall, +0.143 in 2026. **Protocol flag,
   unchanged: "role-shift factors: a candidate again"** (regulars -0.0323, t -2.20 on 428); the full test of 2026-12-07 did
   not agree (P3): stays out. No factor "hurts". Tails 5.2% below the 5th percentile, 4.8% above the 95th.
9. **Open issues 1 to 6:** (1) the engine closes at about +0.0018 (t +1.2) and +5.47 on 100.6 staked; the Slammer's live
   test starts at week 16. (2) the board ran Over in all three markets on Monday and both Unders lost; the Slammer is as
   Under-leaning by rule (SL3: no tackle Over). (3) the engine's grades never ordered: A 17-12 behind B 34-20. (4)
   linemen: no bet; DL 8-10. (5) next man up: no pick. (6) Overs: none on Monday.
10. **What changed:** nothing; rule changes are the owner's. **For the owner, before Thursday 2026-12-24's game (Texans
    at Eagles, 6:15 pm):** (a) open issue 30, end "Since the engine" where the Slammer starts; (b) open issue 31, keep the
    Slammer's calibrated chance as its own column and score that against the book, or the new model will have no
    scoreboard; (c) say whether Monday's 0-2 counts for the Slammer (as coded it does not, and it sits in the engine's
    record); (d) this scheduled task's instructions still describe the engine's rules (flags, C leans, H1 to H3, the
    assists decision); they need rewriting for SL1 to SL4.

    Watch in week 16: the first full Slammer slate; its record under "Since the rebuild" only; whether A beats B beats C;
    units staked a day (the study expects about 60 picks a week, more than the engine's 41 in week 15).

**Saturday and Sunday (written Monday 2026-12-21, 8:40 am MST). Two games on Saturday (Seahawks at Eagles, Bears at
Bills) and twelve on Sunday; Monday's game (Patriots at Chiefs) is added on Tuesday. 20-19: -0.79 units at 1 a bet,
-0.06 on 16.0 staked. A 3-1 (Dee Winters, the week's one lock, won), B 6-7 (H4's first Stack B picks 5-5), H2's
combined-Under C picks 8-7, H3's assists-Over C picks 3-4. The staked list broke even while the unstaked C leans went
22-8 (+13.35), most of it assists Unders (11-4) on an assists board that ran Under 58%: the market's level, not
selection. The combined-Under picks went 8-7 on a combined board that ran Over 56%: that part was selection. The
scoreboard since week 10 is +0.0017 (give or take 0.0015; t +1.2), its best read yet and still not distinguishable
from nothing. **H1's A count is 29 of 30 at 17-12: one more A pick reads it, and even a win (18-12, 60%) leaves A
behind B (34-20, 63%), so the read will most likely say "back to the sleeper rule" (the owner's decision then).** The
flat weight of 0.5 in the shadow fell back to t +1.5: it no longer meets R6's bar (it did on Friday). No slate day
lost 15 units, no defect.** Grading had landed: `data/weekly_five.md` generated 2026-12-21 10:16 UTC, nine hours after
the last Sunday kickoff (Lions at Vikings, 01:20 UTC). Picks were logged from pulls on Saturday (15:00, 19:00 UTC),
Sunday (02:00, 10:16, 16:00, 17:01 UTC); the last pull read lines at 00:20 UTC on Monday. Checked against a scratch
daily (results.json, backtest.json; Python 3.13 venv with `requirements.txt`): every figure below matches the weekly
log.

1. **Scoreboard since week 10 (out of sample): 2,306 lines, book 0.6832, model alone 0.6885, engine 0.6815: the
   engine is better than the book by 0.0017, give or take 0.0015 (t +1.2).** Week 15 (390 lines): +0.0057, the second
   good week running (week 14 +0.0063); the model alone (0.6906) beat the book too (0.6910). By market since week 10:
   assists +0.0049 (give or take 0.0017; 792), combined +0.0011 (0.0014; 747), solo -0.0010 (0.0029; 767). Not
   distinguishable from nothing overall; assists about three give-or-takes ahead, solo inside one behind. E2 holds
   (+0.0017; the weekly log's E2 row gives 0.0030 as its give or take). Background, in-sample: all weeks +0.0047
   (give or take 0.0016; t +3.0) on 5,117 lines.
2. **The record.** Saturday 3-3 (-0.16 at 1 a bet, -0.35 at the stakes), Sunday 17-16 (-0.63, +0.29). By pick, the
   actual in brackets:
   - A (1): Quincy Williams solo Under 4.5 (-154; 4), Keisean Nixon 3.5 (-135; 3), **Dee Winters 3.5 (-175; 2; the
     lock, model 77%)** won; Jeremy Reaves 4.5 (-124; 5) lost.
   - B on a flagged line, the engine's pick (0.5): Jacob Parrish solo Under 3.5 (+115; 2) won; Jeremiah Trotter Jr.
     6.5 (-140; 11) and Chau Smith-Wade 2.5 (-118; 3) lost.
   - **H4 Stack B (0.5), the first ten:** Tyrel Dodson 4.5 (-148; 3), Jihaad Campbell 4.5 (-135; 4), Cedric Gray 4.5
     (-125; 4), A.J. Terrell 3.5 (-157; 3), Jamien Sherwood 4.5 (-155; 3) won; Jalen Carter 1.5 (-155; 2), Zakee
     Wheatley 4.5 (-180; 5), Micah McFadden 4.5 (-121; 6), Bryce Boettcher 3.5 (-139; 5), Shemar James 3.5 (-140; 4)
     lost. 5-5, -1.50 at 1 a bet, -0.75 at the stakes.
   - H2 combined Unders (0.25): Dillon Thieneman 7.5 (+115; 5), T.J. Edwards 6.5 (-105; 5), Bobby Okereke 7.5 (+103;
     6), Tyrel Dodson 7.5 (+115; 5), Zakee Wheatley 6.5 (+106; 6), CJ Allen 8.5 (-104; 4), Cedric Gray 8.5 (+110; 7),
     Dee Winters 5.5 (-130; 3) won; Trotter 10.5 (+108; 16), Chau Smith-Wade 4.5 (-140; 5), Boettcher 7.5 (+115; 8),
     McFadden 8.5 (-110; 9), Zaire Franklin 6.5 (+115; 8), Easton Mascarenas-Arnold 8.5 (-122; 9), Shemar James 6.5
     (-115; 8) lost. 8-7, +1.17 at 1 a bet, +0.29 at the stakes.
   - H3 assists Overs (0.25): Payton Wilson 3.5 (+113; 6), Calen Bullock 1.5 (+152; 4), Quinnen Williams 1.5 (-128;
     2) won; Montaric Brown 0.5 (+124; 0), David Bailey 1.5 (+115; 1), Brandon Stephens 0.5 (-122; 0), Trent McDuffie
     1.5 (+183; 0) lost. 3-4, -0.57 at 1 a bet, -0.14 at the stakes.
   By grade on the two days: A 3-1 (+0.96), B 6-7 (-2.35 at 1 a bet, -1.18 at the stakes), C 11-11 (+0.60, +0.15).
   Side and market: Under solo 9-8 (-1.39), Under combined 8-7 (+1.17), Over assists 3-4 (-0.57). Position: LB 13-11
   (+0.18), S 4-2 (+2.47), CB 2-5 (-3.21), DL 1-1 (-0.22). The win chance said 58.5%, the model's own 67%; 51% hit.
   **Week 15 so far 20-21, -2.79 at 1 a bet, -1.31 on 17.25 staked; the win chance said 59%.**
   - **Since the engine: 143-121 (54%, likely range 46% to 62%), +12.35 at 1 a bet (+4.7%), +5.47 on 100.6 staked
     (+5.4%); the win chance said 58%.** A 17-12 (59%, 40% to 75%; -0.12), B 34-20 (63%, 49% to 75%; +9.61), C 92-89
     (51%, 42% to 60%; +2.85). B ahead of C, A behind B; all three ranges overlap. The replays gave A 75%, B 66%,
     combined-Under C 59%.
   - **Combined-Under C picks (H2, from week 13): the two days 8-7; 16-15 (52%, 34% to 69%; 31 of 40).**
   - **H3 assists-Over C picks (from week 14): 3-4; 8-6 (57%, 31% to 80%; 14 of 40).**
   - **H4 Stack B picks (from week 15): 5-5 (50%, 22% to 78%; 10 of 40).** Four of the ten were on a flagged line
     (Carter, Wheatley, Terrell, Sherwood: 2-2), six unflagged (3-3).
   - Since the engine by side and market: Under solo 73-57 (+7.07), Under combined 31-23 (+7.09), Under assists 12-12
     (-0.35), Over assists 17-16 (+2.07), Over solo 6-9 (-3.18), Over combined 4-4 (-0.35). Position: LB 72-63
     (+3.11), S 34-25 (+9.27), CB 29-23 (+2.58), DL 8-10 (-2.62).
   - Locks: Winters 1-0 (+0.57). 7-1 since the engine; 17-5 to date, +7.48. Assists picks since the engine: 29-28
     (Overs 17-16, Unders 12-12).
   - **Sleepers: the two days 4-3** (A: Quincy Williams, Nixon, Winters won, McFadden lost; B: Campbell won, Reaves
     and James lost). All since frozen 56-46: solo Unders 34-24 (A 22-11, B 11-10, C 1-3; C off the list since
     2026-12-05), combined Overs 22-22 (off).
   - **The C leans, 1 unit each: Saturday and Sunday 22-8, +13.35.** **Assists Unders 11-4 (+6.74)** (Thieneman,
     T.J. Edwards, CJ Allen, Boettcher, Franklin, Dodson, Wheatley, Tony Adams, Jordan Howden, Jevon Holland, Brian
     Branch won; Trotter, Cooper DeJean, Mascarenas-Arnold, Shemar James lost), solo Unders 6-2 (+4.49), solo Overs
     4-2 (+1.45), combined Under 1-0 (+0.67; Dodson 8.5 at -149, shorter than H2's -140). Since 2026-11-24 (weeks 12
     to 15): 100-85, +5.68 (one void). By kind: **assists Unders 38-23 (62%, 48% to 75%; +10.98)**, assists Overs 3-2
     (+0.48), solo Unders 35-31 (+4.05), combined Unders 5-5 (-1.16), solo Overs 17-16 (-2.87), combined Overs 2-8
     (-5.80).
   - **Stakes:** Saturday 2.25 units, -0.35 (largest game Seahawks at Eagles, 1.75 units, 1-3, -0.88); Sunday 13.75
     units on 33 bets, +0.29 (largest games Bengals at Panthers, 2.5 units, 4-3, -0.10, and Cowboys at Rams, 2.5, 3-3,
     -0.04). No slate day lost more than 15 units.
3. **Calibration since the engine (264 bets).** The win chance said 47 / 52 / 57 / 62 / 67 / 73% and hit 41 / 57 /
   62 / 53 / 53 / 55% (41 / 65 / 55 / 58 / 34 / 11); overall said 58%, hit 54%. The model's own chance said 51 / 58 /
   63 / 67 / 75 / 84% and hit 40 / 57 / 60 / 53 / 61 / 33% (43 / 40 / 52 / 59 / 64 / 6); overall said 64%, hit 54%.
   Four points high on the win chance, ten on the model's own, the gap at 60% and above (open issue 24a). The
   weekend: said 58.5% (model 67%), hit 51%. Trotter's two lines carried model chances of 89% and 88% (B and C; the
   reduced-role flag kept them from A) and both lost by four tackles or more.
4. **Luck or skill (luck table, week 15 so far):** Unders 33 picks hit 52% where 45% of 397 lines went Under: lift
   +6, beat the close 44%, "we picked well"; Overs 8 picks hit 38% where 51% went Over: lift -13, beat the close 80%,
   "we picked badly". **The board, no model (week 15): the Over won 54% on solo (the book's fair chance 49%), 56% on
   combined (49%), 42% on assists (50%).** So the market ran against the tackle Unders and with the assists Unders.
   The staked Unders' lift is selection against the level (combined-Under picks 8-7 where 44% of combined lines went
   Under; solo Under picks 9-8 where 46% did); the C leans' 22-8 is mostly the level (the assists-Under leans 11-4 on
   a board that went Under 58%). The flag itself (my count from each line's last pull, median line across books,
   against the box score's solo, week 15 with Thursday): flagged solo lines went Under 24 of 45 (53%), unflagged 39
   of 88 (44%); the weekend's picks on flagged lines (A, the engine's B, the flagged Stack Bs) went 6-5, about the
   flagged board's rate. Lift and
   the record agree only weakly for the Unders; the close disagrees and is not read until open issue 12 is settled.
5. **Conditions on trial** (weekly log): **H1 A 29 of 30, 17-12 (59%, 40% to 75%): running.** The next A pick reads
   it: a win makes 18-12 (60%), which meets the 60% but not "beat B" (34-20, 63%; 27-13 at its 40th); a loss makes
   17-13 (57%). Either way the register's step is "back to the sleeper rule" (`a_rule="sleeper"`) unless B falls
   below A first; the owner's decision at the read, not before. H1 B 40 of 40, 27-13: holds (read 2026-12-14). H1 C
   and the unflagged solo Unders: applied 2026-11-24. **H2 combined-Under C picks 31 of 40, 16-15 (52%): running**
   (fails at 40 with 21 wins or fewer; needs 6 of the next 9). **H3 assists-Over C picks 14 of 40, 8-6: running**
   (needs 12 of the next 26). **H4 Stack B picks 10 of 40, 5-5: running** (under 56.5% at 40 fails, i.e. 22 wins or
   fewer; needs 18 of the next 30). E4 28 of 30, 17-11. E5 locks 8, 7-1. E6 Overs 40 of 40, 18-22: "read it now";
   every Over but H3's is a lean since 11-24. S3 "read it now": not met (the ladder +5.4% a unit staked against +4.7%
   at one size). E2 holds (+0.0017). Nothing at its count that is not applied, passed, held or closed.
6. **Candidates in the shadow, since week 10** (2,306 lines, 6 weeks): **the flat weight of 0.5 +0.0002 (give or take
   0.0002; t +1.5)**, by week +0.0005, +0.0009, +0.0004, +0.0001, +0.0001, -0.0004 (weeks 10 to 15): five of six
   positive but short of two standard errors, so **it no longer meets R6's bar** (Friday's t +2.4 rested on one game
   of week 15); the centred combined gap -0.0001 (t -0.4); the solo level for lined players -0.0004 (t -1.5). None
   adopted.
7. **The misses (19 losing bets; box scores from the grading, snaps from the stats feed, `data/cache/projections.csv`
   as of this morning's run, which still projects week 15):** 12 within one tackle (Carter, Smith-Wade solo and
   combined, Boettcher combined, McFadden combined, Mascarenas-Arnold, Wheatley solo, Reaves, Shemar James solo, and
   the assists Overs of Brown, Bailey and Stephens), 5 by two (Boettcher solo, McFadden solo, Franklin, James combined,
   McDuffie), 2 blown, both one player. **Jeremiah Trotter Jr., 16 combined on 10.5 and 11 solo on 6.5** (model 6.9
   and 3.9): 60 snaps (100% of the Eagles' 60) against about 42 expected (62% of 67.3), about 43% more, worth about
   3 combined and 1.7 solo of the 9.1 and 7.0 over his numbers. He carried the reduced-role flag (33% in his last game,
   week 13, against 59% for the season), which kept him off A and the locks; the projection expected him back near
   his season share and he played every snap. The snaps explain about a third of the combined miss and a quarter of
   the solo; the rest cannot be shown. Of the "by two": Boettcher played 68 snaps (94%) against about 37 expected (59%
   of 61.6), worth about 3 combined: the snaps explain his two losses; Franklin played 41 snaps against about 64
   expected and still had 8, so snaps do not explain his.
8. **Internal validation** (scratch daily, 34,918 games, 827 projections for week 15; level for lined players
   combined 1.006, assists 1.037). Final projection against the factor model, deviance: 2024 1.4071 against 1.4420,
   2025 1.3420 against 1.3926, 2026 1.3207 against 1.3783; overall -0.0469 (t -12.4), regulars -0.0189 (t -4.3).
   Regulars' bias +0.025 overall, +0.134 in 2026. **Protocol flag, unchanged: "role-shift factors: a candidate
   again"** (regulars -0.0323, t -2.19 on 428; the daily's log line prints the all-player t, +0.8 on 7,609); the full
   test of 2026-12-07 did not agree (P3), so it stays out. No factor in the model "hurts"; snap trend t -2.1 on
   everyone, -0.9 on regulars (stays out). Next man up: 1,043 games, 11% low. Tails 5.3% below the 5th percentile,
   4.8% above the 95th.
9. **Open issues 1 to 6:** (1) +0.0017 (t +1.2) on 2,306 lines, two good weeks running; assists still the market
   that leads. (2) the model below the book: the tackle boards ran Over (solo 54%, combined 56%) against a fair 49%,
   and the Under picks still beat the board by seven to nine points; 2026 regulars' bias +0.13 a game. (3) A 17-12, B
   34-20, C 92-89: B over C holds, A still behind B with one pick to its read. (4) linemen: Carter's solo Under lost
   and Quinnen Williams' assists Over won; DL 8-10. (5) next man up: no pick carried the flag; Trotter's reduced-role
   rebound was the weekend's biggest miss. (6) Overs: H3 3-4 on the weekend, 8-6 since week 14; the solo-Over leans
   4-2.
10. **What changed:** nothing; rule changes are the owner's. **For the owner:** (a) H1's A read is one pick away and
    will most likely call for the sleeper rule (point 5). (b) Open issue 21's assists decision (due after week 13)
    is still open, and the assists-Under leans are now 38-23 (+10.98) since 11-24; read it with this week's assists
    board, which ran Under 58% (the level carried most of the 11-4). (c) The flat weight of 0.5 is back under R6's
    bar; nothing to decide on it now. (d) H4's first ten went 5-5; the Stack Bs that lost were five of the weekend's
    seven B losses.

    Watch on Monday night (Patriots at Chiefs): an A pick (it reads H1's A at 30); H2 (31 of 40, needs 6 of 9); H3 (14
    of 40); H4 (10 of 40); whether the scoreboard's +0.0017 holds once the week closes.

**Thursday's slate (written Friday 2026-12-18, 8:30 am MST). One game, 49ers at Chargers (Thursday 7:15 pm). Two staked
picks, both lost: Marques Sigle solo Under 3.5 (-153, DraftKings; A, 1 unit) with 6, and DeForest Buckner assists Over
1.5 (-106, DraftKings; H3's C, 0.25) with 1. 0-2, -2.00 at 1 a bet, -1.25 on 1.25 staked. No lock (Sigle's model
chance 68.6%, under the 70% a lock needs), no H2 or H4 pick, no C lean, no parlay (none is built). Both losses were on
the side the game's board ran against (its solo lines went Over 7 of 9, its assists lines Under 8 of 9); one game's
board says nothing about the market's level. The scoreboard since week 10 is +0.0009 (give or take 0.0015; t +0.6):
nothing either way. **New: the flat weight of 0.5 in the shadow now reads +0.0003 over the engine since week 10 (give
or take 0.0001; t +2.4), positive in weeks 10 to 14 and negative on week 15's one game: on its face it meets R6's bar
(two standard errors, three of four weeks). Adoption is the owner's; nothing is adopted (point 6). H1's A count is 25
of 30 at 14-11: it needs 4 of the next 5 to reach 60%, and even 5-0 (19-11, 63%) would leave it behind B's 68%
(point 5).** No slate day lost 15 units, no defect. Grading had landed: `data/weekly_five.md` generated 2026-12-18
10:16 UTC, nine hours after kickoff (01:15 UTC). Three pulls priced the game (15:00 and 19:00 UTC on Thursday, and
00:17 UTC, the hour before kickoff): 27 closing lines on 9 players at the last pull, 2 picks, 4 leans, 21 passes.
Checked against a scratch daily (results.json, backtest.json; Python 3.13 venv with `requirements.txt`): every figure
below matches the weekly log.

1. **Scoreboard since week 10 (out of sample): 1,943 lines, book 0.6822, model alone 0.6888, engine 0.6813: the
   engine is better than the book by 0.0009, give or take 0.0015 (t +0.6).** Thursday's 27 lines: -0.0039 (book
   0.7219, model alone 0.7387, engine 0.7258; one game, a lopsided board). By market since week 10: solo -0.0019 (give
   or take 0.0033; 647), combined +0.0011 (0.0016; 629), assists +0.0033 (0.0010; 667). Not distinguishable from
   nothing overall; assists about three give-or-takes ahead, solo under one behind. E2 holds (+0.0009). Background,
   in-sample: all weeks +0.0046 (give or take 0.0017; t +2.7) on 4,754 lines.
2. **The record.** Thursday 0-2. Sigle solo Under 3.5 (A; the win chance 65%, the model's own 69%, the book's fair
   57%; book share 64%, a sleeper A on a defence expected under 50 opportunities) lost with 8 combined, 6 solo, 2
   assists. Buckner assists Over 1.5 (H3; win chance 56%, model 64%, fair 48%) lost with 2 combined, 1 solo, 1 assist.
   **Week 15 so far: 0-2, -2.00 at 1 a bet, -1.25 on 1.25 staked**; the win chance said 61%.
   - **Since the engine: 123-102 (55%, likely range 46% to 63%), +13.13 at 1 a bet (+5.8%), +5.53 on 84.6 staked
     (+6.5%); the win chance said 57%.** A 14-11 (56%, 36% to 74%; -1.08), B 28-13 (68%, 52% to 81%; +11.96), C
     81-78 (51%, 42% to 60%; +2.25). B ahead of C; A behind B (A's first loss since week 13, its first pick since
     week 12); all three ranges overlap. The replays gave A 75%, B 66%, combined-Under C 59%.
   - **Combined-Under C picks (H2, from week 13): none on the slate; 8-8 (50%, 27% to 73%; 16 of 40).**
   - **H3 assists-Over C picks (from week 14): Thursday 0-1; 5-2 (71%, 35% to 92%; 7 of 40).**
   - **H4 Stack B picks (from week 15): none on the slate (0 of 40).** The one unstaked solo Under the engine leaned
     on, Fred Warner 4.5 (-135; 53% book share, expected at 97% of the snaps, the model 4.1), scores 1 Stack point.
   - Side and market: Under solo 64-49 (+8.46), Under combined 23-16 (+5.91), Under assists 12-12 (-0.35), Over
     assists 14-12 (+2.64), Over solo 6-9 (-3.18), Over combined 4-4 (-0.35). Position: LB 59-52 (+2.94), S 30-23
     (+6.80), CB 27-18 (+5.79), DL 7-9 (-2.40).
   - Locks: none (Sigle under 70%). 6-1 since the engine; 16-5 to date, +6.91. Assists picks since the engine: 26-24
     (Overs 14-12, Unders 12-12).
   - **Sleepers: Thursday 0-1** (Sigle, sleeper A, also the A pick). All since frozen 52-43: solo Unders 30-21 (A
     19-10, B 10-8, C 1-3; C off the list since 2026-12-05), combined Overs 22-22 (off).
   - **The C leans: none on the slate** (`data/leans.csv` has no week 15 row; the four leans of the last pull were
     under water at the cautious chance, not "would be a C"). Since 2026-11-24 unchanged: 78-77, -7.67 (one void). By
     kind: **assists Unders 27-19 (+4.24)**, assists Overs 3-2 (+0.48), solo Unders 29-29 (-0.44), combined Unders 4-5
     (-1.83), solo Overs 13-14 (-4.32), combined Overs 2-8 (-5.80).
   - **Stakes:** Thursday 1.25 units, all on its one game, returned -1.25. No slate day lost more than 15 units.
3. **Calibration since the engine (225 bets).** The win chance said 48 / 52 / 57 / 62 / 67 / 72% and hit 41 / 54 /
   64 / 59 / 53 / 50% (37 / 57 / 45 / 46 / 32 / 8); overall said 57%, hit 55%. The model's own chance said 52 / 58 /
   63 / 67 / 75 / 83% and hit 39 / 55 / 60 / 57 / 60 / 67% (41 / 38 / 40 / 46 / 57 / 3); overall said 64%, hit 55%.
   Two points high on the win chance, nine on the model's own, the gap at 65% and above (open issue 24a). Thursday:
   said 61%, hit 0 of 2.
4. **Luck or skill (luck table, week 15 so far):** 1 Under pick, 0%, where 52% of 27 lines went Under; 1 Over pick,
   0%, where 48% went Over: "we picked badly (few picks)"; neither beat the close (no-vig CLV -3.4 and -3.1 points; the
   close is not read until open issue 12 is settled). **The board, no model (one game, 9 lines a market): solo Over 78%
   (book's fair 45%), combined 56% (49%), assists 11% (52%).** Both picks were on the side the game ran against, the
   solo Under against a board that went Over 7 of 9 and the assists Over against one that went Under 8 of 9. One game
   is no evidence about the model or the market's level.
5. **Conditions on trial** (weekly log): **H1 A 25 of 30, 14-11 (56%, 36% to 74%): running.** It reaches 60% only at
   4 of the next 5 (18-12); the register also asks it to beat B, and at 5-0 it would be 19-11 (63%) against B's 27-13
   (68%) at its 40th and 28-13 now. Unless B falls, the read at 30 will say "back to the sleeper rule"
   (`a_rule="sleeper"`): the owner's decision then, not before. H1 B 40 of 40, 27-13: holds (read 2026-12-14). H1 C
   and the unflagged solo Unders: applied 2026-11-24. **H2 combined-Under C picks 16 of 40, 8-8: running** (fails at
   40 with 21 wins or fewer; needs 14 of the next 24). **H3 assists-Over C picks 7 of 40, 5-2: running** (fails with
   19 or fewer; needs 15 of the next 33). **H4 Stack B picks 0 of 40: running.** E4 21 of 30, 13-8. E5 locks 7, 6-1.
   E6 Overs 40 of 40, 18-22: "read it now"; every Over but H3's is a lean since 11-24. S3 "read it now": not met (the
   ladder +6.5% a unit staked against +5.8% at one size). E2 holds (+0.0009). Nothing at its count that is not
   applied, passed, held or closed.
6. **Candidates in the shadow, since week 10** (1,943 lines, 6 weeks, week 15 one game): **the flat weight of 0.5
   +0.0003 (give or take 0.0001; t +2.4)**, by week +0.0005, +0.0009, +0.0004, +0.0001, +0.0001, -0.0021 (weeks 10 to
   15); the centred combined gap -0.0002 (t -0.8); the solo level for lined players -0.0003 (t -1.2). **The flat
   weight meets R6's bar as written** (positive by two standard errors with weeks as the unit; positive in five of
   six weeks). Read it with what R6 itself says: a t of 2 on so few weeks is weak (the 95% point at five degrees of
   freedom is 2.57), the gain is three ten-thousandths of log-loss, and an adopted candidate is provisional. Its t
   went from +1.6 in Tuesday's daily to +2.6 in Wednesday's on the same 1,916 lines (the combined scoreboard moved
   with it, +0.0008 to +0.0013); `data/lines_log.csv` changed only in number formatting between the two, so the
   cause is outside the logged lines and is not shown here. What adopting it would do to the picks is in the rejected
   register (combined at 0.5 by replay, 2026-11-10: 289 more picks at +5.6% a bet; the solo weight toward the book,
   2026-12-07: A and B units down at 0.35). Not adopted: R6's adoption and E2's weights are the owner's.
7. **The misses (two losing bets; box scores from the grading, snaps from the stats feed, `data/cache/projections.csv`
   as of the pre-kickoff run):** one within one tackle, one blown. **Buckner, 1 assist on Over 1.5** (model 2.2): 39
   snaps (55%) against about 47 expected (72% of 64.4), about 17% fewer. **Sigle, 6 solo on 3.5** (model 2.8): 55
   snaps (77%) against about 56 expected (86% of 64.4): his share was as expected. The 49ers' defence was on the field
   about 71 snaps against 64.4 expected (+10%, worth about 0.3 solo), and he had no role flag. About 2.9 of the 3.2
   solo tackles over his number cannot be shown from the box score or the projection.
8. **Internal validation** (scratch daily, 34,369 games, 825 projections for week 15; level for lined players
   combined 1.006, assists 1.037). Final projection against the factor model, deviance: 2024 1.4062 against 1.4420,
   2025 1.3420 against 1.3926, 2026 1.3212 against 1.3794; overall -0.0472 (t -12.2), regulars -0.0174 (t -3.7).
   Regulars' bias +0.020 overall, +0.126 in 2026. **Protocol flag, unchanged: "role-shift factors: a candidate
   again"** (regulars -0.0322, t -2.18 on 427); the full test of 2026-12-07 did not agree (P3), so it stays out. No
   factor in the model "hurts"; snap trend t -2.2 on everyone, -0.8 on regulars (stays out). Next man up: 1,034
   games, 11% low. Tails 5.2% below the 5th percentile, 5.1% above the 95th.
9. **Open issues 1 to 6:** (1) +0.0009 (t +0.6) on 1,943 lines; Thursday's one game -0.0039. (2) the model below
   the book: this game's solo board ran Over 7 of 9 against a fair 45% and the Under pick lost; 2026 regulars' bias
   +0.13 a game. (3) A 14-11, B 28-13, C 81-78; A cannot pass B at 30 unless B falls. (4) linemen: Buckner's assists
   Over lost; DL 7-9. (5) next man up: no pick. (6) Overs: H3 5-2.
10. **What changed:** nothing; rule changes are the owner's. **For the owner:** (a) the flat weight of 0.5 meets R6's
    bar on its face (point 6): adopt, wait, or decline is yours. (b) H1's A read at 30 is five picks away and will
    most likely fail the "beat B" leg (point 5). (c) Open issue 21's assists decision (due after week 13) is still
    open: no assists Under on Thursday; the leans 27-19 (+4.24) since 11-24. (d) The live pulls ran all three
    Thursday slots.

    Watch this weekend (Saturday's two games, Sunday's slate): H4's first Stack B picks; A to 30 (needs 4 of 5); H2
    (16 of 40, needs 14 of 24); H3 (7 of 40); whether the flat weight's t holds over a full week.

### Week 14, opened Friday 2026-12-11 with Thursday's slate, Sunday added Monday 2026-12-14, closed Tuesday 2026-12-15 (standing post-mortem; measures only, nothing changed)

**The week closed: Monday night (written Tuesday 2026-12-15, 8:30 am MST). Steelers at Jaguars: one staked pick,
H2's Daylen Everette combined Under 4.5 (+115, theScore Bet; 0.25 units), lost with 7. 0-1, -1.00 at 1 a bet, -0.25
on 0.25 staked. Week 14 closed 15-5 (75%), +9.40 at 1 a bet, +3.34 on 6.5 staked; the win chance said 55%. B 5-1,
H2's combined-Under C picks 5-3, H3's assists-Over C picks 5-1; no A, no lock. The week was mostly selection, not the
market's level: the board ended level (solo Over 50% against the book's 50%, combined 51% / 50%, assists 54% / 49%)
while the Under picks went 10-4. The scoreboard since week 10 is +0.0008 (give or take 0.0016; t +0.5): still
nothing either way. No condition reached its count, no slate day lost 15 units, no defect.** Grading had landed:
`data/weekly_five.md` generated 2026-12-15 10:18 UTC, nine hours after Monday's kickoff (01:15 UTC). Three pulls
priced the game (15:00 and 19:00 UTC on Monday, and 00:15 UTC, the hour before kickoff): 30 closing lines on 10
players. Checked against a scratch daily (results.json, backtest.json; Python 3.13 venv with `requirements.txt`; the
container's own Python lacks `nflreadpy` and the stats fallback answers 403, so the plain run fails): every figure
below matches the weekly log.

1. **Scoreboard since week 10 (out of sample): 1,916 lines, book 0.6816, model alone 0.6885, engine 0.6808: the
   engine is better than the book by 0.0008, give or take 0.0016 (t +0.5).** Week 14 closed on 396 lines: +0.0063
   (Monday's 29 lines left it where Sunday did), the best live week, and the model alone (0.6741) beat the book too.
   By market since week 10: solo -0.0020 (give or take 0.0034; 638), combined +0.0008 (0.0020; 620), assists +0.0035
   (0.0010; 658). Not distinguishable from nothing overall; assists stays about three and a half give-or-takes ahead,
   solo under one behind. E2 holds. Background, in-sample: all weeks +0.0046 (give or take 0.0017; t +2.6) on 4,727
   lines.
2. **The record.** Monday 0-1: Everette combined Under 4.5 (+115 theScore, +111 DraftKings, one bet; the model's own
   chance 60%, the win chance 50%, the book's fair chance 44%) lost with 7 (4 solo, 3 assists). No A or B: of the 10
   players' solo lines two were flagged (book share 58%+): Everette (3.5 on 4.5, 78%; the Under at -174 was a lean,
   under water at the cautious chance) went Over with 4, Montaric Brown (2.5 on 3.5, 71%; a pass) went Under with 2.
   **Decision H4 (the Stack) was committed at 00:31 UTC, sixteen minutes after the last pull, so Monday's board ran
   without it.** Read back: Everette's solo Under 3.5 scores 4 of 4 Stack points (flagged, model 68%, expected at 84%
   of the snaps, 2.85 against 3.5) at a win chance of 65.2% against -174's 63.5%: it would have been a Stack B, and
   lost. H4 counts from week 15, so this is a note, not a count. No lock, no parlay (none is built). **Week 14 closed:
   15-5, +9.40 at 1 a bet, +3.34 on 6.5 staked**: B 5-1, C 10-4 (H2 5-3, H3 5-1).
   - **Since the engine: 123-100 (55%, likely range 46% to 64%), +15.13 at 1 a bet (+6.8%), +6.78 on 83.3 staked
     (+8.1%); the win chance said 57%.** A 14-10 (58%, 38% to 76%; -0.08), B 28-13 (68%, 52% to 81%; +11.96), C
     81-77 (51%, 42% to 61%; +3.25). B ahead of C; A behind B (no A since week 12); all three ranges overlap. The
     replays gave A 75%, B 66%, combined-Under C 59%.
   - **Combined-Under C picks (H2, from week 13): Monday 0-1; 8-8 (50%, 27% to 73%; 16 of 40).** Week 14 5-3.
   - **H3 assists-Over C picks (from week 14): none on Monday; 5-1 (83%, 42% to 97%; 6 of 40).**
   - Side and market: Under solo 64-48 (+9.46), Under combined 23-16 (+5.91), Under assists 12-12 (-0.35), Over
     assists 14-11 (+3.64), Over solo 6-9 (-3.18), Over combined 4-4 (-0.35). Position: LB 59-52 (+2.94), S 30-22
     (+7.80), CB 27-18 (+5.79), DL 7-8 (-1.40).
   - Locks: none (no A). 6-1 since the engine; 16-5 to date, +6.91. Assists picks since the engine: 26-23 (Overs
     14-11, Unders 12-12).
   - **Sleepers: none on Monday.** All since frozen 52-42: solo Unders 30-20 (A 19-9, B 10-8, C 1-3; C off the list
     since 2026-12-05), combined Overs 22-22 (off).
   - **The C leans, 1 unit each: Monday 0-2 (-2.00).** **Assists Unders 0-1** (Everette Under 1.5 at +102, 3),
     solo Unders 0-1 (Josh Hines-Allen Under 1.5 at +136, 2). **Week 14 closed 17-16 (-0.07).** Since 2026-11-24
     (weeks 12 to 14): 78-77, -7.67 (one void). By kind: **assists Unders 27-19 (+4.24)**, assists Overs 3-2 (+0.48;
     staked since 12-07), solo Unders 29-29 (-0.44), combined Unders 4-5 (-1.83), solo Overs 13-14 (-4.32), combined
     Overs 2-8 (-5.80).
   - **Stakes:** Monday 0.25 units, all on its one game, -0.25. Week 14 by slate day: Thursday 0.25 (+0.35), Sunday
     6.0 (+3.24), Monday 0.25 (-0.25). No slate day lost more than 15 units.
3. **Calibration since the engine (223 bets).** The win chance said 48 / 52 / 57 / 62 / 67 / 72% and hit 41 / 54 /
   66 / 60 / 53 / 50% (37 / 57 / 44 / 45 / 32 / 8); overall said 57%, hit 55%. The model's own chance said 52 / 58 /
   63 / 67 / 75 / 83% and hit 39 / 55 / 62 / 58 / 60 / 67% (41 / 38 / 39 / 45 / 57 / 3); overall said 64%, hit 55%.
   Two points high on the win chance, nine on the model's own, the gap at 65% and above (open issue 24a). Week 14:
   the win chance said 55% and 75% hit.
4. **Luck or skill (luck table, week 14 closed):** Unders 14 picks hit 71% where 50% of 403 lines went Under: lift
   +22, beat the close 50%; Overs 6 picks hit 83% where 51% went Over: lift +32, beat the close 100% (few picks).
   "We picked well" on both. **The board, no model (week 14 closed): the Over won 50% on solo (the book's fair chance
   50%), 51% on combined (50%), 54% on assists (49%).** Monday's own board: combined went Over 2 of 10 (fair 49%),
   solo 5 of 10 (50%), assists 6 of 10 (53%); the one combined Under picked was one of the two that went Over. So the
   week's level was neutral and the profit was selection; the lift and the record agree, the close agrees for the
   Overs only, and the close is not read until open issue 12 is settled. One week is one week.
5. **Conditions on trial** (weekly log): H1 A 24 of 30, 14-10: running (needs 4 of the next 6, and must pass B). H1 B
   40 of 40, 27-13: holds (read 2026-12-14). H1 C and the unflagged solo Unders: applied 2026-11-24. **H2
   combined-Under C picks 16 of 40, 8-8 (50%): running** (fails at 40 with 21 wins or fewer; needs 14 of the next
   24). **H3 assists-Over C picks 6 of 40, 5-1: running** (needs 15 of the next 34). **H4 Stack B picks 0 of 40:
   running from week 15.** E4 20 of 30, 13-7. E5 locks 7, 6-1. E6 Overs 40 of 40, 18-22: "read it now"; every Over
   but H3's is a lean since 11-24 (the candidate in effect). S3 "read it now": not met (the ladder +8.1% a unit staked
   against +6.8% at one size). E2 holds (+0.0008). Nothing at its count that is not applied, passed, held or closed.
6. **Candidates in the shadow, since week 10** (1,916 lines, 5 weeks): the flat weight of 0.5 +0.0003 (give or take
   0.0002; t +1.6); the centred combined gap -0.0002 (t -0.7); the solo level for lined players -0.0003 (t -1.0). None
   clears R6's two standard errors. None adopted.
7. **The misses (Monday's one; box score from the grading, snaps from the stats feed, `data/cache/projections.csv` as
   of the pre-kickoff run):** none within one tackle; one blown. **Daylen Everette, 7 combined on 4.5** (model 4.16):
   64 snaps (100%) against about 53 expected (84% of 63.25), about 21% more, worth about 0.9 of the 2.8 tackles over
   his projection. He carried the new-role flag (98% the game before against 54% for the season), which put him on
   the checklist and widened his spread; the snaps explain about a third of the miss, the rest cannot be shown.
8. **Internal validation** (scratch daily, 34,325 games, 825 projections for week 15; level for lined players
   combined 1.006, assists 1.037). Final projection against the factor model, deviance: 2024 1.4079 against 1.4420,
   2025 1.3404 against 1.3926, 2026 1.3198 against 1.3769; overall -0.0469 (t -12.7), regulars -0.0145 (t -2.8).
   Regulars' bias +0.024 overall, +0.119 in 2026. **Protocol flag, unchanged: "role-shift factors: a candidate
   again"** (regulars -0.0322, t -2.20 on 431); the full test of 2026-12-07 did not agree (P3), so it stays out. No
   factor in the model "hurts"; snap trend t -2.1 on everyone, -0.8 on regulars (stays out). Next man up: 1,034
   games, 12% low. Tails 5.4% below the 5th percentile, 4.7% above the 95th.
9. **Open issues 1 to 6:** (1) +0.0008 (t +0.5) on 1,916 lines; week 14 the best live week. (2) the model below the
   book: Monday's combined board went Under 8 of 10 and the model's Under on the one it picked was wrong; 2026
   regulars' bias +0.12 a game. (3) A 14-10, B 28-13, C 81-77: B over C holds; no A for two weeks. (4) linemen: no
   bet on Monday; DL 7-8. (5) next man up: no pick. (6) Overs: none on Monday; H3 5-1.
10. **What changed:** nothing; rule changes are the owner's. **For the owner:** (a) H4 starts counting in week 15
    (0 of 40); Monday's board predates it by sixteen minutes. (b) Open issue 21's assists decision (due after week
    13) is still open: the assists-Under leans are 27-19 (+4.24) since 11-24. (c) The live pulls ran all three
    Monday slots on the new key.

    Watch in week 15: H4's first Stack B picks (and that the Plays tab shows them as B at 0.5); H2 (16 of 40, needs
    14 of 24); H3 (6 of 40); A to 30 (needs 4 of 6); whether week 14's turn of the scoreboard holds.

**Sunday's slate (written Monday 2026-12-14, 8:50 am MST). Thirteen games on Sunday (no Friday or Saturday game);
Monday's game (Steelers at Jaguars) is added on Tuesday. 14-4: +9.02 units at 1 a bet, +3.24 on 6.0 staked. B 5-1,
H2's combined-Under C picks 5-2, H3's assists-Over C picks 4-1. The best live day since the engine, and mostly
selection rather than the market's level: the board ran slightly Over (combined 54%, assists 53%, solo 50%) while
the Under picks went 10-3. Lines were pulled (picks logged from pulls at 02:01, 16:01, 17:01 and 20:06 UTC on Sunday), so a key is working after the
old one's 2026-12-10 end. The scoreboard since week 10 turned positive, +0.0007 (give or take 0.0015; t +0.5):
still nothing either way. **H1's B count reached 40: 27-13 (68%) against C's 45-55. It holds: B and C stay
separate grades; nothing to apply.** No other condition at its count, no slate day lost 15 units, no defect.**
Grading had landed: `data/weekly_five.md` generated 2026-12-14 10:17 UTC, nine hours after the last Sunday kickoff
(Bills at Packers, 01:20 UTC). Checked against a scratch daily (results.json, backtest.json; Python 3.12 venv with
`requirements.txt`): every figure below matches the weekly log.

1. **Scoreboard since week 10 (out of sample): 1,887 lines, book 0.6821, model alone 0.6893, engine 0.6814: the
   engine is better than the book by 0.0007, give or take 0.0015 (t +0.5).** Week 14 so far (367 lines): +0.0063,
   the best live week; the model alone (0.6771) also beat the book that week. By market since week 10: solo
   -0.0019 (give or take 0.0036; 628), combined +0.0006 (0.0019; 611), assists +0.0033 (0.0011; 648). Not
   distinguishable from nothing overall. Solo was six give-or-takes below the book on Thursday; Sunday's lines
   brought it to under one (its give or take widened because the weeks now disagree). Assists stay about three
   give-or-takes ahead. E2 holds (+0.0007). Background, in-sample: all weeks +0.0046 (give or take 0.0018; t +2.6)
   on 4,698 lines.
2. **The record.** Sunday 14-4. B (0.5 each): Josh Jobe solo Under 2.5 (+122; 2), Evan Williams solo Under 4.5
   (+114; 2), Sauce Gardner solo Under 2.5 (+105; 1), Justin Walley solo Under 3.5 (-135; 1), Nick Emmanwori solo
   Under 3.5 (-122; 2) won; Kool-Aid McKinstry solo Under 2.5 (+114; 5) lost. C, H2 (combined Unders at -140 or
   longer, 0.25): Quincy Williams Under 8.5 (-109; 1), CJ Allen Under 8.5 (-103; 4), Micah McFadden Under 8.5 (+105;
   8), Zaire Franklin Under 8.5 (-118; 6), Alohi Gilman Under 4.5 (+121; 4) won; Mike Green Under 3.5 (+110; 7) and
   Cedric Gray Under 8.5 (+110; 10) lost. C, H3 (assists Overs, 0.25): Paulson Adebo Over 0.5 (-179; 2; his Over
   1.5 at +173 was logged too and counts once), Josh Jobe Over 0.5 (-134; 2), DeForest Buckner Over 1.5 (-131; 3),
   Amani Hooker Over 1.5 (-102; 3) won; David Bailey Over 1.5 (+113; 1) lost. No A pick, so no lock; no parlay (none
   is built). The win chance said 55% for the week, the model's own 63%. **Week 14 so far 15-4, +10.40 at 1 a bet,
   +3.59 on 6.25 staked.**
   - **Since the engine: 123-99 (55%, likely range 46% to 64%), +16.13 at 1 a bet (+7.3%), +7.03 on 83.1 staked
     (+8.5%); the win chance said 57%.** A 14-10 (58%, 38% to 76%; -0.08), B 28-13 (68%, 52% to 81%; +11.96), C
     81-76 (52%, 42% to 61%; +4.25). B ahead of C; A behind B (no A since week 12); all three ranges overlap. The
     replays gave A 75%, B 66%, combined-Under C 59%.
   - **Combined-Under C picks (H2, from week 13): Sunday 5-2; 8-7 (53%, 29% to 76%; 15 of 40).** Sunday +3.00 at 1
     a bet, +0.75 at the stakes.
   - **H3 assists-Over C picks (from week 14): Sunday 4-1; 5-1 (83%, 42% to 97%; 6 of 40).** Sunday +2.05 at 1 a
     bet, +0.51 at the stakes.
   - Side and market: Under solo 64-48 (+9.46), Under combined 23-15 (+6.91), Under assists 12-12 (-0.35), Over
     assists 14-11 (+3.64), Over solo 6-9 (-3.18), Over combined 4-4 (-0.35). Position: LB 59-52 (+2.94), S 30-22
     (+7.80), CB 27-17 (+6.79), DL 7-8 (-1.40).
   - Locks: none (no A). 6-1 since the engine; 16-5 to date, +6.91. Assists picks since the engine: 26-23 (Overs
     14-11, Unders 12-12).
   - **Sleepers: Sunday 4-0** (Quincy Williams solo Under 4.5, A, 1; Jihaad Campbell 4.5, B, 3; Roger McCreary 3.5,
     A, 3; Julian Love 3.5, A, 3; all passes on price, none a pick). All since frozen 52-42: solo Unders 30-20 (A
     19-9, B 10-8, C 1-3; C off the list since 2026-12-05), combined Overs 22-22 (off).
   - **The C leans, 1 unit each: Sunday 17-11, +4.93.** **Assists Unders 4-3 (+0.50)** (Quincy Williams, Dillon
     Thieneman, Chuck Clark, Zaire Franklin won; Roger McCreary, Quentin Lake, Deonte Banks lost), solo Unders 8-4
     (+4.31), solo Overs 4-3 (-0.11), combined Overs 1-1 (+0.23); no combined-Under lean. Week 14 17-14 (+1.93).
     Since 2026-11-24 (weeks 12 to 14): 78-75, -5.67 (one void). By kind: **assists Unders 27-18 (+5.24)**, assists
     Overs 3-2 (+0.48; staked since 12-07), solo Unders 29-28 (+0.56), combined Unders 4-5 (-1.83), solo Overs 13-14
     (-4.32), combined Overs 2-8 (-5.80).
   - **Stakes:** Sunday 6.0 units on 18 bets, +3.24. Largest game Giants at Seahawks, 1.75 units (Jobe solo and
     assists, Emmanwori, McFadden, Adebo), 5-0, +1.61. No slate day lost more than 15 units.
3. **Calibration since the engine (222 bets).** The win chance said 48 / 52 / 57 / 62 / 67 / 72% and hit 42 / 54 /
   66 / 60 / 53 / 50% (36 / 57 / 44 / 45 / 32 / 8); overall said 57%, hit 55%. The model's own chance said 52 / 58 /
   63 / 67 / 75 / 83% and hit 39 / 55 / 63 / 58 / 60 / 67% (41 / 38 / 38 / 45 / 57 / 3); overall said 64%, hit 55%.
   Two points high on the win chance now, nine on the model's own, the gap still at 65% and above (open issue 24a).
   Sunday: said about 55%, hit 78%.
4. **Luck or skill (luck table, week 14 so far):** Unders 13 picks hit 77% where 48% of 371 lines went Under: lift
   +29, beat the close 43%; Overs 6 picks hit 83% where 52% went Over: lift +31, beat the close 100% (few picks).
   The table says "we picked well" on both. **The board, no model (week 14): the Over won 50% on solo (book's fair
   chance 50%), 54% on combined (50%), 53% on assists (49%).** So the market's level did not carry the Unders this
   week: combined and assists ran slightly Over, and the combined-Under picks still went 5-2; that part of the week
   was selection. The flag itself (my count from the week's last pull, median line across books, against the box
   score's official solo): flagged solo lines went Under 22 of 38 (58%), unflagged 42 of 88 (48%); the B picks (5-1)
   beat the flagged board's rate. Lift and the record agree for the week; the close disagrees for the Unders (43%)
   and is not read until open issue 12 is settled. One good week is one week: the week is the unit.
5. **Conditions on trial** (weekly log): H1 A 24 of 30, 14-10: running (needs 4 of the next 6 to reach 60%, and
   must pass B). **H1 B 40 of 40, 27-13 (68%, 51% to 81%): "holds".** The register's test is that B beats C (C's
   first 100 went 45-55); it does, so B and C stay separate grades and nothing follows. H1 C and the unflagged solo
   Unders: applied 2026-11-24. **H2 combined-Under C picks 15 of 40, 8-7 (53%): running** (it fails at 40 with 21
   wins or fewer; it needs 14 of the next 25). **H3 assists-Over C picks 6 of 40, 5-1: running** (fails at 40 with
   19 wins or fewer; needs 15 of the next 34). E4 20 of 30, 13-7. E5 locks 7, 6-1. E6 Overs 40 of 40, 18-22: "read
   it now"; every Over but H3's is a lean since 11-24 (the candidate in effect). S3 "read it now": not met (the
   ladder +8.5% a unit staked against +7.3% at one size). E2 holds (+0.0007). Nothing at its count that is not
   applied, passed, held or closed.
6. **Candidates in the shadow, since week 10** (1,887 lines, 5 weeks): the flat weight of 0.5 +0.0003 (give or take
   0.0002; t +1.4); the centred combined gap -0.0001 (t -0.4); the solo level for lined players -0.0003 (t -1.0).
   None clears R6's two standard errors. None adopted.
7. **The misses (four losing bets; snaps from the stats feed, `data/cache/projections.csv`):** one within one
   tackle (Bailey, 1 assist on Over 1.5; 50 snaps against about 46 expected), one by two (Gray, 10 on 8.5), two
   blown. **Kool-Aid McKinstry, 5 solo on 2.5** (model 2.7): 72 snaps (95%) against about 65 expected (+12%, worth
   about 0.3 solo); no role flag but the vacancy marker (a regular at his group out; it is not in the projection);
   the rest cannot be shown. **Mike Green, 7 combined on 3.5** (model 3.2): 61 snaps (78%) against about 43
   expected (66% of 66), about 42% more, worth about 1.4 tackles of the 3.8: a snap cause, shown, for part of it.
   Gray: 66 snaps (100%) against about 56 expected (+18%, about 1.4 tackles): the snaps explain the loss.
8. **Internal validation** (scratch daily, 34,288 games, 768 projections for week 14; level for lined players
   combined 1.006, assists 1.038). Final projection against the factor model, deviance: 2024 1.4070 against
   1.4420, 2025 1.3399 against 1.3926, 2026 1.3243 against 1.3812; overall -0.0473 (t -12.6), regulars -0.0168
   (t -3.5). Regulars' bias +0.019 overall, +0.126 in 2026. **Protocol flag, unchanged: "role-shift factors: a
   candidate again"** (regulars -0.0322, t -2.20 on 431); the full test of 2026-12-07 did not agree (P3), so it
   stays out. No factor in the model "hurts"; snap trend t -2.2 on everyone, -0.8 on regulars (stays out). Next
   man up: 1,034 games, 12% low. Tails 5.3% below the 5th percentile, 4.5% above the 95th.
9. **Open issues 1 to 6:** (1) +0.0007 (t +0.5) on 1,887 lines, the first positive read since week 11; solo
   recovered to within one give-or-take. (2) the model below the book: this week the board was level to slightly
   Over and the Unders won anyway; 2026 regulars' bias +0.13 a game. (3) A 14-10, B 28-13, C 81-76: B holds over C
   at 40. (4) linemen: Buckner's assists Over won; DL 7-8. (5) next man up: no pick. (6) Overs: H3 5-1 staked; the
   Over leans 5-4 on Sunday.
10. **What changed:** nothing; rule changes are the owner's. **For the owner:** (a) B reached its count and holds;
    no decision needed. (b) Open issue 21's assists decision (due after week 13) is still open: the assists-Under
    leans 27-18 (+5.24) since 11-24. (c) The odds key: Sunday's lines were pulled, so the live pulls are running
    after 2026-12-10 (the credits note of 12-13 says over 2,000 kept to the reset on 2027-01-01).

    Watch on Monday night (Steelers at Jaguars): H2 (15 of 40), H3 (6 of 40), A to 30 (needs 4 of 6), and whether
    the scoreboard's turn holds once the week closes.

**Thursday's slate (written Friday 2026-12-11, 8:30 am MST). One game, Vikings at Patriots (Thursday 7:15 pm). One
staked pick, and the first of decision H3: Jalen Redmond assists Over 1.5 (+139, DraftKings; 0.25 units) won with 2.
+1.39 at 1 a bet, +0.35 on 0.25 staked. No A or B pick (neither flagged solo line had the Under as the engine's
side and a pick), no combined Under at -140 or longer, no lock, no parlay (none is built). The C leans 0-3 (-3.00),
all Overs. The scoreboard since week 10 is -0.0009 (give or take 0.0008): nothing either way. No condition met, no
slate day lost 15 units, no defect.** Grading had landed: `data/weekly_five.md` generated 2026-12-11 10:16 UTC, nine
hours after kickoff (01:15 UTC). Three pulls priced the game (15:00 and 19:00 UTC on Thursday, and 00:16 UTC, the
hour before kickoff): 33 closing lines on 11 players, 25 passes, 7 leans, 1 pick. Checked against a scratch daily
(results.json, backtest.json; Python 3.12 venv): every figure below matches the weekly log.

1. **Scoreboard since week 10 (out of sample): 1,550 lines, book 0.6825, model alone 0.6930, engine 0.6833: the
   engine is worse than the book by 0.0009, give or take 0.0008 (t -1.1).** Thursday's 30 lines: -0.0111 (one game;
   it moves the total by 0.0002). By market since week 10: solo -0.0059 (give or take 0.0009; 514), combined -0.0009
   (0.0018; 503), assists +0.0040 (0.0011; 533). Not distinguishable from nothing overall; solo trails the book by
   about six give-or-takes, assists leads by about three and a half. E2 holds (-0.0009, give or take 0.0016).
   Background, in-sample: all weeks +0.0043 (give or take 0.0019; t +2.3) on 4,361 lines.
2. **The record.** Thursday 1-0: Redmond assists Over 1.5 (+139 at the 9 am pull; +132 at the close), the model's
   own chance 56%, the win chance 48%, the book's fair chance 41%; he had 6 combined, 4 solo, 2 assists. Of the 11
   players' solo lines two were flagged (book share 58%+): Byron Murphy Jr. (2.5 on 3.5, 71%; the engine's side the
   Over, so no pick) and Dallas Turner (2.5 on 2.5; Under at -450, a pass at that price). Both went Under (1 solo
   each).
   - **Since the engine: 109-95 (53%, likely range 44% to 62%), +7.12 at 1 a bet (+3.5%), +3.78 on 77.1 staked
     (+4.9%); the win chance said 58%.** A 14-10 (58%, 38% to 76%; -0.08), B 23-12 (66%, 48% to 80%; +7.99), C
     72-73 (50%, 40% to 60%; -0.80): unchanged but for C. B ahead of C, A behind B; all three ranges overlap. The
     replays gave A 75%, B 66%, combined-Under C 59%.
   - **Combined-Under C picks (H2, from week 13): none on the slate; 3-5 (8 of 40), -0.50 on 2.0 staked.**
   - **H3 assists-Over C picks (from week 14): 1-0 (1 of 40), +0.35 on 0.25.**
   - Side and market: Under solo 59-47 (+5.49), Under combined 18-13 (+3.92), Under assists 12-12 (-0.35), Over solo
     6-9 (-3.18), Over combined 4-4 (-0.35), Over assists 10-10 (+1.59). Position: LB 55-49 (+2.15), S 26-22
     (+3.65), CB 22-16 (+3.48), DL 6-8 (-2.16; Redmond).
   - Locks: none (no A). 6-1 since the engine; 16-5 to date, +6.91. Assists, all rule sets: 29-27 to date.
   - **Sleepers:** Dallas Turner solo Under 2.5 (sleeper A, a pass at -450) won with 1 (+0.22). All since frozen
     48-42: solo Unders 26-20 (A 16-9, B 9-8, C 1-3; C off the list since 2026-12-05), combined Overs 22-22 (off).
   - **The C leans, 1 unit each: Thursday 0-3 (-3.00)**, all Overs on players who played little: Eric Wilson solo
     Over 2.5 (+100) and combined Over 5.5 (+119), 2 of each; Byron Murphy Jr. combined Over 3.5 (-137), 1. **No
     assists Under on the slate.** Since 2026-11-24 (weeks 12 to 14): 61-64 (-10.60; one void). By kind: **assists
     Unders 23-15 (+4.74)**, assists Overs 3-2 (+0.48), solo Unders 21-24 (-3.75), combined Unders 4-5 (-1.83),
     solo Overs 9-11 (-4.21), combined Overs 1-7 (-6.03).
   - **Stakes:** 0.25 units on the slate day, all on its one game, +0.35. No slate day lost more than 15 units.
3. **Calibration since the engine (204 bets).** The win chance said 48 / 52 / 57 / 63 / 67 / 72% and hit 38 / 55 /
   63 / 56 / 52 / 50% (34 / 49 / 41 / 41 / 31 / 8); overall it said 58% and hit 53%. The model's own chance said
   52 / 58 / 63 / 67 / 75 / 83% and hit 37 / 56 / 63 / 52 / 57 / 67% (38 / 34 / 35 / 40 / 54 / 3); overall about
   64% said, 53% hit. Five points high on the win chance and eleven on the model's own, all of it at 65% and above
   (open issue 24a). Thursday: one bet, said 48%, hit.
4. **Luck or skill (luck table, week 14):** 1 Over pick hit where 48% of 33 lines went Over: "we picked well (few
   picks)"; it beat the close. One bet is no evidence. The board, no model (11 lines a market, one game): the Over
   won 55% on solo (book's fair chance 50%), 45% on combined (49%) and 45% on assists (45%). One game's board says
   nothing about the market's level. No kind of pick has lift, the close and the record agreeing; the close is not
   read until open issue 12 is settled.
5. **Conditions on trial** (weekly log): H1 A 24 of 30, 14-10: running (needs 4 of the next 6 to reach 60%, and must
   pass B). H1 B 35 of 40, 23-12: running. H1 C 100 of 100 and the unflagged solo Unders 40 of 40: applied
   2026-11-24. **H2 combined-Under C picks 8 of 40, 3-5: running** (needs 19 of the next 32). **H3 assists-Over C
   picks 1 of 40, 1-0: running** (fails at 40 under 48%, i.e. 19 wins or fewer). E4 20 of 30, 13-7. E5 locks 7,
   6-1. E6 Overs 40 of 40, 18-22: "read it now"; every Over but H3's is a lean since 11-24, so the candidate is in
   effect. S3 "read it now": read after week 13 and not met (the ladder +4.9% a unit staked against +3.5% at one
   size). E2 holds. Nothing at its count that is not applied, passed or closed.
6. **Candidates in the shadow, since week 10** (1,550 lines, 5 weeks counted, week 14 one game): the flat weight of
   0.5 +0.0004 (give or take 0.0002; t +1.8); the centred combined gap -0.0003 (t -0.8); the solo level for lined
   players -0.0003 (t -1.0). None clears R6's two standard errors. None adopted.
7. **The misses:** none; no staked pick lost. (The three Over leans lost with 1 or 2 tackles each.)
8. **Internal validation** (scratch daily, 33,776 games, 767 projections for week 14; level for lined players
   combined 1.006, assists 1.038). Final projection against the factor model, deviance: 2024 1.4090 against
   1.4420, 2025 1.3404 against 1.3926, 2026 1.3177 against 1.3762; overall -0.0466 (t -12.6), regulars -0.0161
   (t -3.5). Regulars' bias +0.019 overall, +0.115 in 2026. **Protocol flag, unchanged: "role-shift factors: a
   candidate again"** (regulars -0.0324, t -2.20 on 426); the full test of 2026-12-07 did not agree (P3), so it
   stays out. No factor in the model "hurts"; snap trend t -2.1 on everyone, -0.7 on regulars (stays out). Next man
   up: 1,026 games, 12% low. Tails 5.3% below the 5th percentile, 4.9% above the 95th.
9. **Open issues 1 to 6:** (1) -0.0009 (t -1.1) on 1,550 lines; solo the losing market, assists the winning one.
   (2) one game's board says nothing about the level; 2026 regulars' bias +0.12 a game. (3) A 14-10, B 23-12, C
   72-73: no A or B on the slate. (4) linemen: Redmond's assists Over won, 6-8 since the engine. (5) next man up: no
   pick. (6) Overs: H3's first staked Over won; the Over leans went 0-3.
10. **What changed:** nothing; rule changes are the owner's. **For the owner:** (a) **the odds key's access ended
    on 2026-12-10** (open issue 7): Thursday's three pulls ran on it. Whether a new key is in `ODDS_API_KEY` shows at
    the first pull of Sunday's slate; if no line is logged for week 14's Sunday games, the live pulls have stopped.
    (b) Open issue 21's assists decision (due after week 13) is still the owner's: no assists Under on Thursday;
    the leans stand at 23-15 (+4.74) since 11-24.

    Watch on Sunday: that lines are pulled at all (the key); H3's count (1 of 40); H2's count (8 of 40); A to 30
    (needs 4 of 6); B to 40 (5 more); whether the solo board's Over of week 13 holds.

### Week 13, opened Friday 2026-12-04 with Thursday's slate, Sunday added Monday 2026-12-07, closed Tuesday 2026-12-08 (standing post-mortem; measures only, nothing changed)

**The week closed: Monday night (written Tuesday 2026-12-08, 8:30 am MST). Cowboys at Seahawks: 2-2, -0.07 units at
1 a bet, -0.58 on 2.0 staked. Week 13 closed 5-9 (36%), -4.59 at 1 a bet, -2.30 on 5.5 staked; the win chance said
58%. A 0-1, B 2-3, H2's combined-Under C picks 3-5. The week's losses were mostly the market's level: the solo board
went Over 59% against the book's 50%, the widest live gap since the engine. The scoreboard since week 10 is -0.0007
(give or take 0.0008): nothing either way. E2 and S3 are read after week 13, and neither is met. No condition reached
its count, no slate day lost 15 units, and there is no defect.** Grading had landed: `data/weekly_five.md` generated
2026-12-08 10:16 UTC, nine hours after Monday's kickoff (01:15 UTC). Checked against a scratch daily (results.json,
backtest.json; Python 3.12 venv): every figure below matches the weekly log.

1. **Scoreboard since week 10 (out of sample): 1,520 lines, book 0.6820, model alone 0.6922, engine 0.6827: the
   engine is worse than the book by 0.0007, give or take 0.0008 (t -0.8).** Week 13 closed on 332 lines: -0.0015
   (it read -0.0029 on 288 before Monday, so Monday's 44 lines went the engine's way). By market since week 10:
   solo -0.0054 (give or take 0.0007; 504), combined -0.0006 (0.0019; 494), assists +0.0038 (0.0012; 522). It
   cannot be told apart from nothing overall. Solo trails the book by about eight of its give-or-takes and assists
   leads by three; the solo weight was tested on 2026-12-07 and kept (rejected register). Background, in-sample:
   all weeks +0.0044 (give or take 0.0019; t +2.3) on 4,331 lines.
2. **The record.** Monday 2-2. A: Josh Jobe solo Under 3.5 (-130; 1 unit) lost with 5. B: Julian Love solo Under 3.5
   (-132; 0.5) won with 2. C (H2): Julian Love combined Under 5.5 (+117; 0.25) won with 3; Shemar James combined
   Under 6.5 (+113; 0.25) lost with 7. Jobe's lock score was 68.9, under the lock floor of 70, so the slate had no
   lock. No parlay (none is built). **Week 13 closed: 5-9, -4.59 at 1 a bet, -2.30 on 5.5 staked**: A 0-1 (-1.00),
   B 2-3 (-0.81 at the stakes), C 3-5 (-0.50).
   - **Since the engine: 108-95 (53%, likely range 44% to 63%), +5.73 at 1 a bet (+2.8%), +3.44 on 76.8 staked
     (+4.5%); the win chance said 58%.** A 14-10 (58%, 38% to 76%; -0.08 at 1 a bet), B 23-12 (66%, 48% to 80%;
     +7.99), C 71-73 (49%, 39% to 60%; -2.19). B is ahead of C and A is behind B; all three ranges overlap. The
     replays gave A 75%, B 66%, combined-Under C 59%.
   - **Combined-Under C picks (H2, from week 13): 3-5 (38%, 13% to 71%), -1.98 at 1 a bet, -0.50 on 2.0 staked.**
     The model's own chance said 67%. That is 8 of 40.
   - Side and market: Under solo 59-47 (+5.49), Under combined 18-13 (+3.92), Under assists 12-12, Over solo 6-9,
     Over combined 4-4, Over assists 9-10 (the Overs closed with C). Position: LB 55-49 (+2.15), S 26-22 (+3.65),
     CB 22-16 (+3.48), DL 5-8 (-3.55).
   - Locks: none in week 13. Since the engine 6-1, every lock 16-5 (+6.91). Assists trial: no bet (21-22). H3's
     assists-Over C picks start in week 14 (0 of 40).
   - **Sleepers:** Monday 0-1 (Jobe, sleeper B, the same bet as the A). Week 13 2-1. All since frozen 47-42 (-7.18):
     solo Unders 25-20 (A 15-9, B 9-8, C 1-3; C off the list since 2026-12-05), combined Overs 22-22 (off).
   - **The C leans, 1 unit each: Monday 2-4 (-2.38).** Assists Unders 1-0 (James Under 3.5, 2; +0.65); solo Unders
     0-2 (James 3.5 and Dee Winters 2.5); combined Overs 1-2 (Caleb Downs won; Devon Witherspoon and Julian Love
     lost). Love's Over 5.5 lean (Bally Bet +106) is the other side of his C pick (DraftKings Under 5.5 +117) from the
     same pull, so the two cancel. **Week 13 closed 25-21 (+0.01); assists Unders 9-8 (-1.22).** Since 2026-11-24
     (weeks 12 and 13): 61-61 (-7.60; one void). By kind: **assists Unders 23-15 (+4.74)**, assists Overs 3-2
     (+0.48), solo Unders 21-24 (-3.75), combined Unders 4-5 (-1.83), solo Overs 9-10 (-3.21), combined Overs 1-5
     (-4.03).
   - **Stakes by slate day (no cap):** Thursday 0; Sunday 3.5 units, -1.72; Monday 2.0 on one game, -0.58. No slate
     day lost more than 15 units.
3. **Calibration since the engine (203 bets).** The win chance said 48 / 52 / 57 / 63 / 67 / 72% and hit 36 / 55 /
   63 / 56 / 52 / 50% (33 / 49 / 41 / 41 / 31 / 8 bets); overall it said 58% and hit 53%. The model's own chance
   said 52 / 58 / 63 / 67 / 75 / 83% and hit 37 / 55 / 63 / 52 / 57 / 67% (38 / 33 / 35 / 40 / 54 / 3); overall
   it said 64% and hit 53%. The win chance runs five points high and the model's own chance eleven, all of it at
   65% and above (open issue 24a). Monday: win chance 57%, model 66%, hit 50%.
4. **Luck or skill (luck table, week 13 closed):** 14 Under picks hit 36% where 45% of 336 lines went Under: lift
   -9, beat the close 60%. The table says "we picked badly". The board, no model, week 13: the Over won 59% on solo
   (the book's fair chance 50%), 54% on assists (49%) and 51% on combined (50%). **Most of the week was the market's
   level.** A nine-point Over on the solo board took the flagged solo Unders down with it: Sunday's flagged lines
   went Under 7 of 25. Selection subtracted about nine points on top of that, from 14 picks, which is inside a
   week's shock. No kind of pick has lift, the close and the record agreeing. The close is not read until open
   issue 12 is settled.
5. **Conditions on trial** (weekly log): H1 A 24 of 30, 14-10 (58%): running. At 30 it needs 4 of the next 6 to
   reach 60%, and it must also pass B. H1 B 35 of 40, 23-12 (66%): running. H1 C 100 of 100: applied 2026-11-24. H1
   unflagged solo Unders 40 of 40: applied 2026-11-24. **H2 combined-Under C picks 8 of 40, 3-5: running.** It fails
   at 40 with 21 wins or fewer, so it needs 19 of the next 32. H3 assists-Over C picks 0 of 40 (from week 14). E4
   20 of 30, 13-7. E5 locks 7, 6-1. E6 Overs 40 of 40, 18-22: "read it now", but every Over has been a lean since
   11-24, so the candidate is already in effect. **The two reads due after week 13:** **E2 holds** (-0.0007, give or
   take 0.0016, 4 of 4 weeks; not negative by twice its give or take). **S3 is read and not met:** the ladder made
   +4.5% a unit staked against +2.8% at one size on the same 203 picks, so stakes stay by grade. R1: closed
   (2026-11-30 and 12-05). Nothing has reached its count without being applied, passed or closed.
6. **Candidates in the shadow, since week 10** (1,520 lines, 4 weeks): the flat weight of 0.5 +0.0004 (give or
   take 0.0002; t +1.6), the centred combined gap -0.0003 (t -0.8), the solo level for lined players -0.0003
   (t -0.9). None clears R6's two standard errors, and none is adopted.
7. **The misses (Monday's two; box score from the grading, snaps from the stats feed, `data/cache/projections.csv`
   as of the pre-kickoff pull):** one within one tackle and one lost by two; none blown out.
   - Shemar James: 7 on a combined line of 6.5. He played 84% of Dallas's 63 snaps (53) against 86% of 66 expected
     (57), so his snaps were about as expected.
   - **Josh Jobe: 5 solo on 3.5** (model 2.8). He played 98% of Seattle's 56 snaps (55) against 97% of 66 expected
     (64), 15% *fewer* snaps than projected. He had no role flag and no injury listing. Snaps cannot explain it, and
     no cause can be shown.
8. **Internal validation** (scratch daily: 33,732 games, 766 projections for week 14; level for lined players
   combined 1.006 and assists 1.038). Final projection against the factor model, deviance: 2024 1.4079 against
   1.4420, 2025 1.3407 against 1.3922, 2026 1.3180 against 1.3762. Overall -0.0466 (t -11.4), regulars -0.0173
   (t -3.9). Regulars' bias is +0.022 overall and +0.132 in 2026. **Protocol flag, unchanged: "role-shift factors: a
   candidate again"** (regulars -0.0318, t -2.13 on 423). The full test it calls for ran on 2026-12-07 and does not
   agree (P3: regulars -0.0011, t -0.6), so role shift stays out. The flag will keep showing until the daily table
   moves. No factor in the model "hurts". Snap trend is t -2.1 on everyone and -0.7 on regulars, so it stays out.
   Next man up: 1,023 games, 12% low. Tails: 5.5% below the 5th percentile, 4.9% above the 95th.
9. **Open issues 1 to 6:**
   - (1) -0.0007 (t -0.8) on 1,520 lines; solo is still the losing market.
   - (2) Week 13 was the books running low (the solo board went Over by nine points), the reverse of the issue's
     premise. 2026 regulars' bias is +0.13 a game.
   - (3) A 14-10, B 23-12, C 71-73: B over C holds; A is not ahead of B, and 6 A picks remain to H1's read.
   - (4) Linemen: no bet; 5-8.
   - (5) Next man up: no pick.
   - (6) Overs: none staked; the Over leans went 1-2 on Monday.
10. **What changed:** nothing; rule changes are the owner's. **For the owner:**
    - (a) **The odds key ends 2026-12-10, in two days.** After that the live pulls need another key in
      `ODDS_API_KEY` (open issue 7).
    - (b) Open issue 21's assists decision after week 13 is due. The assists-Under leans are 23-15 (+4.74) since
      11-24, beside 2024's out-of-sample -8.3% and -6.3% with the level. H3 has already staked the assists Overs
      from week 14.
    - (c) An observation, not a defect: when the model gives a side less than the book does, the cautious chance
      sits *above* the win chance. This is by design (the smoke test asserts it sits nearer the book). So a
      line-shop gap between books can make a side a pick that the model itself rates below the book. Julian Love's
      combined Over 5.5 at Bally Bet (+106) is the case: the model gave it 39%, the win chance 49.0% and the
      cautious chance 51.7%, a cautious edge of +6.5%. Since week 10 this produced 3 staked C combined Overs in weeks
      10 and 11 (1-2) and 5 C leans (combined Overs, all at Bally Bet). From week 14 an assists Over picked this way would be
      a staked C under H3. The owner can decide whether a pick should need the model's own chance at or above the
      book's fair chance.

    Watch in week 14:
    - H3's first staked assists Overs.
    - H2's count (8 of 40).
    - A to 30 (needs 4 of 6).
    - B to 40 (5 more).
    - Whether the solo board's Over swing of week 13 holds.

**Sunday's slate (written Monday 2026-12-07, 8:30 am MST). Twelve games, all on Sunday (no Friday or Saturday game
this week). 3-7: -4.52 units at 1 a bet, -1.72 on 3.5 staked. B 1-3, and H2's first combined-Under C picks 2-4.
The worst board yet for Unders: the Over won 61% of solo lines against the book's 50%, and the flagged solo lines
went Under only about 7 of 25. The scoreboard since week 10 is -0.0009 (give or take 0.0009). One protocol flag:
role shift is a "candidate" on regulars (t -2.13), so the full test is due. No condition met; no slate day lost 15
units; no defect.** Grading had landed: `data/weekly_five.md` generated 2026-12-07 10:16 UTC, nine hours after the
last Sunday kickoff (Texans at Steelers, 01:20 UTC). Monday's game (Cowboys at Seahawks) is added on Tuesday.
Checked against a scratch daily (results.json, backtest.json; Python 3.12 venv, since the container's 3.13 lacks
the pinned packages): every figure below matches the weekly log.

1. **Scoreboard since week 10 (out of sample): 1,476 lines, book 0.6817, model alone 0.6922, engine 0.6826: the
   engine is worse than the book by 0.0009, give or take 0.0009 (t -1.0).** Week 13 so far (288 lines): -0.0029.
   By market since week 10: solo -0.0048 (give or take 0.0011; 489), combined -0.0003 (0.0017; 480), assists
   +0.0022 (0.0016; 507). Not distinguishable from nothing; solo still below the book by four give-or-takes,
   assists now only about one above, combined level. E2's read (weeks as the unit): -0.0009, give or take 0.0019,
   4 of 4 weeks: holds (not negative by two give-or-takes); its read after week 13 waits for Monday's lines.
   Background, in-sample: all weeks +0.0044 (give or take 0.0019; t +2.3) on 4,287 lines.
2. **The record.** Sunday 3-7. B: Patrick Queen solo Under 4.5 (-158; 1) won; T.J. Edwards solo Under 3.5 (-150;
   6), Keisean Nixon solo Under 3.5 (-121; 5), Will Lee III solo Under 3.5 (-124; 7) lost. C (H2, combined Unders
   at -140 or longer): Micah McFadden Under 9.5 (-135; 9) and Jeremiah Trotter Jr. Under 10.5 (+111; 3) won; T.J.
   Edwards Under 5.5 (+117; 11), Daylen Everette Under 4.5 (-101; 6), Calen Bullock Under 4.5 (+120; 6), Cedric
   Gray Under 8.5 (-101; 9) lost. No A pick, so no lock; no parlay (none is built). By position: LB 3-3, S 0-2
   (Bullock, Lee), CB 0-2 (Nixon, Everette). The win chance said 59%.
   - **Since the engine: 106-93 (53%, likely range 44% to 63%), +5.80 at 1 a bet (+2.9%), +4.01 on 74.8 staked
     (+5.4%); the win chance said 58%.** A 14-9 (61%, 40% to 79%; unchanged), B 22-12 (65%, 47% to 79%), C 70-72
     (49%, 39% to 60%; the closed 68-68 plus H2's 2-4). B ahead of C, A behind B; all three ranges overlap. The
     replays: A 75%, B 66%, combined-Under C 59%.
   - **Combined-Under C picks (H2, from week 13): 2-4 (33%, 9% to 71%), -2.15 at 1 a bet, -0.54 on 1.5 staked;**
     the model's own chance said 68%, the win chance 55%. Six of 40.
   - Side and market: Under solo 58-46 (+5.74), Under combined 17-12 (+3.75), Under assists 12-12, Overs as
     before (closed with C). Position: LB 55-48, S 24-22, CB 22-15 (+4.48), DL 5-8 (-3.55).
   - Locks: none; 6-1 since the engine; 16-5 to date, +6.91. Assists trial: no bet (21-22).
   - **Sleepers:** Trotter solo Under 5.5 (sleeper B, a pass at +107) won with 2. All since frozen 47-41, -6.18:
     solo Unders 25-19 (A 15-9, B 9-7, C 1-3; C off the list since 2026-12-05), combined Overs 22-22 (off).
   - **The C leans, 1 unit each: Sunday 21-15, +2.82.** Solo Unders 9-7 (+2.09; Queen's solo Under among them, the
     B pick logged again as a lean at a later -152, so 8-7 without it), **assists Unders 8-8 (-1.87)**, assists
     Overs 2-0 (+1.44), solo Overs 2-0 (+1.15); no combined lean (every combined Under the engine took was priced
     -140 or longer and staked). Week 13 so far 23-17 (+2.39). Since 2026-11-24 (weeks 12 and 13): 59-57, -5.22;
     **assists Unders 22-15 (+4.09)**, solo Unders 21-22 (-1.75), combined Unders 4-5 (-1.83), solo Overs 9-10
     (-3.21), combined Overs 0-3, assists Overs 3-2.
   - **Stakes:** Sunday 3.5 units on ten bets, -1.72; largest game Texans at Steelers, 1.0 unit (Queen, Everette,
     Bullock), -0.19. No slate day lost more than 15 units.
3. **Calibration since the engine (199 bets).** Win chance said 48 / 52 / 57 / 62 / 67 / 72%, hit 36 / 55 / 62 / 57
   / 52 / 50% (33 / 47 / 40 / 40 / 31 / 8); overall said 58%, hit 53%. The model's own chance said 52 / 58 / 63 /
   67 / 75 / 83%, hit 37 / 55 / 61 / 55 / 57 / 67% (38 / 33 / 33 / 38 / 54 / 3); overall said 64%, hit 53%. Five
   points high on the win chance, eleven on the model's own, all of it at 65% and above (open issue 24a). Sunday:
   said 59%, hit 30%.
4. **Luck or skill (luck table, week 13):** 10 Under picks hit 30% where 44% of 297 lines went Under: lift -14, beat
   the close 83%; the table says "we picked badly". The board, no model, week 13: the Over won 61% on solo (book's
   fair chance 50%), 57% on assists (49%), 53% on combined (50%). **Most of the week was the market's level**: an
   eleven-point Over on solo is the largest live since the engine (weeks 10 to 12 ran within six points). The flag
   itself (book share 58%+; my count from the Sunday line log at the median line across books, against the stats
   feed's official solo): flagged solo lines went Under 7 of 25 (28%), unflagged 27 of 64 (42%), where weeks 10 to
   12 gave the flagged lines 64%, 68% and 63%. The B picks (1-3) hit the flagged board's rate: the flag failing on
   one Sunday, not selection inside it. No kind of pick has lift, the close and the record agreeing; the close is
   not read until open issue 12 is settled.
5. **Conditions on trial** (weekly log): H1 A 23 of 30, 14-9: running. H1 B 34 of 40, 22-12 (65%): running. H1 C
   100 of 100: applied 2026-11-24. H1 unflagged solo Unders 40 of 40: applied 2026-11-24. **H2 combined-Under C
   picks 6 of 40, 2-4: running** (it fails at 40 under 54.5%, i.e. 21 or fewer wins; at 2-4 it needs 20 of the
   next 34). E4 19 of 30, 13-6. E6 Overs 40 of 40, 18-22: "read it now", every Over a lean since 11-24 (the
   candidate in effect). **S3 199 picks: now "read it now"** (it is read after week 13): the ladder +5.4% a unit
   staked against +2.9% at one size, so the revert to Kelly is not met; Monday's game completes the read. E5 locks
   6-1. E2 holds (-0.0009, give or take 0.0019; 4 of 4 weeks). R1: solo-Under sleepers passed 2026-11-30; the A
   sleepers' review closed 2026-12-05 with no change. Nothing at its count that is not applied, passed or closed.
6. **Candidates in the shadow, since week 10** (1,476 lines, 4 weeks): the flat weight of 0.5 +0.0003 (give or take
   0.0003; t +1.3), down from t +3.6 on Thursday: Sunday's lines went against it, and it no longer clears R6's two
   standard errors. The centred combined gap -0.0002 (t -0.4); the solo level for lined players -0.0004 (t -0.9).
   None meets R6. None adopted.
7. **The misses (seven losing bets; stats feed box score and snaps, `data/picks.csv`, `data/cache/projections.csv`):**
   one within one tackle (Gray 9 on 8.5, on 53 snaps against 67 expected for Tennessee), three by two (Nixon 5 on
   3.5; Everette 6 on 4.5; Bullock 6 on 4.5), three blown on two players. **Will Lee III, 7 solo on 3.5** (model
   3.3): 100% of 76 snaps where the model expected 84% of 65, about 41% more snaps than projected, worth about 1.3
   solo tackles of the 3.7: a snap cause, shown, for part of it. **T.J. Edwards, 6 solo on 3.5 and 11 combined on
   5.5** (model 2.6 and 5.5): 100% of 66 snaps against 95% of 60 expected (+15%), worth about 0.4 solo and 0.8
   combined; no role flag; the rest cannot be shown. Of the others: Nixon was Questionable (limited practice) and
   played every snap (+9% on expected); Everette carried the new-role flag (promoted; 98% against 88% expected; the
   checklist does not bar a C); Bullock's snaps were as expected. Trotter's Under won on 23 snaps (33%): he left
   the game.
8. **Internal validation** (scratch daily, 33,691 games, 723 projections for week 13, level for lined players
   1.005). **Protocol flag: "role-shift factors: out of the model and a candidate again"**: on the 423 regulars it
   moves, adding it back improves deviance by 0.0318 (t -2.13), past the bar of -2 (it sat at -1.98 for a week); on
   all 7,298 rows it moves it is worse (+0.0044, t +0.7; the flag's text quotes this t, which reads oddly beside the
   word "candidate"). Under P3 it comes back only if the full test (final projection, walk-forward, regulars,
   paired by season-week) agrees: **the full test is due; not run here.** Final projection against the factor model,
   deviance: 2024 1.4065 against 1.4420, 2025 1.3405 against 1.3922, 2026 1.3172 against 1.3758; overall -0.0473
   (t -11.6), regulars -0.0154 (t -3.2). Regulars' bias +0.020 overall, +0.133 in 2026. No factor in the model
   "hurts"; snap trend t -2.1 on everyone but -0.75 on regulars (stays out). Next man up: 1,023 games, 12% low.
   Tails 5.6% below the 5th percentile, 5.3% above the 95th (both a little wide).
9. **Open issues 1 to 6:** (1) -0.0009 (t -1.0) on 1,476 lines; solo the losing market. (2) the model below the
   book: this Sunday the books were the ones too low (Over 61% on solo); 2026 regulars' bias +0.13 a game. (3) A
   14-9 (no A this weekend), B 22-12, C 70-72: B over C holds, A not ahead of B. (4) linemen: no bet; 5-8. (5) next
   man up: no pick. (6) Overs: none staked; Over leans 4-0 on Sunday.
10. **What changed:** nothing; rule changes are the owner's. **For the owner:** (a) **the odds key ends on
    2026-12-10, in three days**: from then the live pulls need another key in `ODDS_API_KEY` (open issue 7); (b) the
    role-shift flag: the full test is due (P3); (c) open issue 21's assists decision after week 13: the assists-Under
    leans 22-15 (+4.09) since 11-24, beside 2024's out-of-sample -8.3%. Watch on Monday night: H2's count (6 of
    40), B to 40 (six more), the week 13 reads of E2 and S3, and the solo board's level.

**Thursday's slate (written Friday 2026-12-04, 8:30 am MST). One game, Chiefs at Rams (Thursday 7:15 pm). No
staked pick: no flagged solo Under was the engine's side and no combined Under was a pick at -140 or longer, so
the record since the engine is unchanged (103-86) and H2's count has not started (0 of 40). The C leans 2-2
(-0.43). The scoreboard since week 10 is -0.0006 (give or take 0.0010). No condition met, no defect.** Grading
had landed: `data/weekly_five.md` generated 2026-12-04 10:16 UTC, nine hours after kickoff (01:15 UTC). One pull
priced the game (00:16 UTC, the hour before kickoff): 33 lines on 11 players at DraftKings and theScore Bet, 27
passes and 6 leans. Checked against a scratch daily (results.json, backtest.json; Python 3.12): every figure below
matches the weekly log.

1. **Scoreboard since week 10 (out of sample): 1,217 lines, book 0.6817, model alone 0.6914, engine 0.6822: the
   engine is worse than the book by 0.0006, give or take 0.0010 (t -0.6).** Thursday's 29 closing lines: -0.0061
   (one game; it moves the total by 0.0002). By market since week 10: solo -0.0054 (give or take 0.0009; 403),
   combined +0.0005 (0.0016; 396), assists +0.0030 (0.0014; 418). Not distinguishable from nothing overall; solo
   below the book by six give-or-takes, assists above by two, as at the close of week 12. E2's own read: margin
   -0.0006, give or take 0.0020, 4 of 4 weeks: holds. Background, in-sample: all weeks +0.0049 (give or take
   0.0020; t +2.4) on 4,028 lines.
2. **The record.** Thursday: no pick, no lock, no parlay (none is built). Of the 11 players' solo lines two were
   flagged (Nohl Williams and Trent McDuffie, 2.5 solo against 3.5 combined, 71%); on both the engine's side was
   the Over (a solo Over on a flagged line is no pick; the model had 2.8 and 3.1 against 2.5), so neither was
   played. Williams had 0 and McDuffie 4: the flagged board 1-1. Bolton (5.5 on 10.5, 52%) and Tranquill (4.5 on
   8.5, 53%) were unflagged solo Unders, so C leans. No combined Under reached the pick test.
   - **Since the engine (unchanged): 103-86 (54%, likely range 44% to 65%), +10.32 at 1 a bet, +5.74 on 71.3
     staked (+8.0%; flat +5.5%); the win chance said 58%.** A 14-9 (61%, 40% to 79%), B 21-9 (70%, 51% to 84%), C
     68-68 (closed 2026-11-24). B ahead of C; A behind B; the ranges overlap. The replays: A 75%, B 66%,
     combined-Under C 59%.
   - Side and market, position, locks (6-1 since the engine; 16-5 to date), the assists trial (21-22): unchanged.
   - **Combined-Under C picks (H2, from week 13): none yet.**
   - **Sleepers:** Nick Bolton solo Under 5.5 (sleeper B) won with 4. All since frozen 46-41: solo Unders 24-19
     (A 15-9, B 8-7, C 1-3), combined Overs 22-22 (off).
   - **The C leans, 1 unit each: Thursday 2-2, -0.43.** Won: Bolton solo Under 5.5 (4), Quentin Lake solo Over
     2.5 (10). Lost: Tranquill solo Under 4.5 (6), George Karlaftis assists Over 1.5 (1). **Assists Unders: none on
     the slate.** Since 2026-11-24 (results.json, weeks 12 and 13): 38-42; assists Unders 14-7 (+5.95), solo Unders
     12-15 (-3.84), combined Unders 4-5 (-1.83), solo Overs 7-10 (-4.36), combined Overs 0-3, assists Overs 1-2.
   - **Stakes:** nothing staked on the slate day. No slate day lost more than 15 units.
3. **Calibration since the engine (189 bets, unchanged).** Win chance said 58%, hit 54% (by bucket 48 / 52 / 57 /
   63 / 67 / 72%, hit 38 / 59 / 63 / 58 / 50 / 57%); the model's own chance said 64%, hit 54% (37 / 56 / 67 / 56 /
   58 / 67% hit at 52 / 58 / 63 / 67 / 75 / 83% said). Open issue 24a stands.
4. **Luck or skill:** no pick, so no week 13 row in the luck table. The board, no model (10 lines a market, one
   game): the Over won 50% on combined (book's fair chance 49%), 60% on solo (54%), 70% on assists (49%). A board
   of ten lines says nothing about the market's level; the Over side of the solo and assists boards won, which is
   why the two Under leans split and the solo Over lean won.
5. **Conditions on trial** (weekly log): H1 A 23 of 30, 14-9: running. H1 B 30 of 40, 21-9: running. H1 C 100 of
   100: applied 2026-11-24. H1 unflagged solo Unders 40 of 40: applied 2026-11-24. **H2 combined-Under C picks 0
   of 40: running.** E4 19 of 30, 13-6. E6 Overs 40 of 40, 18-22: "read it now", every Over a lean since 11-24 (the
   candidate in effect). S3 189 picks, running. E5 locks 6-1. E2 holds (-0.0006, give or take 0.0020; 4 of 4
   weeks). R1: A sleepers met 2026-11-27 (review the owner's, open); solo-Under sleepers passed 2026-11-30. Nothing
   newly at its count.
6. **Candidates in the shadow, since week 10** (1,217 lines, 4 weeks counted, week 13 one game): the flat weight of
   0.5 +0.0005 (give or take 0.0001; t +3.6); the centred combined gap -0.0004 (t -1.0); the solo level for lined
   players -0.0000 (t -0.2). The flat weight clears two standard errors; R6's second test (positive in three of
   four weeks) needs week 13 whole. None adopted.
7. **The misses:** none; no pick lost. (Among the leans, Tranquill had 6 solo on 4.5, 11 combined; Kansas City's
   linebackers Bolton and Tranquill both had 11.)
8. **Internal validation** (scratch daily, 33,228 games, 721 projections for week 13, level for lined players
   1.005): no flag. Final projection against the factor model, deviance: 2024 1.4060 against 1.4420, 2025 1.3411
   against 1.3922, 2026 1.3148 against 1.3744; overall -0.0473 (t -11.8), regulars -0.0178 (t -3.7). Regulars'
   bias +0.020 overall, +0.132 in 2026. No factor "hurts"; none out of the model is a "candidate"; role shift at
   t -1.98 on 417 regulars (bar -2), unchanged. Next man up: 1,005 games, 12% low. Tails 5.2% below the 5th
   percentile, 4.8% above the 95th.
9. **Open issues 1 to 6:** (1) -0.0006 (t -0.6) on 1,217 lines; solo the losing market. (2) one game's board says
   nothing about the level; 2026 regulars' bias +0.13 a game. (3) A 14-9, B 21-9: no new grade. (4) linemen: no
   bet (Karlaftis assists Over lean lost); 5-8 since the engine. (5) next man up: no pick. (6) Overs: none staked;
   Over leans 1-1.
10. **What changed:** nothing; rule changes are the owner's. **For the owner:** (a) the odds key ends 2026-12-10,
    a week from now: the live pulls need another key in `ODDS_API_KEY` by then (open issue 7), and about 9,150
    December credits were unspent on 12-01; (b) the A sleepers' review (R1) is still open. Watch on Sunday: H2's
    first combined-Under C picks, A to 30 (needs 4 of the next 7 at 60%, and to pass B), B to 40.

### Week 12, opened Friday 2026-11-27 with Wednesday's and Thursday's slates, Friday to Sunday added Monday 2026-11-30, Monday night added that night, closed Tuesday 2026-12-01 (standing post-mortem and the owner's session; measures only, nothing changed)

**The week closed on the official box score (Tuesday 2026-12-01, 8:30 am MST, standing post-mortem). The owner's
Monday-night block below stands: every figure in it matches the official grading (no stat correction in week 12;
Dodson 9, Moehrig 5 solo, Lloyd 5 solo). What it could not have, added here: Monday's 32 closing lines took the
scoreboard since week 10 from +0.0002 to -0.0004 (give or take 0.0011), and solo to -0.0056 (give or take 0.0009).
The flat weight of 0.5 in the shadow now reads t +3.9. No condition met; no slate day lost 15 units; no defect.**
Grading had landed: `data/weekly_five.md` generated 2026-12-01 10:16 UTC, nine hours after Monday's kickoff (01:15
UTC). Checked against a scratch daily (results.json, backtest.json; Python 3.12).

1. **Scoreboard since week 10 (out of sample): 1,188 lines, book 0.6821, model alone 0.6916, engine 0.6826: the
   engine is worse than the book by 0.0004, give or take 0.0011 (t -0.4).** Week 12 closed on 470 lines: -0.0012
   (it read +0.0005 on 438 before Monday: Monday's 32 lines cost about 0.025 a line, a game in which Tampa threw 46
   times and Carolina's tacklers went Over). By market since week 10: solo -0.0056 (give or take 0.0009; 393),
   combined +0.0008 (0.0017; 387), assists +0.0034 (0.0015; 408). Not distinguishable from nothing overall. Solo is
   below the book by six of its give-or-takes and assists above by two; with three weeks as the clusters these
   give-or-takes are themselves rough (solo's was 0.0015 yesterday). E2 is read on the overall margin after week 13
   (-0.0004, give or take 0.0022, 3 of 4 weeks): running. Background, in-sample: all weeks +0.0045 (give or take
   0.0020; t +2.2) on 3,744 lines.
2. **The record.** Monday 0-3 (-3.00 at 1 a bet, -2.25 on 2.25 staked). **Week 12 closed: 12-9 (57%), +0.18 at 1 a
   bet, +0.20 on 15.25 staked; win chance said 62%.** A 6-4, B 6-4, C 0-1 (Dodson, a C combined Under at -140 under
   H2's price, logged on 11-30 but in week 12, so outside H2's count). By slate day: Wednesday 2.0 units, +0.55;
   Thursday 7.0, -1.45 (largest game Eagles at Cowboys 3.0, -1.33); Friday none; Sunday 4.0, +3.35 (largest games
   1.5 each); Monday 2.25 on one game, -2.25. No slate day lost more than 15 units.
   - **Since the engine: 103-86 (54%, likely range 44% to 65%), +10.32 at 1 a bet, +5.74 on 71.3 staked (+8.0%;
     flat +5.5%); the win chance said 58%.** A 14-9 (61%, 40% to 79%), B 21-9 (70%, 51% to 84%), C 68-68 (50%, 39%
     to 61%). B ahead of C; A behind B; A and B overlap entirely, and A's range covers C's point. The replays gave
     A 75%, B 66%, combined-Under C 59%.
   - Side and market: Under solo 57-43 (+8.10), Under combined 15-8 (+5.90), Under assists 12-12, Over solo 6-9,
     Over combined 4-4, Over assists 9-10. Position: LB 52-45, S 24-20, CB 22-13 (+6.48), DL 5-8 (-3.55).
   - Locks: none Monday; since the engine 6-1; every lock 16-5, +6.91. No parlay. No assists bet (21-22 since the
     engine).
   - **Sleepers:** Monday 0-2 (Lloyd and Will Lee III, solo Unders, 5 each); week 12 8-7. All since frozen 45-41,
     -8.18: solo Unders 23-19 (passed R1 at their 40th, 23-17), A sleepers 15-9, combined Overs 22-22 (off).
   - **The C leans, week 12 closed: 36-40, -7.61 (one void).** Monday 2-5. By kind: **assists Unders 14-7 (+5.95)**,
     solo Unders 11-14 (-3.77), combined Unders 4-5 (-1.83), solo Overs 6-10 (-5.01), combined Overs 0-3 (-3.00),
     assists Overs 1-1. Combined Unders at -140 or longer (H2's kind) 3-5 as leans plus Dodson's pick, 3-6:
     background only.
3. **Calibration since the engine (189 bets).** Win chance said 48 / 52 / 57 / 63 / 67 / 72%, hit 38 / 59 / 63 / 58
   / 50 / 57% (32 / 44 / 38 / 38 / 30 / 7); overall said 58%, hit 54%. The model's own chance said 52 / 58 / 63 / 67
   / 75 / 83%, hit 37 / 56 / 67 / 56 / 58 / 67% (38 / 32 / 30 / 36 / 50 / 3); overall said 64%, hit 54%. The win
   chance four points high, the model's own ten, all of it at 65% and above (open issue 24a). Monday said 65% (win
   chance) and hit none.
4. **Luck or skill (luck table, week 12):** 21 Under picks hit 57% where 52% of 487 lines went Under: lift +5, beat
   the close 60%; the table calls it "the market went our way". The board, no model, week 12: the Over won 47% on
   combined (book's fair chance 49%), 48% on solo (49%), 47% on assists (50%): the market sat within two or three
   points of its price, so little of the week was the market's level, and five points of lift on 21 picks is noise.
   The close is not read until open issue 12 is settled.
5. **Conditions on trial** (weekly log): H1 A 23 of 30, 14-9: running. H1 B 30 of 40, 21-9: running. H1 C 100 of
   100, 45-55: applied 2026-11-24. H1 unflagged solo Unders 40 of 40, 17-23: applied 2026-11-24. H2 combined-Under
   C picks 0 of 40: running from week 13. E4 19 of 30, 13-6. E6 Overs 40 of 40, 18-22: "read it now"; every Over is
   a lean since 2026-11-24, the candidate in effect. S3 189 picks: ladder +8.0% against flat +5.5%, running. E5
   locks 6-1. E2 -0.0004 (give or take 0.0022), 3 of 4 weeks. R1: A sleepers met 2026-11-27, review the owner's;
   solo-Under sleepers passed. Nothing newly at its count.
6. **Candidates in the shadow, since week 10** (1,188 lines, three weeks): **the flat weight of 0.5, +0.0006 (give
   or take 0.0001; t +3.9)**, past two standard errors for the first time since Thursday (t +1.8 yesterday); R6
   also needs it positive in three of four weeks, so week 13 decides, and a give-or-take from three weeks swings
   (0.0002 to 0.0001 in a night). Centred combined gap -0.0004 (t -0.9); solo level for lined players -0.0000
   (t -0.1). None adopted.
7. **The misses (Monday's three, official box score and the stats feed's snaps):** two within one tackle (Lloyd 5
   on 4.5 solo; Dodson 9 on 8.5), one by two (Moehrig 5 on 3.5 solo, projected 2.7). Carolina's defence played 71
   snaps against 66.7 expected (+6%, about 0.2 of a tackle for a safety). Moehrig played 89% of them against 96%
   expected, Lloyd 94% against 95%, Dodson 93% against 88% (new role, flagged). So no snap or role cause for
   Moehrig: the volume was Tampa's 46 passes trailing (owner's point 1), which the model has no way to forecast
   (pitfall: plays faced). Nothing else can be shown.
8. **Internal validation** (scratch daily, 33,190 games, week 13's 721 projections): no flag. Final projection
   against the factor model, deviance: 2024 1.4052 against 1.4420, 2025 1.3412 against 1.3922, 2026 1.3120 against
   1.3722; overall -0.0477 (t -11.9), regulars -0.0171 (t -3.6). Regulars' bias +0.018 overall, +0.117 in 2026. No
   factor "hurts"; none out of the model is a "candidate"; role shift still at t -1.98 on 417 regulars (bar -2).
   Next man up: 1,005 games, 12% low. Tails 5.5% below the 5th percentile, 4.9% above the 95th.
9. **Open issues 1 to 6:** (1) -0.0004 (t -0.4) on 1,188 lines; solo the losing market, now clearly. (2) week 12's
   boards ran within three points of the book's level; 2026 regulars' bias +0.12 a game. (3) A 14-9, B 21-9, C
   68-68: A not ahead of B; seven A picks to H1's read. (4) linemen: none Monday; 5-8 since the engine. (5) next
   man up: no pick. (6) Overs: none staked; Over leans 7-14 in week 12.
10. **What changed:** nothing; rule changes are the owner's. **For the owner:** (a) the odds plan reset today and the
    key ends 2026-12-10 (open issue 7); (b) the A sleepers' review (R1) is still open; (c) solo is where the engine
    loses to the book (-0.0056 since week 10): E2's read after week 13 is on all markets, and P6's revert names the
    solo margin; (d) the flat weight of 0.5 has passed R6's two standard errors on three weeks and needs week 13.
    Watch in week 13: H2's first combined-Under C picks (count to 40), A to 30 (needs 4 of the next 7 to stay at
    60%, and to pass B), B to 40, role shift's t.

**Monday night's slate (written Monday 2026-11-30, 10:45 pm MST, the owner's session, from ESPN's box score and a
scratch daily that grades it live; the standing post-mortem checks it on the official box score Tuesday). Panthers
38, Buccaneers 20. 0-3: -3.00 units at 1 a bet, -2.25 on 2.25 staked. Week 12 closes 12-9, +0.18 at 1 a bet,
+0.20 on 15.25 staked (A 6-4, -0.28 on 10; B 6-4, +0.73 on 5; C 0-1, -0.25).** The three picks, all on Carolina's
defence: Tre'von Moehrig solo U3.5 (A, -173) had 5; Devin Lloyd solo U4.5 (A, -142) had 5; Tyrel Dodson combined
U8.5 (C, -140, a week-12 pick, so not in H2's count, which starts in week 13) had 9.
1. **Volume was not the cause.** Tampa gave Carolina 54 tackle opportunities (31 completions, 17 carries, 6 sacks)
   against the 51 the model expected: 6% more. Carolina's tackles went to the three players backed: Dodson 9 (7
   solo), Lloyd 6 (5), Moehrig 6 (5), Will Lee III 8 (5). Tampa threw 46 times trailing, and completions are what a
   safety tackles on.
2. **The misses.** Lloyd and Dodson were within one tackle of their lines; Moehrig was two over (5 against a
   projection of 2.7). Bobby Okereke (CAR LB, 6.9 tackles a game projected) was ruled Out by the morning run: the
   model read Dodson as a new role (2.1 times his snaps) but gave Lloyd no lift, by design: the vacancy rule
   over-projects its rows at every weight and was rejected (rejected register, 2026-10-30 and 2026-11-09, 213 rows).
   One game is not new evidence against that. Moehrig's line moved from 3.5 to 2.5 at DraftKings before kickoff
   (Under 2.5 +137 a lean, also lost); the A at 3.5 stood as logged.
3. **Since the engine (weeks 10 to 12): 103-86 (54.5%), +10.3 at 1 a bet, +5.7 on 71.3 staked. A 14-9 (61%), B
   21-9 (70%), C 68-68.** The grade order holds only between B and C: A trails B, and the ranges overlap widely (A
   40% to 79%, B 51% to 84%). H1 A is at 23 of 30: it stays at 30 only at 60% or better *and* ahead of B and C, so
   the next seven A picks decide it (at 14-9 A needs 4 of 7 for 60%, and to pass B on top). H1 B 30 of 40.
4. **Leans and sleepers.** Week 12 C leans 36-40 (one void, Will Anderson Jr., open issue 29 fixed); Monday's 2-5
   (assists Unders 2-1: Trotter U4.5 and Dodson U3.5 won, Wheatley U2.5 lost). Sleepers 8-7 for the week; Lloyd
   and Will Lee III lost Monday.
5. **E6 Overs (40 of 40, 18-22, "read it now")** stays as written on 2026-11-26: since 2026-11-24 every Over that
   could be a pick is a C and so a lean, which is E6's candidate in effect. Nothing to apply.
6. **Alternate lines (the owner's Stake parlays, changelog 2026-12-01).** Monday's two A picks a tackle up:
   Moehrig U4.5 lost (5), Lloyd U5.5 won (5), so the +1 parlay (-127 at Stake) lost; two up (U5.5, U6.5) both won.
   The model gave the +1 legs 82% and 77%. The running tally of A picks with tackles added, weeks 8 to 12: **+1,
   37 of 41 legs (90%, the model about 80%), four of five Sundays; +2, 40 of 41 (98%, the model about 90%)**.
   Still a small sample and never graded on real alternate prices.
7. **Nothing changed.** The scoreboard since week 10 (1,156 lines, +0.0002, give or take 0.0010) does not count
   Monday's closing lines until the official box score lands.

**Friday's and Sunday's slates (written Monday 2026-11-30, 8:45 am MST). Sunday 6-0, +5.32 units at 1 a bet, +3.35
on 4.0 staked; Friday's one game had no pick. Week 12 through Sunday 12-6, +3.18 at 1 a bet, +2.45 on 13.0 staked.
The scoreboard since week 10 is level with the book (+0.0002, give or take 0.0010). The solo-Under sleepers reached
R1's 40 at 23-17 (57.5%) and pass. No new condition met; no slate day lost money. One small record-keeping defect
in the C leans (point 7a).** Grading had landed: `data/weekly_five.md` generated 2026-11-30 10:16 UTC, nine hours after
the last Sunday kickoff (Raiders at Browns, 01:20 UTC). Eleven games: Broncos at Steelers (Friday), ten on Sunday.
Picks only at the noon games: the afternoon and night games were pulled (line log, 20:06 and 00:21 UTC) and priced,
with 13 leans and no pick. Monday's game (Panthers at Buccaneers) is added on Tuesday. Checked against a scratch
daily (results.json, backtest.json; it needs Python 3.12, the pinned numpy has no 3.11 wheel): every figure below
matches the weekly log. These are the last slates under the rules of 2026-11-24; H2 (combined Unders at -140 or
longer staked as C) is live from week 13.

1. **Scoreboard since week 10 (out of sample): 1,156 lines, book 0.6810, model alone 0.6894, engine 0.6808: the
   engine is better than the book by 0.0002, give or take 0.0010 (t +0.2).** Week 12 through Sunday (438 lines):
   +0.0005 (it read -0.0034 on Thursday's 114). By market since week 10: solo -0.0033 (give or take 0.0015; 382
   lines), combined +0.0011 (0.0016; 377), assists +0.0028 (0.0013; 397). Not distinguishable from nothing after
   three weeks. Solo is still two give-or-takes below the book, assists two above; they cancel. E2's own read
   (weeks as the unit): +0.0002, give or take 0.0021, 3 of 4 weeks. Background, in-sample: all weeks +0.0048 (give
   or take 0.0020; t +2.4) on 3,712 lines.
2. **The record.** Friday: no pick (leans only). Sunday **6-0, +5.32 units at 1 a bet, +3.35 on 4.0 staked**, every
   bet a solo Under on a flagged line at a noon game: Ventrell Miller Under 3.5 (A; 2, -141), Demetrius Knight Jr.
   Under 4.5 (A; 4, -149), Bryan Cook Under 3.5 (B; 3, -104), C.J. Henderson Under 3.5 (B; 0, -103), Justin Walley
   Under 3.5 (B; 2, +116), Tony Adams Under 3.5 (B; 2, -118). LB 2-0, S 2-0, CB 2-0. No lock (both A picks' model
   chance, 66% and 67%, under the floor of 70); no parlay.
   - **Week 12 through Sunday: 12-6 (67%), +3.18 at 1 a bet, +2.45 on 13.0 staked (+19%).** A 6-2, B 6-4. The win
     chance said 62%.
   - **Since the engine: 103-83 (55%, likely range 45% to 66%), +13.32 units at 1 a bet, +7.99 on 69.1 staked
     (+11.6%; flat +7.2%); the win chance said 58%.**
   - By grade: A 14-7 (67%, 44% to 83%; +2.92 at 1 a bet), B 21-9 (70%, 51% to 84%; +9.60), C 68-67 (closed at
     2026-11-24; +0.79). B is ahead of A in the point estimate and both are well ahead of C; A and B overlap
     entirely, B's range now clears C's point estimate. The replays gave A 75%, B 66%, combined-Under C 59%.
   - By side and market: Under solo 57-41 (+10.10), Under combined 15-7, Under assists 12-12, Over solo 6-9, Over
     combined 4-4, Over assists 9-10 (the last five closed with C). By position: LB 52-43, CB 22-13 (+6.48), S 24-19,
     DL 5-8 (-3.55).
   - Solo Unders on a flagged line 35-16 (69%) since the engine.
   - **Locks:** none this weekend; since the engine 6-1; every lock to date 16-5, +6.91.
   - **Sleepers, their own record:** 2-2 (-0.57): Knight and Miller won, Derek Stingley Jr. Under 2.5 (4) and
     Carson Schwesinger Under 5.5 (7) lost, both passes. Week 12 8-5. All since frozen 45-39, -6.18: solo Unders
     **23-17 (57.5%) at 40 of 40: R1's bar is 55%, so they pass and stay**; A sleepers 15-9; combined Overs 22-22
     (off since 11-24).
   - **The assists trial:** no assists bet; since the engine 21-22.
   - **Stakes by slate day** (no cap): Friday none. Sunday 4.0 units on six bets, +3.35; largest games Titans at
     Jaguars and Saints at Bengals, 1.5 units each, +1.13 and +1.15. No slate day lost more than 15 units.
   - **The C leans, 1 unit each:** Friday 1-1 (Justin Strnad assists Under won, Alex Singleton solo Over lost);
     Sunday 18-20, one pending (point 7a); the weekend 19-21, -4.27. **Assists Unders 6-4 (+1.21)**, solo Unders
     6-4 (+1.87), combined Unders 1-3 (-2.29), solo Overs 5-8 (-4.11), combined Overs 0-2, assists Over 1-0.
     Week 12 in all: 34-35, -4.84: assists Unders 12-6 (+4.72), solo Unders 11-11 (-0.77), combined Unders 4-5
     (-1.83), solo Overs 6-10 (-5.01), combined Overs 0-2, assists Overs 1-1. The combined Unders that H2 would
     have staked (-140 or longer) went 3-5 in week 12 (CJ Allen -140 won; Micah McFadden, Tony Adams, Abdul Carter
     lost); background only, since weeks 10 to 12 helped choose H2 and its count starts at week 13.
3. **Calibration since the engine** (186 bets). Win chance: said 48% / 52% / 57% / 63% / 67% / 72%, hit 38% / 59% /
   63% / 61% / 52% / 57% (32 / 44 / 38 / 36 / 29 / 7); overall said 58%, hit 55%. The model's own chance: said 52% /
   58% / 63% / 67% / 75% / 83%, hit 37% / 56% / 67% / 57% / 60% / 67% (38 / 32 / 30 / 35 / 48 / 3); overall said 64%,
   hit 55%. The same shape as Thursday, a little closer: the win chance three points high, the model's own nine,
   most of it at 65% and above (open issue 24a). This weekend: said 59% and 63%, hit 6 of 6.
4. **Luck or skill** (luck table, week 12 through Sunday). Solo Unders 18 picks hit 67% where 53% of 148 solo lines
   went Under: lift +13, beat the close 57%: "we picked well", the first live week in which lift, the close and the
   record point the same way. Most of it is the flag, not selection inside it: the flagged solo lines (book share
   58%+, line log and box scores) went Under 26 of 38 (68%) this weekend and 34 of 54 (63%) over the week, the
   unflagged ones 35 of 71 (49%) and 48 of 95 (51%). The picks beat the flagged board (12-6 against 63%), by six
   picks of noise. The board, no model, week 12: the Over won 47% on combined (book's fair chance 49%), 47% on solo
   (48%) and 47% on assists (49%); this weekend 49% on combined, 44% on solo, 54% on assists. So the week was not
   the market's level: Thursday's Under-heavy combined and assists boards evened out, and the weekend's assists
   board ran slightly Over, which the assists-Under leans won through anyway. The close is not read until open
   issue 12 is settled.
5. **Conditions on trial** (weekly log): H1 A 21 of 30, 14-7 (67%): running. H1 B 30 of 40, 21-9 (70%): running.
   H1 C 100 of 100, 45-55: applied 2026-11-24. H1 solo Unders off the flag 40 of 40, 17-23: applied 2026-11-24.
   **H2 combined-Under C picks: 0 of 40, starts week 13.** E4 the old A rule 18 of 30, 13-5. E6 Overs 40 of 40,
   18-22: "read it now", every Over a lean since 2026-11-24 (the candidate in effect), not applied as a rule. S3 186
   picks, running (ladder +11.6% against flat +7.2%). E5 locks 6-1. E2 3 of 4 weeks, +0.0002 (give or take 0.0021):
   running. R1 (counted here from results.json; the weekly log does not count it): solo-Under sleepers 23-17 at 40,
   **pass**; A sleepers met on 2026-11-27 (13-7 over their first 20), the A rule's review is the owner's, still
   open. Nothing reached its count this weekend that is not applied or passed.
6. **Candidates in the shadow, since week 10** (1,156 lines, three weeks): the flat weight of 0.5, +0.0004 (give or
   take 0.0002; t +1.8; it read t +3.1 on Thursday); the combined gap centred on the week's mean -0.0005 (t -1.0);
   the solo level for lined players +0.0001 (t +0.4). None meets R6's two standard errors with three of four weeks.
   None adopted.
7. **The misses:** none; the slate's six bets all won. (a) **Defect, small: a C lean on a player who did not play
   stays "Pending" for good.** Will Anderson Jr. (Texans) solo Under 1.5 at +133, logged at the noon pull, has no
   box-score row although the Texans have theirs (Andru Phillips, Giants, the same, with a lean in the line log only).
   `grade.grade_leans` has no did-not-play branch; the picks' grader voids such a bet (`pipeline/grade.py`, line
   858). Unstaked, and W-L counts leave Pending out, so no record is wrong, but the leans' "pending" count will
   never clear. Open issue 29; for the owner's session.
8. **Internal validation** (scratch daily, 33,149 games, 823 projections for week 12, level for lined players
   1.0035): no flag. Final projection against the factor model by fold, deviance: 2024 1.4076 against 1.4419, 2025
   1.3415 against 1.3923, 2026 1.3171 against 1.3761; overall -0.0463 (t -11.4), regulars -0.0156 (t -3.4).
   Regulars' bias +0.016 overall, +0.128 in 2026. No factor "hurts"; none out of the model is a "candidate", but
   role shift is at t -1.98 on the 417 regulars it moves, 0.02 from the bar of -2 (it was -1.8 on Thursday): if it
   crosses, the full test is due. Next man up: 1,009 games, 12% low. Tails 5.3% below the 5th percentile, 4.6%
   above the 95th.
9. **Open issues 1 to 6:** (1) the edge on live weeks: +0.0002 (t +0.2) on 1,156 lines; solo still below the book.
   (2) the model below the book: week 12's boards ran within two points of the book's level in every market; the
   2026 regulars' bias is +0.13 a game. (3) grade order: A 14-7, B 21-9, C 68-67; B ahead of C, A not yet ahead of
   B. (4) the linemen pocket: no lineman bet this weekend; 5-8 since the engine. (5) next man up: no pick; 1,009
   games, 12% low. (6) Overs: none staked; Over leans 6-10 this weekend, 7-13 in week 12.
10. **What changed:** nothing; rule changes are the owner's. **For the owner:** (a) the odds plan resets tomorrow,
    2026-12-01, and the key ends on 2026-12-10 (open issue 7; the December exploration starts 12-01); (b) the A
    sleepers' review (R1) is still open; (c) the lean-grading defect (point 7a, open issue 29). What to watch on
    Monday night and in week 13: H2's first combined-Under C picks, A reaching 30 (needs 9 more) and B 40 (10 more),
    and role shift's t on regulars.

**Wednesday's and Thursday's slates (written Friday 2026-11-27, 8:30 am MST). The first slates under the rules of
2026-11-24 (only A and B staked): 6-6, -2.14 units at 1 a bet, -0.90 on 9.0 staked. A 4-2, B 2-4. The scoreboard
since week 10 is level with the book (-0.0004, give or take 0.0015). One condition the register wrote down has
reached its count and is met: R1's A sleepers, 13-7 (65%) over their first 20, under 70% (point 5). Not applied.**
Grading had landed: `data/weekly_five.md` generated 2026-11-27 10:16 UTC, nine hours after the last Thanksgiving
kickoff (Chiefs at Bills, 01:20 UTC). Four games: Packers at Rams (Wednesday), Bears at Lions, Eagles at Cowboys,
Chiefs at Bills (Thursday). 17 rows logged, 12 counted bets, every one a solo Under on a flagged line; no void.
Friday's game (Broncos at Steelers) is added on Monday. Checked against a scratch daily (results.json,
backtest.json): every figure below matches the weekly log.

1. **Scoreboard since week 10 (out of sample): 832 lines, book 0.6810, model alone 0.6905, engine 0.6814: the
   engine is worse than the book by 0.0004, give or take 0.0015 (t -0.3).** Week 12 so far (114 lines): -0.0034.
   By market since week 10: solo -0.0083 (give or take 0.0045; 274 lines), combined +0.0015 (0.0019; 271), assists
   +0.0052 (0.0039; 287). Not distinguishable from nothing after two weeks and four games. Solo is the weak market
   again, nearly two give-or-takes below the book; assists and combined lean better. Background, in-sample: all
   weeks +0.0051 (give or take 0.0021; t +2.4) on 3,388 lines.
2. **The record.** Wednesday **2-1** (+0.53 at 1 a bet, +0.55 on 2.0 staked): Josh Wallace Under 3.5 (A; 2),
   Brandon Cisse Under 2.5 (B; 1, -104) won; Evan Williams Under 4.5 (B; 8, +109) lost. Thursday **4-5** (-2.66 at
   1 a bet, -1.45 on 7.0 staked): won George Karlaftis Under 2.5 (A, lock; 0), Jihaad Campbell Under 4.5 (A; 3),
   Derrick Barnes Under 3.5 (A; 3), T.J. Edwards Under 3.5 (B; 3); lost Joey Porter Jr. Under 2.5 (A, lock; 5),
   Jaylon Johnson Under 3.5 (A; 4), Jeremiah Trotter Jr. Under 6.5 (B; 7), Quinyon Mitchell Under 2.5 (B; 3, +134),
   Cole Bishop Under 3.5 (B; 5).
   - **Week 12 so far: 6-6 (50%), -2.14 units at 1 a bet, -0.90 on 9.0 staked (-10%).** The win chance said 63%,
     the model's own 68%. By grade A 4-2 (+0.33 at 1 a bet), B 2-4. By position: LB 3-1, CB 2-3, S 0-2, DL 1-0.
   - **Since the engine: 97-83 (54%, likely range 43% to 64%), +8.00 units at 1 a bet, +4.64 on 65.1 staked
     (+7.1%; flat +4.4%); the win chance said 58%.**
   - By grade: A 12-7 (63%, 40% to 82%; +1.54 at 1 a bet), B 17-9 (65%, 45% to 81%; +5.66), C 68-67 (closed at
     2026-11-24; +0.79). A and B are level and their ranges overlap entirely; the replays of three seasons gave 75%
     and 66%.
   - By side and market: Under solo 51-41 (+4.78), Under combined 15-7, Under assists 12-12, Over solo 6-9, Over
     combined 4-4, Over assists 9-10 (the last five closed with C). By position: LB 50-43, CB 20-13, S 22-19, DL
     5-8 (-3.55).
   - Solo Unders on a flagged line 29-16 (64%) since the engine; this slate 6-6.
   - **Locks:** 1-1 (Karlaftis won, Porter lost); since the engine 6-1; every lock to date 16-5, +6.91. Porter was
     an A and a lock with the share model expecting 68% of the snaps (point 7). No parlay (none is built since
     2026-11-24).
   - **Sleepers, their own record:** 6-3 (+0.56), all solo Unders (the combined Overs are off). All since frozen
     43-37, -5.61: solo Unders 21-15 (58%, 36 of R1's 40), combined Overs 22-22 (closed).
   - **The assists trial:** no assists bet (every assists pick would be a C, so a lean); since the engine 21-22.
   - **Stakes by slate day** (no cap): Wednesday 2.0 units on one game, +0.55. Thursday 7.0 units, -1.45; largest
     game Eagles at Cowboys, 3.0 units on four bets, -1.33. No slate day lost more than 15 units.
   - **The C leans, 1 unit each (`data/leans.csv`, graded in results.json): 15-14, -0.57.** Combined Unders 3-2
     (+0.46), assists Unders 6-2 (+3.51), solo Unders 5-7 (-2.63), solo Overs 1-2 (-0.90), assists Over 0-1. The
     review's clause (a kind that clears 52.4% over 40 more, combined Unders first) has 5 of 40 combined Unders.
     The line log has no "why" column and keeps only each line's last read (27 C-lean rows this week against 29
     logged), so `data/leans.csv` is the record of the leans, as the changelog of 2026-11-25 says.
3. **Calibration since the engine** (180 bets). Win chance: said 48% / 52% / 57% / 63% / 67% / 72%, hit 38% / 57% /
   62% / 58% / 52% / 57% (32 / 42 / 37 / 33 / 29 / 7); overall said 58%, hit 54%. The model's own chance: said 52% /
   58% / 63% / 67% / 75% / 83%, hit 37% / 53% / 66% / 53% / 60% / 67% (38 / 30 / 29 / 32 / 48 / 3); overall said
   64%, hit 54%. The same shape: the win chance about four points high and flat above 60%, the model's own chance
   about ten points high, most of it at 65% and above (open issue 24a). This slate: said 63% and 68%, hit 50%.
4. **Luck or skill** (luck table, week 12 so far). Unders 12 picks hit 50% where 61% of 119 lines went Under: lift
   -11, beat the close 67%: "we picked badly". The board, no model: the Over won 40% on combined (book's fair chance
   48%), 28% on assists (48%) and 51% on solo (48%). So the combined and assists boards ran far Under, eight and
   twenty points, and the solo board, where every staked pick was, ran slightly Over. The flag itself: flagged solo
   lines (book share 58%+, from the line log and the box scores) went Under 8 of 16 (50%) against 64% and 68% in
   weeks 10 and 11; unflagged ones 13 of 24 (54%). The picks hit exactly the flagged board's rate: this slate was
   the flag not working on a board of 16 lines, not selection inside it. The leans that won were the kinds riding
   the market's level (assists and combined Unders). No kind of pick has lift, the close and the record agreeing;
   the close is not read until open issue 12 is settled.
5. **Conditions on trial** (weekly log): H1 A 19 of 30, 12-7 (63%): running. H1 B 26 of 40, 17-9 (65%): running.
   H1 C 100 of 100, 45-55: applied 2026-11-24. H1 solo Unders off the flag 40 of 40, 17-23: applied 2026-11-24. E4
   the old A rule 16 of 30, 11-5. **E6 Overs 40 of 40, 18-22: "read it now", not applied as a rule; since
   2026-11-24 every Over that could be a pick is a C and so a lean, which is the candidate in effect.** S3 180
   picks, running (ladder +7.1% against flat +4.4%). E5 locks 6-1. E2 3 of 4 weeks, margin -0.0004 (give or take
   0.0031): running. R1 (counted here from results.json by kickoff; the weekly log does not count it): combined
   Overs applied 2026-11-24; solo-Under sleepers 21-15 at 36 of 40 (they fail at 40 only if all four left lose).
   **Met: R1's A sleepers, 13-7 (65%) over their first 20 since the freeze** (10-5 before this week, then Byron
   Young, Barnes and Shemar James won, Porter and Quinnen Williams lost; the 20th falls at the end of the 21:30 UTC
   kickoff, so no tie decides it). The register: "the A rule is reviewed if A sleepers hit under 70% over their
   next 20". The A rule is the sleeper's own grade (model's chance, steady role, the game's volume); a pick's A
   needs only a sleeper of any grade, so neither the picks nor the stakes depend on it. A review is the owner's
   decision, now or at 2026-12-08.
6. **Candidates in the shadow, since week 10** (832 lines, three weeks): **the flat weight of 0.5, +0.0008 (give or
   take 0.0003; t +3.1)**; R6 also asks for three of four weeks, decided after 2026-12-08. The combined gap centred
   on the week's mean -0.0010 (t -3.9), worse. The solo level for lined players -0.0002 (t -0.5). None adopted.
7. **The misses** (six losses; ESPN box scores, the stats feed's snap counts, the model's numbers in
   `data/picks.csv` and `data/cache/projections.csv`): three within one tackle (Johnson 4 on 3.5, Trotter 7 on 6.5,
   Mitchell 3 on 2.5), one by two (Bishop 5 on 3.5: 100% of 53 snaps against 88% expected, the Bills' defence 12
   snaps under its 65 expected), two blown. Evan Williams, 8 solo on 4.5 (model 4.4 at the pick, a B at a model
   chance of 56%): 100% of the snaps as expected (98%), and the Packers' defence played 78 snaps against 70
   expected: part of it, about half a tackle, not 3.5. Joey Porter Jr., 5 on 2.5 (model 1.7): 87% of the snaps
   against the share model's 68%, on a Cowboys' defence of about 60 snaps against 64 expected: a snap cause, shown,
   worth about half a tackle at his rate; no role flag. Trotter carried the new-role flag (a B; the checklist bars
   only A, locks and parlays). Mitchell was a B Under at +134 with the model's own number (2.8) above the line: the
   flag and the price made it a pick. Nothing else can be shown.
8. **Internal validation** (scratch daily, 32,718 games, 820 projections for week 12, level for lined players
   1.004): no flag. Final projection against the factor model by fold, deviance: 2024 1.4080 against 1.4419, 2025
   1.3410 against 1.3923, 2026 1.3179 against 1.3790; overall -0.0466 (t -11.0), regulars -0.0143 (t -2.9).
   Regulars' bias +0.011 overall, +0.131 in 2026. No factor "hurts"; none out of the model is a "candidate"
   (nearest on regulars: role shift, t -1.8; bar -2). Next man up: 985 games, 12% low. Tails 5.5% below the 5th
   percentile, 4.4% above the 95th.
9. **Open issues 1 to 6:** (1) the edge on live weeks: -0.0004 (t -0.3) on 832 lines; week 12 so far -0.0034, solo
   again. (2) the model below the book: the combined and assists boards ran Under by 8 and 20 points, the solo
   board did not; the 2026 regulars' bias is +0.13 a game. (3) grade order: A 12-7, B 17-9, level. (4) the linemen
   pocket: DL 1-0 (Karlaftis), 5-8 since the engine. (5) next man up: no pick; 985 games, 12% low. (6) Overs: none
   staked (every Over is a lean); the Over leans 1-3.
10. **What changed:** nothing; frozen until 2026-12-08. **For the owner:** (a) R1's A-sleeper review is due (point
    5); (b) the odds key ends on 2026-12-10 and the plan resets on 2026-12-01 (open issue 7); (c) E6 is still
    "read it now" in the weekly log; c_as_lean already holds the Overs as leans. No defect found. What to watch on
    Friday and Sunday: whether the flagged solo board recovers on a full slate (this slate's 16 lines went 50%),
    the solo-Under sleepers' last four of 40, and A and B as they near 30 and 40.

### Week 11, opened Friday 2026-11-20 with Thursday's slate, Sunday added Monday 2026-11-23, closed Tuesday 2026-11-24 (standing post-mortem; measures only, nothing changed)

**Monday's slate and the week closed (Tuesday 2026-11-24, 8:40 am MST). Monday 4-0. Week 11 39-31, +7.67 units at
1 a bet, +2.41 on 21.2 staked. The scoreboard since week 10 is now level with the book (+0.0000, give or take
0.0019). No new condition met; the three met on Sunday stand, not applied. One small defect found in how the H1 C
condition picks its first 100 (point 5); the verdict does not change.** Grading had landed: `data/weekly_five.md`
generated 2026-11-24 10:16 UTC, nine hours after the kickoff of Bengals at Commanders (2026-11-24 01:15 UTC). Checked
against a scratch daily (results.json, backtest.json): every figure below matches the weekly log.

1. **Scoreboard since week 10 (out of sample): 718 lines, book 0.6822, model alone 0.6910, engine 0.6821: the
   engine is level with the book, +0.0000, give or take 0.0019 (t +0.0).** Week 11 closed (338 lines): +0.0021;
   Monday's 22 lines moved it from +0.0010. By market since week 10: solo -0.0048 (give or take 0.0012; 237 lines),
   combined +0.0023 (0.0022; 234), assists +0.0026 (0.0025; 247). Not distinguishable from nothing after two weeks,
   and it could not be. Solo is still below the book by several times a give or take that two weeks cannot pin down;
   combined and assists lean better. Background, in-sample: all weeks +0.0054 (give or take 0.0022; t +2.5) on
   3,274 lines.
2. **The record.** Monday: **4-0, +3.75 units at 1 a bet, +1.19 on 1.25 staked**, every bet a solo Under on one
   game: Bryan Cook Under 3.5 (B, flagged at 64%; 2, +101), Demetrius Knight Jr. Under 4.5 (C; 3, -146), Barrett
   Carter Under 3.5 (C; 3, +125), Sonny Styles Under 4.5 (C; 3, -125). LB 3-0, S 1-0. Three of the four were C picks
   on unflagged lines, the two kinds whose conditions were met on Sunday: had those been applied, Monday would have
   been Cook alone (+0.51 at his stake). No lock (no A), no parlay.
   - **Week 11 closed: 39-31 (56%), +7.67 units at 1 a bet, +2.41 on 21.2 staked (+11.4%; flat +11.0%).** By
     grade: A 1-1, B 6-3, C 32-27. By side and market: Under solo 19-15, Under combined 6-3, Under assists 8-4,
     Over solo 2-4, Over combined 1-1, Over assists 3-4. By position: S 14-5, LB 20-15, CB 5-7, DL 0-4. Solo Unders
     on a flagged line 7-4, on an unflagged line 12-11.
   - **Since the engine: 91-77 (54%, likely range 42% to 66%), +10.13 units at 1 a bet, +5.54 on 56.1 staked
     (+9.9%; flat +6.0%); the win chance said 57%.**
   - By grade: A 8-5 (62%, 34% to 83%; +1.21 at 1 a bet), B 15-5 (75%, 51% to 90%; +8.14), C 68-67 (50%, 38% to
     63%; +0.79). B above A in the point estimate, both above C; every range overlaps the others. The replays gave
     75%, 66%, 58%.
   - By side and market: Under combined 15-7 (+6.90), Under solo 45-35 (+6.92), Under assists 12-12, Over solo 6-9
     (-3.18), Over combined 4-4, Over assists 9-10. By position: CB 18-10 (+5.82), S 22-17 (+4.92), LB 47-42
     (+3.48), DL 4-8 (-4.08).
   - Solo Unders on a flagged line 23-10 (70%); on an unflagged line 22-25 (47%). The flag still splits the two.
   - Locks: none in week 11 (Sunday's two A picks were under the lock floor of 70, Monday had no A). Since the
     engine 5-0; every lock to date 15-4, +7.38. Parlays: none Monday; week 11 0-1; to date 2-3, +0.32 on 0.5.
   - **Sleepers, their own record:** Monday 1-1: Knight solo Under 4.5 (A) won with 3; Jordan Battle combined Over
     5.5 (C) lost with 4. Week 11 13-16. All since frozen 37-34, -6.17 units: A 10-5, B 13-14, C 14-15; solo Unders
     15-12, combined Overs 22-22. R1 stays met for the combined Overs (21-19 at their 40th); the A sleepers 10-5
     (67%, under the 70% at which the A rule is reviewed, 15 of 20).
   - **The assists trial, on its own:** no assists bet on Monday; week 11 11-8; since the engine 21-22, -0.15 at 1
     a bet.
   - **Stakes by slate day** (no cap): Thursday 2.25 units (-0.37), Sunday 17.75 (+1.60; largest game Titans at
     Cowboys, 3.00, +1.32), Monday 1.25 on one game (+1.19). No slate day lost more than 15 units.
3. **Calibration since the engine** (168 bets). Win chance: said 48% / 52% / 57% / 63% / 67% / 71%, hit 39% / 59%
   / 63% / 58% / 52% / 40% (31 / 41 / 35 / 33 / 23 / 5); overall said 57%, hit 54%. The model's own chance: said
   52% / 58% / 63% / 67% / 75% / 83%, hit 38% / 56% / 66% / 52% / 61% / 67% (37 / 27 / 29 / 31 / 41 / 3); overall
   said 64%, hit 54%. Unchanged in shape: the win chance about three points high and flat above 60%; the model's
   own chance about ten points high, most of it at 65% and above (open issue 24a).
4. **Luck or skill** (luck table, week 11 closed). Unders 55 picks hit 60% where 56% of 349 lines went Under: lift
   +4, beat the close 58%. Overs 15 picks hit 40% against 45%: lift -5. The board, no model: the Over won 44% on
   combined (book's fair chance 49%), 44% on solo (49%), 45% on assists (51%). So five to six points of every
   Under's week was the market's level; the lift over it was four points on 55 picks, inside a week's shock (about
   6.5 points). Inside the flag the engine's solo Unders went 7-4 (64%) against the flagged board's 67% (Sunday's
   reading): the flag did the work again. Kinds with positive lift on few picks: combined Unders (6-3) and assists
   Unders (8-4), both on boards that ran Under by five to six points. No kind has lift, the close and the record
   agreeing on enough picks to be evidence for the model. The close is not read until open issue 12 is settled.
5. **Conditions on trial** (weekly log): H1 A 13 of 30, 8-5 (62%). H1 B 20 of 40, 15-5 (75%). **H1 C 100 of 100,
   46-54 (46%, 33% to 60%): "fails"** (Sunday's log read 47-53). **H1 solo Unders off the flag 40 of 40, 17-23
   (42%): "fails".** **E6 Overs 40 of 40, 18-22 (45%): "read it now".** E4 the old A rule 13 of 30, 9-4. S3 168
   picks, running (ladder +9.9% against flat +6.0%). E5 locks 5-0. E2 2 of 4 weeks, margin +0.0000 (give or take
   0.0038): running. R1 combined-Over sleepers met (point 2). Nothing new reached its count.
   **A defect in the count (not fixed: for the owner's session).** `grade.engine_era`'s `watch` takes a condition's
   first N picks by kickoff with an unstable sort (`sort_values("_t")`, no tie-break). The 100th C pick falls inside
   Sunday 2026-11-22 18:00 UTC, where 32 graded C picks share one kickoff (17-15): 85 come before it (40-45), so which
   15 of the 32 are "first" is arbitrary, and the count can read anywhere from 40 to 55 wins out of 100 depending on
   row order. That is why it read 47-53 on Monday and 46-54 today with no C pick before Sunday changed. Shuffled
   orders give 47, 47 and 50; the fair reading (every tied pick counted at its share) is about 48 of 100, and all 117
   picks through that kickoff are 57-60 (49%): under 52.4% however it is read, so the verdict "fails" stands. The two
   other conditions at their count are not affected (the 40th unflagged solo Under and the 40th Over sit at a
   kickoff with no split tie). Fix: a stable sort with a tie-break, or count the whole kickoff that crosses N.
6. **Candidates in the shadow, since week 10** (718 lines, two weeks): **the flat weight of 0.5, +0.0007 (give or
   take 0.0002; t +3.4)**, better than the engine in both weeks; R6 also asks for three of four weeks and is decided
   after 2026-12-08. The combined gap centred on the week's mean -0.0009 (t -3.6), worse. The solo level for lined
   players -0.0000 (t -0.0). None adopted (R6).
7. **The misses:** none on Monday. Of the four wins, Carter's 3 on 3.5 was within one tackle; the others won by
   1.5 or more.
8. **Internal validation** (scratch daily, 32,586 games, 819 projections for week 12, level for lined players
   1.004): no flag. Final projection against the factor model by fold, deviance: 2024 1.4078 against 1.4412, 2025
   1.3401 against 1.3920, 2026 1.3236 against 1.3834; overall -0.0463 (t -11.0), regulars -0.0155 (t -3.1).
   Regulars' bias +0.019 overall, +0.133 in 2026. No factor "hurts"; none out of the model is a "candidate"
   (nearest on regulars: role shift, t -1.8; bar -2). Next man up: 978 games, 12% low. Tails 5.5% below the 5th
   percentile, 4.8% above the 95th.
9. **Open issues 1 to 6:** (1) the edge on live weeks: +0.0000 (t +0.0) on 718 lines; week 11 +0.0021, solo still
   the weak market. (2) the model below the book: every board went Under by five to six points against the book's
   fair chance in week 11, so the lean paid again (weeks 10 and 11 alike); 2026 regulars' bias +0.13 a game. (3)
   grade order: A 8-5, B 15-5, C 68-67; C's condition met (point 5). (4) the linemen pocket: DL 0-4 in week 11, 4-8
   since the engine; it has not shown live. (5) next man up: no pick; 978 games, 12% low. (6) Overs: 6-9 in week
   11, E6 at its count, 18-22.
10. **What changed:** nothing; frozen until 2026-12-08, and no rule was applied. **For the owner:** (a) the three
    conditions met on Sunday (H1 C to leans, unflagged solo Unders off the board, combined-Over sleepers off) and
    E6 at its read are still yours to apply now or at 2026-12-08; Monday's 3-0 on the first two kinds changes none
    of their counts. (b) The defect in point 5, for your session: a one-line fix in `grade.engine_era`. (c) The
    odds key ends on 2026-12-10 (open issue 7); the December plan starts 2026-12-01. What to watch in week 12:
    whether the solo margin closes toward the book, B against A as both near their counts (A 13 of 30, B 20 of 40),
    and whether the boards again run Under the book's fair chance.

**Sunday's slate (added Monday 2026-11-23, 8:55 am MST). Three conditions of the register have reached their
count and are met: H1 C, H1 solo Unders off the flag, and R1 for the combined-Over sleepers. Applying them is the
owner's call; nothing was applied.** Grading had landed: `data/weekly_five.md` generated 2026-11-23 10:16 UTC,
about nine hours after the last Sunday kickoff (Vikings at 49ers, 01:20 UTC). Twelve games, 58 counted rows, 57
graded and one void (Dre Greenlaw assists Under 4.5: questionable, did not play). Monday's game (Bengals at
Commanders) holds two pending bets, Bryan Cook solo Under (B) and Demetrius Knight Jr. solo Under (C). Checked
against a scratch daily (results.json, backtest.json): every figure below matches the weekly log.

1. **Scoreboard since week 10 (out of sample): 696 lines, book 0.6824, model alone 0.6923, engine 0.6829: the
   engine is worse than the book by 0.0005, give or take 0.0014 (t -0.4).** Week 11 to date (316 lines): +0.0010,
   the first live week better than the book. By market since week 10: solo -0.0065 (give or take 0.0005; 229
   lines), combined +0.0022 (0.0022; 228), assists +0.0026 (0.0025; 239). The whole is not distinguishable from
   nothing on two weeks; solo is worse than the book by many times its give or take (a give or take from two weeks
   is itself unreliable), combined and assists lean better. Background, in-sample: all weeks +0.0053 (give or take
   0.0022; t +2.4) on 3,252 lines.
2. **The record.** Sunday: **31-26 (54%), +5.42 units at 1 a bet, +1.60 on 17.75 staked** (+9.0%; flat +9.5%);
   the win chance said 56%, the model's own 62%.
   - By grade on Sunday: A 1-1 (Devin Lloyd solo Under 4.5 won with 2; Tyrique Stevenson solo Under 3.5 lost with
     4), B 5-3, C 25-22 (+4.11 at 1 a bet).
   - By side and market on Sunday: Under solo 14-12, Under combined 5-2, Under assists 6-3, Over solo 2-4, Over
     combined 1-1, Over assists 3-4. By position: S 13-5 (+7.61), LB 13-11, CB 5-7, DL 0-3.
   - Solo Unders on a flagged line 6-4 on Sunday; on an unflagged line 8-8.
   - **Week 11 through Sunday: 35-31 (2 pending), +3.93 at 1 a bet, +1.22 on 20.0 staked.**
   - **Since the engine: 87-77 (53%, likely range 41% to 65%), +6.39 units at 1 a bet, +4.35 on 54.8 staked
     (+7.9%; flat +3.9%); the win chance said 57%.**
   - By grade: A 8-5 (62%, 34% to 83%; +1.21 at 1 a bet), B 14-5 (74%, 49% to 89%; +7.13), C 65-67 (49%, 37% to
     62%; -1.94). B over A in the point estimate; A and B overlap entirely; both sit above C, and their ranges still
     overlap C's. The replays gave 75%, 66%, 58%.
   - By side and market: Under combined 15-7 (+6.90), Under solo 41-35, Under assists 12-12, Over solo 6-9 (-3.18),
     Over combined 4-4, Over assists 9-10. By position: CB 18-10 (+5.82), S 21-17 (+3.91), LB 44-42, DL 4-8 (-4.08).
   - Solo Unders on a flagged line 22-10 (69%; +4.77 on 22.0 staked); on an unflagged line 19-25 (43%; -1.27 on
     10.9). The flag is still the line between the two halves.
   - **Locks: none in week 11.** Sunday had two A picks, but both had a model chance under the lock floor of 70
     (`config.LOCK_MIN_SCORE`; Lloyd 64.5, Stevenson 66.0), so the slate had no lock: the code's floor, not stated
     in item 8 of "How the model works". Locks since the engine 5-0; every lock to date 15-4, +7.38.
   - Parlays: Sunday's lost (Shemar James Under 6.5 won with 6, Derrick Barnes Under 5.5 lost with 6); to date 2-3,
     +0.32 on 0.5 staked.
   - **Sleepers, their own record:** Sunday 12-13 (-4.17): solo Unders 2-4, combined Overs 10-9. All since frozen
     36-33 (2 pending), -5.85: A 9-5, B 13-14, C 14-14; solo Unders 14-12, combined Overs 22-21. **R1 met for the
     combined-Over sleepers: their first 40 graded went 21-19 (52.5%), under the 55% bar** (counted here by
     kickoff from results.json; the weekly log does not count R1). The register says that kind comes off. Solo
     Unders 26 of 40 (54%); A sleepers 14 of 20, 9-5 (64%, under the 70% the A rule is reviewed at).
   - **The assists trial, on its own:** Sunday 9-7; since the engine 21-22 (Unders 12-12, Overs 9-10), at 1 a bet
     -0.15.
   - **Stakes by slate day** (no cap): Sunday 17.75 units staked, returned +1.60; largest game Titans at Cowboys,
     3.00 units on ten bets, returned +1.32. Week 11: Thursday 2.25 (-0.37), Sunday 17.75 (+1.60). No slate day lost
     more than 15 units.
3. **Calibration since the engine** (164 bets). Win chance: said 48% / 52% / 57% / 63% / 67% / 71%, hit 37% / 57%
   / 62% / 56% / 52% / 40% (30 / 40 / 34 / 32 / 23 / 5); overall said 57%, hit 53%. The model's own chance: said 52%
   / 58% / 63% / 67% / 75% / 83%, hit 36% / 54% / 64% / 50% / 61% / 67% (36 / 26 / 28 / 30 / 41 / 3); overall said
   64%, hit 53%. The win chance is about four points high overall and does not rise with what it says above 60%;
   the model's own chance is about eleven points high, most of it at 65% and above (open issue 24a).
4. **Luck or skill** (luck table, week 11 through Sunday). Unders 51 picks hit 57% where 55% of 325 lines went
   Under: lift +2, beat the close 57%. Overs 15 picks hit 40% against 45%: lift -5. By kind: combined Unders 6-3
   (lift +11) and assists Unders 8-4 (lift +10) are "we picked well" on few picks; solo Unders 15-15 (lift -4). The
   board, no model: the Over won 45% on combined (book's fair chance 49%), 46% on solo (49%) and 44% on assists
   (51%). So three to seven points of every Under's week was the market's level, not selection. The book's flag
   on the whole board: flagged solo lines went Under 67% (36 lines) and unflagged ones 47% (72) in week 11 (week
   10: 64% and 45%). The engine's flagged solo Unders went 6-4 this week, below the flagged board's 67%: inside the
   flag the engine added nothing this week; the flag did the work, as in week 10. Combined and assists Unders are
   the only kinds with positive lift, on 9 and 12 picks against boards that ran Under by four to seven points. The
   close is not read until open issue 12 is settled.
5. **Conditions on trial** (weekly log): H1 A 13 of 30, 8-5 (62%). H1 B 19 of 40, 14-5 (74%). **H1 C 100 of 100,
   47-53 (47%, 34% to 60%): "fails".** The register: C under 52.4% at 100, C picks become leans and are not
   staked. **H1 solo Unders off the flag 40 of 40, 17-23 (42%, 26% to 60%): "fails".** The register: they stop
   being picks. **E6 Overs 40 of 40, 18-22 (45%, 29% to 63%): "read it now"**; the register names the candidate
   (Overs as leans only) without a bar. E4 the old A rule 13 of 30, 9-4. S3 164 picks, running (ladder +7.9%
   against flat +3.9%). E5 locks 5-0. E2 2 of 4 weeks, margin -0.0005 (give or take 0.0027): running. Plus R1
   (point 2): combined-Over sleepers 21-19 at 40, under 55%. Each "fails" is read on its first 100 or 40; both
   ranges still reach above the bar, as a count of this size allows. H1's revert reads "on weeks 10 to 13 and on
   at 30 A, 40 B and 100 C picks", so the owner decides whether to apply them now or at the review of 2026-12-08.
6. **Candidates in the shadow, since week 10** (696 lines, two weeks): **the flat weight of 0.5, +0.0008 (give or
   take 0.0003; t +2.4)**: past two standard errors, better than the engine in both weeks so far; R6 also asks
   for three of four weeks and is decided after 2026-12-08. The combined gap centred on the week's mean -0.0009
   (t -4.7), worse than the engine. The solo level for lined players -0.0001 (t -0.5). None adopted (R6).
7. **The misses** (Sunday's 26 losses; box scores and snap counts from the stats feed, the expected share in
   `data/lines_log.csv`, `data/cache/projections.csv`): 14 within one tackle, 6 by two, 6 blown by three or more.
   The blown ones: Jaylon Johnson solo Under 2.5 (7; model 2.6): 97% of the snaps as expected (96%), but the Bears'
   defence was on the field for about 72 snaps against 61.6 expected, which explains part, not 7. Jamien Sherwood
   solo Under 4.5 (8; model 4.4): 98% (expected 95%), Jets' defence about 60 against 65.2: no snap cause. Quinnen
   Williams solo Under 1.5 (4; model 1.8): 51% of the snaps against 65% expected, fewer, not more: no snap cause.
   Amani Hooker combined Over 5.5 (2; model 5.9): 81% of the snaps against 98% expected, and the Bills' defence
   about 57 snaps against 64.2: a snap cause, shown. Brian Branch, two bets on one game: solo Over 3.5 (1) and
   assists Under 2.5 (5); his combined 6 was at the model's 6.4 and his snaps 99% (expected 84%); the split went
   to assists (1 solo, 5 assists). No role flag on any of the six. Nothing else can be shown.
8. **Internal validation** (scratch daily, 32,542 games, 664 projections for week 11, level for lined players
   1.009): no flag. Final projection against the factor model by fold, deviance: 2024 1.4086 against 1.4412, 2025
   1.3405 against 1.3920, 2026 1.3252 against 1.3844; overall -0.0457 (t -11.0), regulars -0.0158 (t -3.3).
   Regulars' bias +0.023 overall, +0.141 in 2026. No factor "hurts"; none out of the model is a "candidate"
   (nearest on regulars: role shift, t -1.8; bar -2). Next man up: 975 games, 12% low. Tails 5.7% below the 5th
   percentile, 4.7% above the 95th.
9. **Open issues 1 to 6:** (1) the edge on live weeks: -0.0005 (t -0.4) on 696 lines; week 11 is the first live
   week above the book (+0.0010); solo still carries the deficit. (2) the model below the book: every board went
   Under against the book's fair chance by three to seven points this week, so the lean paid; the 2026 regulars'
   bias is +0.14 a game. (3) grade order: A 8-5, B 14-5, C 65-67; C's condition is met (point 5). (4) the linemen
   pocket: DL 0-3 on Sunday, 4-8 since the engine; the pocket has not shown live. (5) next man up: no pick; 975
   games, 12% low. (6) Overs: 6-9 in week 11; E6 at its count, 18-22.
10. **What changed:** nothing; frozen until 2026-12-08, and no rule was applied. **For the owner:** (a) H1 C met (C
    picks to leans), (b) the unflagged solo Unders met (no longer picks), (c) R1 met for combined-Over sleepers
    (that kind comes off), (d) E6 at its read with Overs 18-22; your decision whether to apply them now, since
    the freeze lets a revert condition be applied, or to wait for 2026-12-08. On these numbers the A and B grades
    alone (22-10) carried the week; C and the Overs were the break-even part. (e) The odds key ends on 2026-12-10
    (open issue 7). No defect found. Watch on Monday: Cook (B) and Knight (C), solo Unders on Bengals at
    Commanders.

**Thursday's slate (written Friday 2026-11-20, 8:40 am MST).**

Grading had landed: `data/weekly_five.md` generated 2026-11-20 10:16 UTC, nine hours after the kickoff of Colts at
Texans (2026-11-20 01:15 UTC). One game, one book with two-way lines on most players (DraftKings), 26 closing lines
scored, 14 rows logged and **9 counted bets, all C**: no solo line flagged by the book's share was a pick, so no A,
no B, no lock, no parlay. Checked against a scratch daily (results.json, backtest.json) and the official stats feed,
which already carries the game: every figure below matches the weekly log. Monday's run adds Sunday; Tuesday's
closes the week.

1. **Scoreboard since week 10 (out of sample): 406 lines, book 0.6819, model alone 0.6984, engine 0.6846: the
   engine is worse than the book by 0.0027, give or take 0.0017 (t -1.6).** Thursday's 26 lines alone: -0.0159.
   By market since week 10: solo -0.0095 (give or take 0.0065; 132 lines), combined +0.0008 (0.0010; 134), assists
   +0.0005 (0.0003; 140). Not distinguishable from nothing on a week and one game; it leans negative, all of it
   solo. Background, in-sample: all weeks +0.0055 (give or take 0.0024; t +2.3) on 2,962 lines.
2. **The record.** Thursday: **4-5 (44%), -1.49 units at 1 a bet, -0.37 on 2.25 staked.** Won: Jake Hansen solo
   Under 3.5 (1), combined Under 7.5 (5; +105) and assists Under 4.5 (4); Bryce Boettcher assists Under 4.5 (3). Lost:
   CJ Allen solo Under 4.5 (7), combined Under 9.5 (16) and assists Under 5.5 (9); Henry To'oTo'o solo Under 3.5 (4);
   Will Anderson Jr. solo Under 1.5 (2; +136). By position LB 4-4, DL 0-1. Every bet an Under.
   **Since the engine: 56-51 (52%, likely range 39% to 65%), +0.97 units at 1 a bet, +2.75 on 37.1 staked (+7.4%;
   flat +0.9%); the win chance said 58%.**
   - By grade: A 7-4 (64%, 33% to 86%), B 9-2 (82%, 49% to 95%), C 40-45 (47%, 33% to 61%; -6.05 at 1 a bet). A
     and B overlap entirely; both sit above C in the point estimate and their ranges still overlap C's. The replays
     gave 75%, 66%, 58%.
   - By side and market: Under solo 27-23, Under combined 10-5, Under assists 6-9, Over solo 4-5, Over combined 3-3,
     Over assists 6-6. By position: CB 13-3, LB 31-31, S 8-12, DL 4-5.
   - Solo Unders on a flagged line 16-6 (none on Thursday); on an unflagged line 11-17 (Thursday 1-3). The book
     flagged two of Thursday's nine solo lines (A.J. Haulcy 3.5 of 5.5, Calen Bullock 2.5 of 3.5); the engine passed
     both (cautious edge -2%), and their Unders went 1-1 (Bullock 1, Haulcy 4).
   - Locks 5-0 since the engine (every lock to date 15-4, +7.38); none on Thursday. Parlays 2-2, +0.42; none Thursday.
   - **Sleepers, their own record:** Thursday 0-2, both combined Overs on the Texans: Bullock 3.5 (1) and Kamari
     Lassiter 4.5 (0, on all 50 snaps; the official feed confirms 0, so not a grading fault). All since frozen
     24-20, -1.67 units: A 9-3, B 5-10, C 10-7; solo Unders 12-8, combined Overs 12-12. R1: combined Overs 24 of 40
     at 50%, under the 55% bar with 16 to go; solo Unders 20 of 40 at 60%; A sleepers 12 of 20 at 75%.
   - **The assists trial, on its own:** Thursday 2-1; since the engine 12-15 (Unders 6-9, Overs 6-6), -3.33 at 1 a
     bet.
   - **Stakes by slate day** (no cap): Thursday 2.25 units on one game, returned -0.37. No slate day lost more than
     15 units.
   - One player, three bets again: CJ Allen's three Unders are three of the five losses (a player counted once:
     Thursday 2-2), the same shape as Micah McFadden's three on week 10's Thursday.
3. **Calibration since the engine** (107 bets). Win chance: said 48% / 52% / 58% / 63% / 67% / 71%, hit 26% / 62% /
   67% / 48% / 53% / 67% (19 / 24 / 21 / 23 / 17 / 3); overall said 58%, hit 52%. The model's own chance: said 51%
   / 58% / 62% / 67% / 74% / 83%, hit 29% / 57% / 65% / 52% / 60% / 50% (21 / 14 / 17 / 23 / 30 / 2); overall said
   64%, hit 52%. Thursday: the win chance said 62% and the model 72%, hit 44%. Above 65% the model's own chance
   keeps hitting 52% to 60% (open issue 24a).
4. **Luck or skill** (luck table, week 11 so far): Unders 9 picks hit 44% on a board where 57% of 27 lines went
   Under, lift -12, beat the close 50%: "we picked badly". The board, no model: the Over won 33% on combined (9
   lines; the book's fair chance 48%), 33% on assists (9; 46%) and 56% on solo (9; 52%). So the combined and
   assists Unders rode the market's level (both boards went Under by 13 to 15 points) and still only broke even
   (3-2), and the solo Unders lost on a solo board that went Over (1-3). Nothing on Thursday is selection; no kind
   of pick has lift, the close and the record agreeing. The close is not read until open issue 12 is settled (all
   nine bets have a negative no-vig closing-line value while the table says half beat the close).
5. **Conditions on trial** (weekly log): H1 A 11 of 30, 7-4 (64%). H1 B 11 of 40, 9-2. **H1 C 85 of 100, 40-45
   (47%, 33% to 61%)**: below the 52.4% bar with 15 to go; it will most likely be read on Sunday. E4 the old A rule
   12 of 30, 8-4. E6 Overs 27 of 40, 13-14. **H1 solo Unders off the flag 28 of 40, 11-17 (39%, 22% to 60%)**, below
   52.4% with 12 to go. S3 107 picks, running (ladder +7.4% against flat +0.9%). E5 locks 5-0. E2 2 of 4 weeks,
   margin -0.0027, twice its give or take 0.0034: running. None reached its count.
6. **Candidates in the shadow, since week 10** (406 lines, two weeks): flat weight 0.5 +0.0008 (give or take 0.0005;
   t +1.5); the combined gap centred on the week's mean -0.0014 (t -2.8); the solo level for lined players -0.0004
   (t -4.4). The two negatives are worse than the engine; the flat weight leads, short of two standard errors. None
   is adopted before 2026-12-08 (R6).
7. **The misses** (five counted losses; official box score, snap counts from the stats feed, the model's numbers in
   `data/picks.csv` and `data/lines_log.csv`): two within one tackle (To'oTo'o 4 on 3.5, Anderson 2 on 1.5), none by
   two, three blown, all CJ Allen: 16 combined on 9.5, 7 solo on 4.5, 9 assists on 5.5, against a model of 7.1, 3.3
   and 3.8 while the book's lines sat two to three tackles higher. What can be shown: he carried the new-role flag
   (100% of the snaps in his last game against 60% on the season; two of his three games in the role), the share
   model expected 85% and he played 66 of 66 (100%); the Colts' defence played 66 snaps against 64.5 expected. A
   full share lifts his number to about 8.4 combined, still far short of 16, so most of the miss is the model's
   number for a player new to the role, as with McFadden on week 10. Counted since the engine, picks on a new-role
   player are 8-10; their Unders with the model a tackle or more below the line 3-8 (a cut drawn after looking, on
   11 bets: a question for the review of 2026-12-08, not evidence). The two near misses: To'oTo'o played 50 of 50,
   Anderson 38 of 50 (76%, expected 76%); the Texans' defence was on the field for 50 snaps against 66.2 expected.
   Nothing else can be shown.
8. **Internal validation** (scratch daily, 32,107 games, 663 projections for week 11, level for lined players
   1.009): no flag. Final projection against the factor model by fold, deviance: 2024 1.4083 against 1.4412, 2025
   1.3398 against 1.3920, 2026 1.3267 against 1.3884; overall -0.0463 (t -10.8), regulars -0.0150 (t -3.1).
   Regulars' bias +0.020 overall, +0.153 in 2026. No factor "hurts"; none out of the model is a "candidate"
   (nearest on regulars: role shift, t -1.6; bar -2). Tails 5.5% below the 5th percentile, 4.9% above the 95th.
9. **Open issues 1 to 6:** (1) the edge on live weeks: -0.0027 (t -1.6) on 406 lines, the solo market carrying it;
   nothing yet. (2) the model below the book: Thursday's combined and assists boards went Under by 13 to 15 points,
   so the lean was not what lost; the 2026 regulars' bias is +0.15 a game. (3) grade order: A 7-4, B 9-2, C 40-45;
   unchanged at the top, C slipping. (4) the linemen pocket: DL 4-5 since the engine (Anderson lost). (5) next man
   up: no pick; 942 games, 12% low. (6) Overs: no Over pick on Thursday; 13-14, 27 of 40.
10. **What changed:** nothing; frozen until 2026-12-08. No defect found (Lassiter's 0 checked against the official
    feed). For the owner: the odds key ends on 2026-12-10 (open issue 7). What to watch on Sunday: H1 C (15 picks
    from its read at 100, now 47%) and the solo Unders off the flag (12 from 40, now 39%) are both on course to be
    met during week 11; the register says C picks then become leans and unflagged solo Unders stop being picks,
    which is the owner's call to apply. Also the flagged solo Unders on a full board, and whether new-role players
    again draw several Unders each.

### Week 10 closed, Tuesday 2026-11-17 (standing post-mortem, 8:25 am MST; measures only, nothing changed)

Grading had landed: `data/weekly_five.md` generated 2026-11-17 10:16 UTC, nine hours after the kickoff of Chargers at
Ravens (2026-11-17 01:15 UTC). Monday's slate: one game, five counted bets (seven rows logged; two were the same
bets at a second book), **all C**. The Sunday entry's "one B, two C" pending was not what `data/picks.csv` holds:
the three bets logged by then (Starks, Simpson, Hamilton) were C, and two more C (Molden, Henley) were logged on
Monday morning. Checked against a scratch daily (results.json, backtest.json): every figure below matches the
weekly log.

1. **Scoreboard since week 10 (the whole week, out of sample): 380 lines, book 0.6821, model alone 0.6964, engine
   0.6838: the engine is worse than the book by 0.0018,** no give or take (one week). Solo -0.0060 (123 lines),
   combined +0.0002 (126), assists +0.0003 (131). Monday's 27 lines moved it from -0.0020 to -0.0018: about level.
   Not distinguishable from nothing, and on one week it cannot be. Background, in-sample: all weeks +0.0057 (give
   or take 0.0024; t +2.4) on 2,936 lines; by market, all weeks, solo +0.0096 (0.0050), assists +0.0056 (0.0021),
   combined +0.0020 (0.0020).
2. **The record.** Monday: 2-3, -1.29 units at 1 a bet, -0.32 on 1.25 staked. Won: Trenton Simpson solo Over 2.5
   (3; +110), Elijah Molden assists Under 2.5 (2; -165). Lost: Malaki Starks solo Over 2.5 (1), Kyle Hamilton solo
   Under 3.5 (7), Daiyan Henley solo Under 3.5 (5). By position LB 1-1, CB 1-0, S 0-2. No lock (no A), no parlay.
   **Week 10 closed, since the engine: 52-46 (53%, likely range 37% to 69%), +2.46 units at 1 a bet, +3.12 on 34.8
   staked (+9.0%; flat +2.5%); the win chance said 57%.**
   - By grade: A 7-4 (64%, 33% to 86%; +1.43 on 10.6 staked), B 9-2 (82%, 49% to 95%; +2.77 on 5.5), C 36-40 (47%,
     31% to 64%; -1.08 on 18.8). A is not above B; both point above C; every range overlaps the others. The replays
     gave 75%, 66%, 58%.
   - By side and market: Under solo 26-20, Under combined 9-4, Under assists 4-8, Over solo 4-5, Over combined
     3-3, Over assists 6-6. By position: CB 13-3 (+7.67 at 1 a bet), LB 27-27, S 8-12, DL 4-4.
   - Solo Unders on a flagged line 16-6 (+4.20 on 16.0 staked); on an unflagged line 10-14 (-0.95 on 5.9).
   - Locks 5-0 (every lock to date 15-4, +7.38). Parlays: week 10 1-0, to date 2-2, +0.42 on 0.4.
   - **Sleepers, their own record:** week 10 21-16 (-0.12 units); all since frozen 24-18 (+0.33): A 9-3, B 5-10,
     C 10-5; solo Unders 12-8, combined Overs 12-10. Monday: Simpson combined Over 5.5 won (8). Henley, an A
     sleeper on the 9 am board, was no longer one at the last pull (model 3.00 against 3.5, just inside the 0.5
     margin) and is not in `data/sleepers.csv`: the sleeper follows the board until kickoff, as written. R1: solo
     Unders 20 of 40 (60%), combined Overs 22 of 40 (55%, at the bar), A sleepers 12 of 20 (75%).
   - **The assists trial, on its own:** 10-14 (Unders 4-8, Overs 6-6), -3.89 at 1 a bet.
   - **Stakes by slate day** (no cap since 2026-11-16): Thursday 2.25 units, returned -0.16 (one game); Sunday
     31.3, returned +3.61, largest game Vikings at Packers 6.31 (+1.20); Monday 1.25, returned -0.32 (one game).
     No slate day lost more than 15 units.
3. **Calibration since the engine** (98 bets). Win chance: said 48% / 52% / 58% / 62% / 67% / 71%, hit 28% / 62% /
   67% / 48% / 60% / 50% (18 / 24 / 18 / 21 / 15 / 2); overall said 57%, hit 53%. The model's own chance: said 51% /
   58% / 62% / 67% / 74% / 83%, hit 30% / 57% / 65% / 52% / 64% / 0% (20 / 14 / 17 / 21 / 25 / 1); overall said 64%,
   hit 53%. Every range is wide (the 70%+ bucket of the model's chance: 41% to 82%). The model's own chance says
   more than it hits, by about ten points over the week, most of it at 65% and above (open issue 24a).
4. **Luck or skill** (luck table, week 10): Unders 71 picks hit 55% on a board where 53% of 403 lines went Under,
   lift +2, beat the close 53%; Overs 27 picks hit 48% against 47%, lift +1, beat the close 63%. The board, no
   model: the Over won 44% on combined (the book's fair chance 50%), 48% on solo (49%), 47% on assists (48%). So the
   combined Unders' 9-4 is mostly the market's level (six points); on solo and assists the board was close to fair.
   The one kind where lift and the record agree is the flagged solo Under (16-6, where every flagged solo line went
   Under 64% on Sunday's reading); it is the book's own share, and the engine was level with the book. No kind
   shows the engine's chances adding anything yet. The close is not read until open issue 12 is settled.
5. **Conditions on trial** (weekly log): H1 A 11 of 30, 7-4 (64%). H1 B 11 of 40, 9-2. **H1 C 76 of 100, 36-40
   (47%, 31% to 64%)**: below the 52.4% bar with 24 to go; it will most likely be read during week 11. E4 the old A
   rule 12 of 30, 8-4. E6 Overs 27 of 40, 13-14. H1 solo Unders off the flag 24 of 40, 10-14 (42%), also below
   52.4%. S3 98 picks, running (ladder +9.0% against flat +2.5%). E5 locks 5-0. E2 1 of 4 weeks, margin -0.0018. All
   running; none reached its count.
6. **Candidates in the shadow, since week 10** (380 lines, one week): flat weight 0.5 +0.0005; combined gap centred
   on the week's mean -0.0011; solo level for lined players -0.0003. None adopted before 2026-12-08 (R6).
7. **The misses** (Monday's three losses; box score, snap counts from the stats feed, the engine's last read in
   `data/lines_log.csv`): none within one tackle; two by two (Henley 5 on an Under 3.5; Starks 1 on an Over 2.5),
   one blown (Hamilton 7 on an Under 3.5). Hamilton carried the reduced-role flag (57% of the snaps in his last
   game against 92% on the season); the share model expected 82% and he played 56 of 57 (98%): the role came back.
   That explains part of it; the model's 3.6 at a full share would still not reach 7. Henley played 88% (expected
   84%) and Starks 95% (expected 97%): no snap cause (the Chargers' defence played 69 snaps, the Ravens' 57). Nothing
   else can be shown.
8. **Internal validation** (scratch daily, 32,070 games): no flag. Final projection against the factor model by
   fold, deviance: 2024 1.4071 against 1.4412, 2025 1.3400 against 1.3920, 2026 1.3257 against 1.3874; overall
   -0.0466 (t -10.9), regulars -0.0139 (t -2.7). Regulars' bias +0.024 overall, +0.148 in 2026. No factor "hurts";
   none out of the model is a "candidate" (nearest: role shift on regulars, t -1.6). Tails 5.8% below the 5th
   percentile, 4.8% above the 95th.
9. **Open issues 1 to 6:** (1) the edge on live weeks: -0.0018 on one week, nothing yet. (2) the model below the
   book: combined Overs won 44% against a fair 50%, so the lean paid this week; the 2026 regulars' bias is +0.15 a
   game. (3) grade order: A 7-4, B 9-2, C 36-40; A and B overlap entirely, both above C in the point estimate. (4)
   the linemen pocket: DL 4-4; the week's pocket was corners (13-3). (5) next man up: no pick; 941 games, 12% low.
   (6) Overs: 13-14, 27 of 40.
10. **What changed:** nothing; frozen until 2026-12-08. No defect found. For the owner: the odds key ends on
    2026-12-10 (open issue 7). What to watch in week 11: H1 C (24 picks from its read at 100, now 47%) and the solo
    Unders off the flag (16 from 40, now 42%) are the two conditions most likely to be met first; the flagged solo
    Unders on their second week; whether the board's combined Overs again run below the book's fair chance.

### Week 10 through Sunday: the owner's post-mortem of the first live week (written Monday 2026-11-16, 8:30 am MST; Monday's game pending)

Asked for by the owner: where the week went right, where it went wrong, what to play. Thirteen games graded
(Thursday and Sunday), three picks pending on Monday night. Every figure is from `data/picks.csv`, `data/settled.csv`
and the official box score of week 10, rebuilt by hand and matching `data/weekly_five.md` (50-43; A 7-4, B 9-2,
C 34-37). One rule changed nothing; one display defect was fixed (point 9).

1. **The record: 50-43 (54%, range 37% to 70%), +3.76 units at 1 a bet, +3.45 on 33.6 staked (+10%).** The win
   chance said 57%. 96 bets counted from 133 logged rows (37 were the same bet at a second book or line).
2. **Where the money came from: the flag, and nothing else.**

   | Kind of pick | Record | Hit | Said | Units at the stakes | Staked |
   | --- | --- | --- | --- | --- | --- |
   | Solo Under on a flagged line (the A and B picks) | 16-6 | 73% | 63% | +4.20 | 16.0 |
   | Combined Under (C) | 9-4 | 69% | 59% | +1.08 | 3.2 |
   | Solo Under on an unflagged line (C) | 10-12 | 45% | 55% | -0.45 | 5.4 |
   | Any Over (C) | 12-13 | 48% | 53% | -0.07 | 6.1 |
   | Assists Under (C, the trial market) | 3-8 | 27% | 59% | -1.32 | 2.7 |

   The A and B picks are 24% of the bets, 48% of the stakes and 122% of the profit. The other 71 bets lost 0.75
   units between them. A and B with the combined Unders: 25-10, +5.28 on 19.2 (+27%).
3. **Skill or the level of the market.** The flag worked with no model at all: of every solo closing line (123),
   the Under hit 64% on the 50 flagged and 47% on the 73 unflagged. The model's choice among the flagged lines added
   to that (73% on the 22 it picked). On probabilities the engine was level with the book: +0.0006 on 368 two-way
   closing lines (combined +0.0035, solo +0.0003, assists -0.0021), and the model alone was worse than the book in
   all three markets. So the week's profit was the structural hole, not sharper chances, and the C picks, which rest
   on the engine alone, did what a level engine does: lose the vig. The whole board: the Under won 59% on combined,
   54% on solo, 51% on assists.
4. **What went right.**
   - The flag, live for the first time: 16-6 against a replay rate of 68%. Locks 5-0. The parlay won (+271).
   - The ladder: +10% on the stakes where the same picks at one size made +4%.
   - Settlement: ESPN's finals matched the official box score on all 93 graded bets, no flip.
   - Operations: all eleven scheduled pulls ran, the rebuild on role news fired when it should, pulls by hand
     landed in a minute.
5. **What went wrong.**
   - **C picks as a whole: 34-37.** 71 of 100 on their trial; at this rate they fail the 52.4% bar when it is read,
     probably after week 11.
   - **Solo Unders off the flag: 10-12 live, 48-54 on this season's replayed weeks.** 58-66 on 2026: the one kind
     with a losing record both replayed and live.
   - **The model's sureness, again (open issue 24a).** Picks where the model alone said 75% or more: 4-6. Picks on
     a "new role" player: 7-7, and Micah McFadden's three Unders (model 6.4 combined, he made 10) all lost on
     Thursday: one opinion staked three times, on a player the checklist had flagged.
   - **Overs priced under 50%: 3-9.** All Overs 12-13.
   - **A did not beat B** (7-4 against 9-2; the ranges overlap entirely). Four of the six A and B losses played 94%
     or more of the snaps (Elliss, Pitre, Lloyd, Emmanwori), as the audit said an Under's losses do.
   - **The game cap cut the wrong picks.** Vikings at Packers: 15 bets, the four A picks trimmed to 0.8 to 0.95
     while ten C picks stayed and went 4-6. Cutting the C picks first: +1.59 against the +1.20 it made.
   - **Volume.** 96 bets is more than anyone places by hand; 37 rows were duplicates the site showed as separate.
   - **The site, on a live weekend.** Five defects reached the owner (a card printing "[object HTMLElement]", the
     noon games filed under "Afternoon", a stale grade on My board, a card squeezed to one word a line on a phone,
     the season record shrunk) and one push went out red. Cause: some twenty site changes shipped during the
     slate, and a smoke test that reads the page's text, never its rendering.
6. **What the owner should play** (advice for the owner's own bets; the model's rules stay frozen to 2026-12-08):
   - **Play, at the ladder:** every solo Under on a flagged line, A and B alike. One per player: where two books
     list him, the better price; where two lines, the one the model grades higher.
   - **Play small:** combined Unders (C, 0.25), not on a player already bet.
   - **Leave out until their trials read:** solo Unders off the flag; Overs, above all at plus money and on corners
     and linemen; assists Unders (62% replayed, 3-8 live: likely noise, not yet worth a stake); a second or third
     bet on one player; any pick tagged "new role" or where the model alone says 75% or more.
   - What that would have made this week: 25-10, +5.28 units on 19.2 staked, from 35 bets where the full board made
     +3.45 on 33.6 from 96.
   - Caution: one week. 16-6 has a likely range of 52% to 87%; the replay's 68% is the number to expect.
7. **Proposals for the review of 2026-12-08** (not adopted; each needs its replay first): the game cap takes from C
   before B before A (overtaken the same day: the owner removed the caps, S3); one counted bet a player a game; no pick on a "new role" player when the model is below the
   line by a quarter or more; A and B merged, or A redefined, if they have not separated at 30 A picks; the model's
   own chance capped at 75% when it chooses locks; the site lists a bet once, at its best book, with the price of
   the latest pull. For the site: no layout change on a game day unless the owner asks for it, and a browser test
   in the Test workflow that opens every tab at phone width.
8. **Conditions on trial** (weekly log): H1 A 11 of 30, 7-4. H1 B 11 of 40, 9-2. H1 C 71 of 100, 34-37. E4 the old
   A rule 12 of 30, 8-4. E6 Overs 25 of 40, 12-13. H1 solo Unders off the flag 22 of 40, 10-12. E5 locks 5-0. E2
   the engine's weight, margin -0.0020 on the log's count, 1 of 4 weeks. None reached its count.
9. **What changed:** nothing in the rules. Open issue 25 closed: "Rules on trial" showed S3 as "read it now" from
   its first graded pick; `watch` in `grade.engine_era` now keeps a condition read after a week "running" until
   that week has no pick pending (smoke check added). Display only. The standing post-mortem closes the week on
   Tuesday with Monday's game.

**Checked and added by the standing post-mortem (Monday 2026-11-16, 8:35 am MST; measures only, nothing changed).**
Grading had landed: `data/weekly_five.md` generated 2026-11-16 10:16 UTC, nine hours after the last Sunday kickoff
(Steelers at Bengals, 01:20 UTC). The entry above was checked against `data/picks.csv`, the weekly log and a scratch
daily (results.json, backtest.json): the record, the grades, the kinds of pick and the conditions all match. Two of
its numbers are not the daily's: the margin over the book (+0.0006 on 368 lines above; the daily reads -0.0020 on
353 decided lines, a push is not scored) and the whole board (above, the Under won 59%, 54%, 51%; the daily's
closing lines give 56% combined, 53% solo, 54% assists). The daily's numbers are the ones the register reads. What
the entry lacked, in the task's order:

1. **Scoreboard since week 10** (one week, no give or take): 353 lines, book 0.6815, model alone 0.6968, engine
   0.6835: **-0.0020**; solo -0.0050 (114), combined +0.0005 (117), assists -0.0015 (122). Not distinguishable from
   nothing. **A defect in the count** (open issue 26): the scratch daily four hours later read +0.0012 on 355
   lines. The whole difference is two lines: theScore's "Sam Williams" 7.5 combined and 3.5 solo, the mis-posted
   lines the misfit guard already bars as picks (model 2.4 and 1.1, one book), scored against the Browns lineman's
   box score of 0 once it reached the stats feed. Without them the margin is -0.0020 again, to the fourth decimal.
   Background, in-sample: all weeks +0.0068 (give or take 0.0029; t +2.4) on 2,920 lines.
2. **Sunday's slate alone** (counted bets): 48-39, +6.29 units at 1 a bet, +3.61 on 31.3 staked. A 6-4, B 9-2, C
   33-33. Solo Unders on a flagged line 15-6 (+3.57 at the stakes), on an unflagged line 10-10 (+0.05). Combined
   Unders 9-3, assists Unders 3-7, assists Overs 6-6, solo Overs 2-4, combined Overs 3-3. By position CB 12-3, LB
   25-22, DL 4-4, S 7-10. Locks 4-0. Parlay 1-0 (+0.27 on 0.1); parlays to date 2-2, +0.42. **Sleepers, their own
   record:** week 10 20-16 (-1.07 units), all since frozen 23-18 (-0.63): A 9-3, B 5-10, C 9-5; solo Unders 12-8,
   combined Overs 11-10. The sleeper B is the worst grade and the C the best. R1: solo Unders 20 of 40 at 60%,
   combined Overs 21 of 40 at 52% (under the 55% bar so far, running), A sleepers 12 of 20 at 75%.
   **The assists trial, on its own:** 9-14 since the engine (Unders 3-8, Overs 6-6), -4.50 at 1 a bet.
3. **Calibration since the engine** (93 bets): the win chance said 48% / 53% / 58% / 62% / 67% / 71% and hit 29% /
   61% / 71% / 50% / 57% / 50% (17 / 23 / 17 / 20 / 14 / 2 bets); overall said 57%, hit 54%. The model's own chance
   said 51% / 58% / 62% / 67% / 74% / 83% and hit 32% / 54% / 69% / 55% / 62% / 0% (19 / 13 / 16 / 20 / 24 / 1);
   overall said 64%, hit 54%. Every range is wide; above 70% the model's own chance again hits less than it says
   (open issue 24a).
4. **Luck or skill** (the luck table, week 10): Unders 68 picks hit 56% on a board where 54% of 374 lines went
   Under, lift +2, beat the close 56%; Overs 25 picks hit 48% against 46%, lift +2, beat the close 65%. The board,
   no model: the Over won 44% on combined (the book's fair chance 50%), 47% on solo (49%), 46% on assists (48%).
   So the week's Unders were mostly the market's level (two to six points); the picks as a whole added two points.
   The one kind where lift and the record agree is the flagged solo Under (64% of every flagged solo line, 73% of
   the engine's picks among them, above), and that is the book's own share, not the model's chances: the engine
   was level with the book. The close cannot be read until open issue 12 is settled.
5. **Conditions on trial:** as point 8 above; none reached its count. In the scratch daily S3 now reads "running"
   (the fix of this morning works); E2's note reads +0.0012 there for the reason in point 1.
6. **Candidates in the shadow, since week 10** (353 lines, one week): the flat weight 0.5 +0.0004, the combined gap
   centred on the week's mean -0.0013, the solo level for lined players -0.0002. None is adopted before 2026-12-08
   (R6).
7. **The misses** (Sunday's 39 counted losses; box score, snap counts, `data/cache/projections.csv`): 17 lost by one
   tackle, 16 by two, 6 by three or more. The six: Foyesade Oluokun solo Under 4.5 (9; 100% of 57 snaps, expected
   82%), Caleb Downs assists Under 2.5 (8; 100% of 65, expected 92%), Eric Wilson solo Under 3.5 (6; 100% of 55,
   expected 92%), Demetrius Knight Jr. solo Under 3.5 (6; 84% of 61, expected 75%), Minkah Fitzpatrick combined Over
   6.5 (2; 100% of 57: no snap cause), Nate Landman solo Over 3.5 (1; 20 snaps, 57%, expected 75%: the Rams' defence
   was on the field for 35 snaps against 67.6 expected, the plays-faced noise the pitfalls name). The four Unders
   are all players on the field every snap, the audit's 24b; nothing else can be shown. All six A and B losses were
   by one or two tackles; Andrew Van Ginkel's A (questionable, 65% of the snaps) was no longer a pick at the
   last pull and counts as bet, as the rules say.
8. **Internal validation** (scratch daily, 32,029 games): no flag. Final projection against the factor model by
   fold, deviance: 2024 1.4032 against 1.4412, 2025 1.3396 against 1.3920, 2026 1.3266 against 1.3883; overall
   -0.0484 (t -11.5), regulars -0.0161 (t -3.0). Regulars' bias +0.021 overall, +0.145 in 2026. No factor "hurts";
   none out of the model is a "candidate" (nearest: role shift on regulars t -1.6). Tails 5.6% below the 5th
   percentile, 4.6% above the 95th.
9. **Open issues 1 to 6:** (1) the edge on live weeks: -0.0020, one week, nothing yet. (2) the model below the
   book: the board went Under this week (Overs 44% to 47%), so the lean cost nothing; the 2026 regulars' bias is
   still +0.14 a game. (3) grade order: A 7-4, B 9-2, C 34-37; A and B overlap entirely, both above C. (4) the
   linemen pocket: DL 4-4 since the engine. (5) next man up: no pick; 941 games now, 12% low. (6) Overs: 12-13,
   25 of 40.
10. **What changed:** nothing; frozen until 2026-12-08. For the owner: two defects, both in the measurement and
    neither in a pick: (a) the scoreboard scores lines the misfit guard bars (open issue 26); (b) **the stakes as
    recorded exceed the caps** (open issue 27): Sunday's counted bets carry 31.3 units against the 25-a-day cap,
    and Vikings at Packers 6.31 against the 5-a-game cap (5.63 on the 12 bets first logged at the Saturday-night
    pull). A
    logged pick keeps the stake of the last board it was a pick on, and each board caps only what is on it, so
    the caps hold board by board and not over the slate day as bet. The +3.45 at the stakes is therefore on 33.6
    units the caps would not have allowed. The odds key ends on 2026-12-10 (open issue 7). Monday night (Chargers
    at Ravens) carries three pending bets (one B, two C); Tuesday's run closes the week.

### Week 10, opened Friday 2026-11-13 with Thursday's slate (standing post-mortem, 8:59 am MST; measures only, nothing changed)

Grading had landed: `data/weekly_five.md` generated 2026-11-13 10:16 UTC, nine hours after the kickoff of Commanders
at Giants (2026-11-13 01:15 UTC). This is the first slate under the engine, H1 and S3: one game, one book with two-way
lines (DraftKings), 30 closing lines, six bets. Monday's run adds Sunday; Tuesday's closes the week.

1. **Scoreboard since week 10:** 30 lines, book 0.6424, model alone 0.7214, engine 0.6719: the engine is **worse
   than the book by 0.0295**, no give or take (one week). By market: assists -0.0376, combined -0.0313, solo -0.0197,
   10 lines each. Not distinguishable from nothing: one game. Background only, in-sample: weeks 2 to 9 with this
   week, +0.0076 (give or take 0.0030; t +2.6) on 2,597 lines.
2. **Record since the engine: 2-4 (33%, range 9% to 71%), -2.53 units at 1 a bet, -0.16 on 2.25 staked;** the win
   chance said 63%. It means nothing yet, and less than six bets suggests: three of the four losses are one
   player (Micah McFadden's combined, solo and assists Unders). A player counted once: 2-2.
   - By grade: A 1-0 (21% to 100%; Arvell Reese Under 5.5 solo, 4 solo tackles, +0.62), B none, C 1-4 (20%, 3% to
     64%, -3.16 at 1 a bet, -0.79 at the stakes). The ranges overlap entirely; no order can be read.
   - By side and market: Under solo 1-2, Under combined 0-1, Under assists 0-1 (the assists trial, 7-6 over all
     plays), Over solo 1-0 (Jeremy Reaves Over 2.5, 7 solo). By position: LB 1-4, S 1-0.
   - Solo Unders on a flagged line 1-0 (Reese, the book's solo line 65% of its combined line); on an unflagged line
     0-2 (McFadden 4.5, Sonny Styles 4.5; each had 5).
   - Locks 1-0 (Reese); every lock to date 11-4 (73%, +4.08 units). No parlay this slate (no combined leg
     qualified); parlays stay 1-2. Sleepers on their own record 2-1 this slate (Reese won, Styles lost, Greg Newsome
     combined Over 3.5 won with 4), 5-3 and +0.85 units since their rules were frozen.
   - Stakes against the caps: 2.25 units on the day (A 1, five C at 0.25) against 25; 2.25 in the game against 5;
     the largest kind, solo Unders, 1.5 against 20. Far inside all three.
   - The bet counted is the first line logged, or the best grade: McFadden's solo Under counts at 4.5 (lost with
     5) and not at the 5.5 logged two hours later (won); his combined Under counts at 9.5 (lost with 10; the 8.5
     at the close lost too); Reese counts as the A at 5.5 and not the C at 4.5 (both won).
3. **Calibration since the engine** (one to three bets a bucket: nothing to read). Win chance: said 55%, hit 0 of
   1; 59%, 1 of 1; 63%, 0 of 1; 66%, 1 of 3. The model's own chance: said 64%, 0 of 1; 67%, 1 of 2; 73%, 1 of 2;
   83%, 0 of 1. The 83% and both 73-76% misses are McFadden, in a new role (two games; open issue 24a).
4. **Luck or skill:** the week so far is the level of the market. Every closing line of the game: the Over won
   69% on combined (13 lines, the book's fair chance 50%), 60% on solo (10, 49%) and 60% on assists (10, 49%).
   The model sits below the book (open issue 2), so the engine's score suffered and five of the six bets were
   Unders in a game that ran over, with no choice of lines in it. Within that: Unders hit 1 of 5 (20%)
   against a board base of 38% on 33 lines, lift -18 points ("we picked badly, few picks"); the one Over won
   against a base of 64%. The luck table says the Unders "beat the close" 100% while the no-vig closing-line
   value of all nine logged rows is negative (-0.1 to -9.8 points): open issue 12 again, not a finding. No kind
   of pick has lift, the close and the record agreeing; no kind is evidence either way on five picks.
5. **Conditions on trial** (copied from the weekly log): H1 A picks 1 of 30, 1-0, running. H1 B picks 0 of 40,
   running. H1 C picks 5 of 100, 1-4, running. E4 the old A rule 2 of 30, 1-1, running. E6 Over picks 1 of 40,
   1-0, running. H1 solo Unders on an unflagged line 2 of 40, 0-2, running. E5 locks 1-0, running. E2 the
   engine's weight 1 of 4 weeks, margin -0.0295, running. S3 stakes by grade: 6 picks, **shown as "read it now",
   which is a labelling defect and not a condition met** (its text and decision S3 say after week 13; see point
   10). At this slate the ladder lost 0.16 on 2.25 (-7%) where the same picks at one size lost 2.53 on 6 (-42%).
   None reached its count.
6. **Candidates in the shadow, since week 10** (30 lines, one week, no give or take): flat weight 0.5, -0.0028;
   the combined gap centred on the week's mean, +0.0012; the solo level for lined players, -0.0016. None is
   adopted before 2026-12-08 (R6).
7. **The misses** (four counted losses; snap counts from the stats feed): three within one tackle of the line
   (McFadden combined 10 on 9.5 and solo 5 on 4.5; Styles solo 5 on 4.5), one further out (McFadden assists 5 on
   3.5). None is a snap surprise: McFadden played 69 of 69 snaps where the share model expected 90% (his card
   said new role, 100% last game against 40% on the season), Styles 65 of 65 (expected 92%), and the Giants'
   defence was on the field for 69 snaps against 64.8 expected. What the box score does show is that the model's
   own number for McFadden was far too low (6.4 combined, he made 10), which the checklist had flagged (new
   role, two games; never a lock or an A) and which the bias audit named (24a: the model's sureness above 75%
   stops paying). Nothing else can be shown as a cause.
8. **Internal validation** (scratch daily, 31,544 games, 709 projections for week 10, level for lined players
   1.008): no flag raised. Final projection against the factor model, deviance by fold: 2024 1.4047 against
   1.4412, 2025 1.3395 against 1.3920, 2026 1.3170 against 1.3791; overall -0.0476 (t -10.6), regulars -0.0141
   (t -2.8). Regulars' bias +0.020 overall, +0.152 in 2026. No factor "hurts", no factor out of the model is a
   "candidate" (nearest: role shift on regulars, t -1.7; bar -2). Tails: 5.9% below the 5th percentile, 4.9%
   above the 95th.
9. **Open issues:** (1) the edge on live weeks: first live week negative, -0.0295 on one game; no information
   yet. (2) the model below the book: the whole board went Over (60% to 69%) and the model was on the wrong side
   of the level, as in weeks 7 to 9 on combined; the 2026 regulars' bias is +0.15 a game. (3) grade order: A 1-0,
   C 1-4; nothing to read. (4) the linemen pocket: no lineman pick. (5) next man up: no pick; still 918 games,
   12% low. (6) Overs: 1-0 since the engine, 1 of 40.
10. **What changed:** nothing; frozen until 2026-12-08. For the owner: (a) a small defect in the display, left
    for your session (open issue 25): the S3 line under "Rules on trial" reads "read it now" from its first graded
    pick, because `grade.engine_era`'s `watch` gives that state to any condition with neither a count nor a bar
    (`pipeline/grade.py`, line 684); it should stay "running" until week 13 is graded. No pick, grade or stake is
    touched by it. (b) The odds key ends on 2026-12-10 (open issue 7); 1,872 credits were left before Thursday's
    last two pulls. (c) Next slate: Sunday is the first full board under H1, the first with B picks and more than
    one A; watch flagged against unflagged solo Unders and whether the board's Overs keep running above the
    book's fair chance.

### Week 9 closed, Tuesday 2026-11-10 (standing post-mortem, 8:20 am MST; measures only, nothing changed)

Grading had landed: `data/weekly_five.md` generated 2026-11-10 10:16 UTC, after the last logged kickoff of the week
(Sunday night, 2026-11-09 01:20 UTC). **Monday night's game of week 9 carried no pick**: no pick in `data/picks.csv`
has a kickoff after Sunday night, so this slate adds no bet to any record. Week 10 has no line and no graded pick
yet (first kickoff Thursday 2026-11-12, 19:15 Edmonton).

1. **Scoreboard since week 10:** none (0 lines). Weeks 7 to 9 are in-sample background only: engine better than the
   book by +0.0091 (give or take 0.0033; t +2.8) on 912 lines; solo +0.0173 (0.0049), combined +0.0012 (0.0034),
   assists +0.0085. These test nothing. Distinguishable from nothing out of sample: not yet measurable.
2. **Record since the engine:** none graded. Counted record of all rules to date (scratch daily, 619 rows logged):
   200-183 (52%, range 43% to 61%), +0.14 u at 1 a bet; A 13-9 (59%, 37% to 78%, claimed 64%), B 74-63 (54%, 43% to
   65%, claimed 59%), C 46-45 (51%, 38% to 63%, claimed 57%): A over B over C in the point estimates, every range
   overlaps. Locks 10-4 (71%), +3.45 u. Parlays 1-2. Week 9 alone (results.json, one row per bet, counted): 73-67,
   6 void, which differs from the Sunday entry's best-grade-per-player count (68-63); both are the same bets seen
   with and without the void and duplicate rows, not a regrade. Stakes per slate day against the caps: not
   assessed this run (no engine-era slate).
3. **Calibration:** nothing since the engine. All weeks, engine's side on every line: said 42% hit 55%, 48/49,
   52/55, 57/58, 62/63, 69/73 (91 to 252 lines a bucket): no sign of over-claiming at any chance on the
   in-sample weeks.
4. **Luck or skill:** nothing new. Week 9 (already written): Unders lift -0% over the board (53% on 53%), the
   market's level, not selection. The whole board's Overs won 34%/38%/47% on solo in weeks 7/8/9 against a fair
   49% to 50%: the solo level swung 13 points from week 8 to week 9.
5. **Conditions on trial** (all 0 graded, state running): E4 A picks 0/30, E4 old A rule 0/30, E5 combined A
   0/20, E6 Overs 0/40, E5 locks 0, E2 0/4 weeks, S1 0/4 weeks. None reached its count.
6. **Shadow candidates since week 10:** none graded. All weeks (in-sample included): flat 0.5 weight -0.0012
   (t -2.0), centred combined gap +0.0006 (t +7.3), lined-player solo level +0.0008 (t +0.6). None adopted before
   2026-12-08; rule R6.
7. **Misses:** no losing pick on this slate (no pick), so no box-score audit.
8. **Backtest (scratch daily, 31,506 games):** no flags raised. Final projection against the factor model by
   fold, deviance: 2024 1.4071 vs 1.4412, 2025 1.3399 vs 1.3920, 2026 1.3181 vs 1.3802; overall -0.0464 (t -10.6),
   regulars (starters) -0.0124 (t -2.4). Regulars' bias +0.024 overall, +0.140 in 2026 (open issue 2). No factor
   "hurts" and none out of the model is a "candidate" (role-shift regulars t -1.7, the nearest; bar -2). Tails: 5.1%
   below the 5th percentile, 4.8% above the 95th.
9. **Open issues:** (2) model below the book: the 2026 regulars' bias is +0.14 a game, nothing new. (3) grade
   order: A 13-9 over B 74-63 over C 46-45 on all weeks, ranges overlap, 30 engine-era A picks still to come.
   (4) linemen pocket: nothing new. (5) next man up: still 918 games, 12% low out of sample. (6) Overs: 0 engine-era
   Over picks; Over combined 13-16, Over solo 7-11 over all plays.
10. **What changed:** nothing; frozen until 2026-12-08. For the owner: the odds-credit state (open issue 7)
   decides whether the Wednesday early look and the pre-kickoff pulls can run for week 10. The scratch run had no
   password for the sealed site files (`meta.json.enc` treated as missing), which is expected.

### Week 9 through Sunday, 2026 (graded 2026-11-09 from ESPN finals; Monday's game pending; written 6 am MST at the owner's request)

**Record** (one row per player, market and side, best grade): 68-63 (52%), -4.1 u at the logged prices. A 9-8
(-2.2 u; solo 9-7), B 41-30 (+3.5 u), C 18-25 (-5.4 u). Locks 3-2 (-0.2 u): Stewart (-280) and Sherwood lost,
Henderson, Stokes and Young won. Parlay 0-1 (Gardner Under 4.5 leg lost).

**Luck table:** Unders 219 picks, hit 55% against a 51% board (lift +4), claimed 63%, beat the close 18%. The board
moved against the solo Under: every closing solo Under went 71-66 (-1%/bet) after +24% and +19% in weeks 7-8. League
solo share 0.549 (0.565 in the 12:00 Edmonton window, 0.499 in weeks 7-8). The lift is real but small; the record
is the regime.

**Calibration:** claimed 60%, hit 52% (all picks); A claimed 64%, hit 53%; C claimed 59%, hit 42%. Week 8's A
claims were 6.6 points above their prices (0.648 vs 0.582); week 9's were 2 points above (0.642 vs 0.622).

**By market, side, signal, window:** solo 63-60 (-5.2 u), combined 5-3 (+1.0 u); Unders 68-62, the one Over lost;
outlier fade 8-5 (+1.4 u), price gap only 60-58 (-5.6 u); by position CB 20-16, DL 8-8, LB 21-20, S 19-19. By kickoff
(Edmonton): Thursday 6-1, Sunday 8:30 (international) 6-3, 12:00 29-39 (-14.1 u), 15:05 and 15:25 21-14 (+3.7 u), 19:20
6-6. The 12:00 window was the high-solo-share window (0.565), not a timing failure: the earliest pull's picks for
it went 9-3, the later pulls' 20-36.

**Why the A grades failed:** six of the eight A losses (Sherwood, Henley, Pitre, Greenlaw, Stewart, Brown) had a
claimed chance at or below the price's own (claimed edge -3% to +1%); they were A because the return bar and the
lock score's EV term use the pricer's probability, which shrinks less than the claim. Heavy-juice Unders with no
cushion lose as a group when the solo share turns. Across all picks of weeks 8-9, claimed edge under 0: 12-20 (-34%);
0-4%: 14-11 (-2%); 4-15%: 57-36 (+11%); over 15%: 43-41. A at 4%+: 13-2 (7-0, 6-2); A under 4%: 6-6.

**What changed because of it:** the claimed-edge gate (changelog 2026-11-09, morning). Retroactively, at the logged
prices: week 9 A 6-2 (+2.2 u) instead of 9-8 (-2.2 u), Sunday locks Gibbens, Henderson, Stokes, Belton, Allen
5-0 instead of 3-2; week 8 A 6-0 instead of 10-0 (it would have dropped four winners: Walker, Styles, Marshall
and the McDuffie solo row). Week 7 logged no claims and cannot be checked.

## Changelog

Newest first. Entries through 2026-11-09 (evening) are in MODEL_LOG_ARCHIVE.md.

### 2026-12-31, later (NHL hits: legs hit, every leg counted)

**What.** The hockey page's totals (Active, Settled and ROI) show "legs hit": every leg that won or lost, singles and parlay
legs alike, as a percentage and a record. A leg of a parlay that is still open counts once its own game is in; a void, a push
and a leg the parlay no longer needed are left out. The bet record beside it now says "bets won" with its percentage. The
totals grid fits its tiles to the width (five on Active and Settled). The ROI tab's leg tables count legs of open parlays too.

**Why.** The owner asked for an overall hit rate that includes each parlay's legs, since a parlay counts as one bet but holds
several picks (easier site).

**Evidence.** `tests/browser_test.py`: on the test's bets the legs hit read 4-3 (57%) by hand, 5-3 after a win on another day;
the page is clean at a phone's width and a computer's. Smoke test passes.

**Revert.** Remove `legTally`/`legTile` and their tiles from `docs/nhl.html` and the two checks from `tests/browser_test.py`.

### 2026-12-31 (NHL hits: an ROI tab)

**What.** The hockey page (`docs/nhl.html`) has a third tab, ROI, next to Active and Settled. It shows profit, the return on the
money staked (ROI = profit / stake on bets that won or lost; a void or a push returns its stake and is left out), the money
staked, and the record with how often the bets hit against how often they had to hit to break even at their prices. Below:
the running profit by day (a line with a tooltip per day and a table of the days), then ROI by kind (singles, 2-leg, 3+ leg
parlays), by line (singles), by price band (each bet at its own price; a parlay at the slip's) and by book, and every leg's hit
rate by line and by player (singles and parlay legs alike, players with two legs or more). It reads the same bets in the browser;
nothing new is stored.

**Why.** The owner asked for an ROI tracker for NHL hits (easier site). Settled showed only the record and total profit.

**Evidence.** `tests/browser_test.py`: on the test's settled bets the tab shows -$35.85 on $80 staked, -44.8%, singles 1-2
with a void at -50.9% and 2-leg parlays 1-1 at -26.4% (worked by hand); a win on an earlier day draws the running profit,
the tooltip names the day and its total to date, and the tab is clean at a phone's width and a computer's. Smoke test passes.

**Revert.** Remove the ROI tab button and `renderROI` with its helpers from `docs/nhl.html`, and the ROI checks from
`tests/browser_test.py`; nothing else depends on them.

### 2026-12-30, evening (Alt lines: value legs and two tickets replace the near-sure parlay; DraftKings' alternate ladder pulled live)

**What.** The parlay of the day (five near-sure legs) is gone. In its place: (1) **DraftKings' alternate solo ladder**
is asked for with every full odds pull (`config.ODDS_MARKETS`, +1 credit a game; the budget drops it first, with the
assists market) and saved apart in `data/odds_alt`, never on the board. (2) Each Under rung is priced: a book's own
Under where one posts the line (the best of them), else the complement of DraftKings' alternate Over with a 5% margin
added, marked "≈". (3) A **value leg** is an Under for a settled role that the model makes worth 5%+ more than that
price. (4) Two **tickets** for the next slate day, one leg a game, largest edges first: the **Steady three** (three
legs priced -300 to -700, about +100) and the **Value two** (two legs priced -150 to -250, about +150), each with
Stake's-price box and a button to track it. (5) The ladder shows each rung's price and edge. Prices are matched on
normalised names ("Jessie Bates III" at the book). The legs and tickets are logged in `data/alt_value_legs.csv` at
their price (the morning's `data/alt_legs.csv`, 136 ungraded near-sure legs, is removed).
**Why.** The owner: "make sure that we're not including legs that we estimate to be kind of dumb to bet on, like you
would have to bet on so many -5000 legs to even have a chance at creating a +100 ticket ... find some holes maybe in
some of the betting lines and see if we can string together a couple -400s". A near-sure leg the book prices at -3000
adds 3% to a ticket; the edge is in legs the book misprices, not in legs the model is surest of. Vision 3 (a more
reliable five, here a ticket that can pay) and rule 0 (the price only decides whether a leg pays).
**Evidence.** Walk-forward on every DraftKings alternate solo rung of 2025 weeks 6-18 and 2026 weeks 9 and 16 (8,100
rungs matched; calibration trained on earlier seasons only), the Under priced as above:
(1) *Unders by price band, edge 5%+:* -150 to -250, 436 legs, hit 75.9% said 75.2%, +16.2% a bet; -250 to -400, 313,
79.6% / 84.2%, +4.8%; -400 to -700, 212, 91.5% / 90.7%, +9.6%; -700 to -1500, 92, +6.4%. With an 8% margin instead of
5% (a pricier book): +10.7%, +5.7%, +10.7%. *Every* Under shorter than -700 without the edge filter: -0.7% and -1.7%.
(2) *Overs at DraftKings' own price:* -11.7% to -16.7% a bet in every band; with the model's 5%+ edge about break-even
on 91 legs. Never picked.
(3) *By season:* 2025 value Unders -150 to -700 hit 82.2% said 81.7%, +13.0% (831); **2026, two weeks only: 70.0% said
80.7%, -1.9% (130)**: week 9 +1.1%, week 16 -6.9%. 11 of the 15 weeks were up.
(4) *Tickets, one leg a game, the week's largest edges:* Steady three won 11 of 15 weeks at about +107 (said 72%; legs
hit 87.7% said 88.0%, +8.7% a leg); Value two won 11 of 15 at about +150 (said 64%); every pair of value legs from
separate games hit 58.7% said 58.8% (6,354 pairs, +29.8%). Week 16 replayed through the new board from that morning's
ladder: Steady three Queen U5.5 -403, Blackmon U4.5 -378, Walker U5.5 -323 (+107, 69%) lost (Blackmon 5, Walker 6);
Value two Queen U4.5 -177, Walker U4.5 -151 (+160, 59%) lost; the week's 31 value legs: steady band 10 of 13 (said
87%) -0.53u, value band 13 of 18 (said 73%) +1.96u.
(5) Smoke test (the ladder saved apart; every Under priced from it; tickets inside their bands at 5%+ edge, one a game;
a ticket fixed at kickoff when prices then move; legs graded with their return at the logged price) and browser test
(a ticket with its total price, the price check, value legs, a ladder that marks the value rung, a leg sent to My
board) pass. A real daily in a scratch copy ran clean (2m45s; no prices for week 17 yet).
**Caveats.** The price behind every number above is an estimate from DraftKings' Over; Stake's own alternate Unders
ran from 12 points shorter to 5 longer than that on the owner's ten legs of week 16, so a ticket is only as good as the
price typed into its box. 2026 has two weeks of ladders and both ran under what they said.
**Revert if** (AL1) the first 150 graded value legs return under 0 at their logged prices or hit more than 4 points
under what they said, or the Steady three wins under 8 of its first 15.

### 2026-12-30, afternoon (alternate solo lines: every defender's ladder, the near-sure legs and a parlay of the day, on the site and recorded)

**What.** A new tab, **Alt lines**, built by every daily and every odds pull (`run.write_alt_lines`,
`pipeline/altlines.py`, `config.ALTLINES`; decision AL1). For each defender with 60%+ of the snaps expected in a game
still to play: the chance and grade (5.0 a coin flip to 10.0 at 98%) of every solo line from 0.5 to 12.5, Under and
Over, with **Pay up to**, the longest price the chance is worth, and DraftKings' alternate Over beside it when a ladder
was pulled that week (no ladder is pulled automatically: they cost about 20 credits a game). The **near-sure legs**:
for each settled-role player, the Under nearest his expected count that grades 9.8+ (at most five over it), listed by
day. The **parlay of the day**: the next Edmonton slate day with two or more games still to kick off, one leg a game
(the smallest cushion: a game with more plays than forecast sinks every Under in it at once), the surest five; a box
takes Stake's price and says whether it pays, and one button tracks it on My board. Players ruled out drop off. The
legs are written to `data/alt_legs.csv` (a game not yet started is rewritten each run; one that has kicked off is
frozen, and a day's parlay is fixed at its first kickoff), graded on the official solo count each morning, and
counted on the tab. My board's parlay builder now prices a solo leg from this ladder when the rung is there ("alt-line
grade"), so an alternate line at Stake gets its own calibrated chance rather than one read back from the book's line.
Players without the ladder keep the old way. The calibration's study: `tools/altline_study.py`.
**Why.** The owner: "if we are maybe estimating a player to get under four tackles and we can get them on an alternate
line for under six tackles at like -300 that could be a great parlay opportunity". The experiment of 2026-12-27 graded
those lines by hand for one Sunday; this makes it a daily output with a record (vision 2, timelier; vision 1, easier).
The edge it can hold is the one the vision names: a far Under is a line the book prices by rule of thumb, and the model
says how far the rung is from the player's own count. Rule 0 holds: a price never enters a chance, a grade or the
choice of a leg; it is only compared with "Pay up to".
**Evidence.** (1) **Calibration, walk-forward by season** on the Baseboard's own out-of-sample rows (one row per lined
player-game and solo rung kept where the raw chance is 50% to 99.99%; train on earlier seasons, test on the next).
2025 Unders (trained on 2024, 16,662 rungs): said 61.2% hit 63.5%, 75.1/77.8, 82.7/81.0, 87.7/89.4, 91.6/91.1,
94.1/95.2, 96.1/95.7, 97.5/97.7, 99.6/99.6; grade 9.8+ said 99.2% hit 99.3% (7,276). 2026 Unders (trained on 2024-25,
19,274 rungs through week 16): 61.5/60.5, 75.1/74.8, 82.6/83.5, 87.6/86.6, 91.5/91.8, 94.0/93.2, 96.1/95.6, 97.5/97.7,
99.6/99.6; 9.8+ said 99.3% hit 99.2% (7,968). Overs: 2025 run 2 to 3 points under what they say in the middle bands
(said 82.5 hit 79.4; 87.5/84.3), 2026 within 3 points either way; the near-sure legs and the parlay are Unders only.
The coefficients stored are fitted on all three seasons (Under: -1.0066, 4.5834, -3.6358, -0.157, -1.4865; Over:
0.6177, -1.0764, 2.1177, 0.1036, 1.7211). (2) **The near-sure legs as the tab picks them**, out of sample: 2025, 1,259
legs, said 97.1% hit 97.5% (32 missed), average line 3.9 over the expected count; 2026, 1,311, said 97.1% hit 97.1%
(38 missed). At 9.5+ instead: 95.7% and 94.7%, too many misses to parlay five. (3) **A five-leg parlay a week**, one leg
a team, the surest five: 2025 won 17 of 18 weeks (said 89.5%), 2026 15 of 16 (said 89.5%); at 9.5+ only 12 of 18 and
14 of 16. The parlay of the day is the same rule on one slate day. (4) **Week 17 board** (Wednesday): 313 defenders, 136
near-sure legs, Saturday's parlay Travon Walker U4.5 (98%) and George Karlaftis U4.5 (97%), 95% together, worth -2030.
(5) Smoke test (the ladder's file and grades, the calibration's direction and fair prices, a parlay fixed at kickoff
when the board then moves, the legs graded and counted) and browser test (the tab at a phone's and a computer's
width, the price box, a ladder opened, a leg sent to My board at the alt-line chance) pass. A real daily in a scratch
copy ran clean in 2m13s and wrote the file. The first push failed GitHub's browser test: its Chromium's wider fonts
pushed the sixth tab column past a 390px screen; the phone's tab bar now uses columns that cannot grow past a sixth
(`minmax(0, 1fr)`), checked with a wide fallback font at 360 and 390px.
**Caveats.** Books shade far Unders: a 98% leg is worth -4900, and if Stake asks -1500 the leg still pays but a parlay
of five such legs at -1500 each pays only +38%. The tab says what each is worth; it does not say Stake's price. The record
starts with week 17's games; the walk-forward is on lined players (those with a book line), the tab shows every
defender with 60%+ of the snaps, so the near-sure legs are held to settled roles.
**Revert if** (AL1) the near-sure legs hit more than 2 points under what they said over their first 300, or the
parlays of the day win under 75% over their first 20: the tab then says they are a test, not a play.

### 2026-12-30 (the C grade is off: a 58% to 60% chance is no longer a pick; BB4's refit run and not needed)

**What.** `config.BASEBOARD["c_off"] = True`: `baseboard.grade` gives no C, so a line at 58% to 60% is not a pick and
its card says why. A and B are untouched (stakes 1 and 0.5, the same bars). The site's legend says C is not bet.
**Why.** The owner, after week 16: "we need to rework the [C] picks because we had 30 picks and it was not good
enough". C went 12-18 (40%) when it said 59%; B 38-20, A 2-2. A more reliable list of picks (vision 3).
**Evidence.** (1) **BB4's refit**, allowed after 300 new graded lines (393): `tools/baseboard_study.py` with data
through week 16. The calibration moved under 0.01 (combined 0.0046/0.4961 to 0.0074/0.4957, solo -0.1252/0.6227 to
-0.1216/0.6308, assists 0.2178/0.7633 to 0.2227/0.7603); log-loss against the book 2024 0.6838/0.6787, 2025
0.6859/0.6752, 2026 (now with week 16) 0.6844/0.6827. Not applied: nothing to gain, and BB1's count runs on one
calibration. The chances are not what failed; the band is. (2) **C in the walk-forward** (decision BB6): the weakest
band in every season, 52.6% / 60.3% / 55.7% against 59.0% said. Dropping it lifts the rest's hit rate 2 to 3 points and
the return on the units staked 1 to 2 points, costs 14 units over three seasons (C's small profit), and leaves 83% of
weeks up. (3) **Week 16 replayed** (exact, as only the band goes): 40-22 (64.5%), +3.60 on 33.0 at the stakes, +8.06 at
1 a bet; as bet 52-40, +1.85 on 40.5. (4) Filters that might have kept C did not hold (rejected register). Smoke and
browser tests pass (the smoke test's "no Stack line left unstaked" half is the old engine's and now reads only
there; the grade check expects no C while it is off). A real daily in a scratch copy ran clean (week 17 has no lines
yet, so the first board under the rule is Thursday's).
**Revert if** the 58% to 60% band returns above +5% a bet over its next 150 lines on the line log (BB6).

### 2026-12-29, evening (NHL hits: a bet's stake can be set after it is added)

**What.** Each bet and parlay on the hits page has an "Edit stake" button beside "Edit odds"; the payout follows.
**Why.** The owner sent a Stake parlay to add from a screenshot that did not show the stake, and a link cannot update a
bet already on the device. Easier site.
**Evidence.** Browser test: a form-built parlay at +300 given a $20 stake reads "$20.00 to pay $80.00". Smoke and browser
tests pass. **Revert if** the button is not used or confuses the card.

### 2026-12-27, late morning (My board: parlays count in "Where today is heading", and each leg shows its game clock)

**What.** An open parlay of today's now counts in the banner once a leg has kicked off: heading for a win (its stake
times the price) while no leg is lost or behind its line, for a loss (its stake) otherwise. A leg yet to kick off counts
as on track, and a leg whose live feed is down does not count against it. A parlay not yet started counts in "still to
kick off today". Each live leg's status now starts with the quarter, clock and score, as a single bet's does.
**Why.** The owner: "if the parlay is tracking to hit then it should count toward that value as well", and "the
parlays [should show] the quarter and time for each leg the same way individual bets do". Easier site.
**Evidence.** Browser test: a parlay's legs in the third quarter show "3rd 7:00 · GB 0-17 MIN"; the banner moves by the
parlay's $17.87 (and the single's $18) when its behind leg goes back on track. Smoke and browser tests pass.
**Revert if** the banner's total disagrees with the parlays' results at the end of a day.

### 2026-12-27, morning (an experiment, not a rule: graded alternate solo lines, 5.0 to 10.0, written before kickoff)

The owner asked for the model's own solo-tackle lines for every defender today, graded from 10.0 (all but sure) to
5.0 (a coin flip), to parlay the near-sure ones at Stake (whose "Tackles" is solo tackles). Nothing on the site or in
the picks changes; this is a record so the grades can be scored after the games.

**How.** The Baseboard's mean and spread for each defender's solo tackles (week 16 state), turned into the chance of
every Under k.5 and Over k.5, then calibrated by logistic regression on the Baseboard's own walk-forward rows of 2024
and 2025 (one row per lined player-game and threshold): the raw chance, the chance in a busy (Unders) or quiet (Overs)
game one plays-model miss away, a settled role and the snap-share swing. Grade = 5 + 5 x (chance - 0.5) / 0.48, so 10.0
is 98%, 9.5 93%, 9.0 88%, 8.0 79%; capped at 9.4 unless the role is settled (BB's A-role test). Rule 0 holds: no price
enters a grade. **Tested on 2026 (out of sample, 15 weeks):** Unders said 94.0% hit 93.2%, 96.1% hit 95.7%, 97.5% hit
97.8%, 99.6% hit 99.6%; Overs said 96.0% hit 96.6%, 98.3% hit 98.0%; every band within two points.

**Today.** 163 defenders with 60%+ of snaps expected (plus Kaden Elliss, 19% last week, on the owner's parlay), every
line from 50% up: `data/experiments/alt_grades_2026_wk16.csv`. The owner's three Stake parlays graded: 2-leg (Blackmon
U4.5 9.0, Dean U6.5 8.3) 72% together; 3-leg (Mascarenas-Arnold U5.5 7.6, Davis U4.5 8.7, Watts U4.5 8.2) 52%; 4-leg
(K. Elliss U4.5 7.9, Trader U4.5 9.4, Brisker U4.5 8.3, Tranquill U5.5 8.1) 48%. The surest Under per game sits about
three tackles above the mean (96% to 97.5%); the surest legs of all are Over 0.5 on the busiest tacklers (98% to 99%).

**Re-graded on price (later that morning).** Stake's prop odds sit behind a bot check and were not read. DraftKings'
alternate solo ladders for the nine Sunday games were pulled instead (`data/odds_alt/2026/wk16/`, 470 prices, 160
credits, 3,622 left). Value grade = 5 + 5 x log3(the market's miss chance / the model's miss chance), clipped 0 to 10.
The market's Under is the complement of the ladder's Over with a 5% margin taken out. Bet grade = the average of hit and
value, so a price only lifts a leg where the market disagrees in the model's favour (rule 0 holds). On the owner's ten
Stake legs, Stake's price ran from 12 points shorter to 5 points longer than DraftKings' complement, so no Stake price
is inferred. Best value at Stake: Walker U5.5 -203 (model 87%) and Davis U4.5 -240 (86%); priced past the model:
Brisker U4.5 -528 (82%). The near-sure five (one Under per game, settled, hit 9.8+, value 9.5+: Roquan Smith U7.5,
Azareye'h Thomas U5.5, Patrick Queen U6.5, Blackmon U5.5, Walker U7.5) is 85% together and worth -559 or better. 22
mid-ladder DraftKings Overs priced above the model's chance (52% to 78%) are recorded too, to read with the rest.

**To read after the week.** Hit rate by grade band against the chance claimed, Unders and Overs apart, and whether the
near-10 legs (9.8+) lost more than one in thirty. If the bands hold over a few weeks, a graded alternate-line list
could go on the site as an aid for the owner's Stake parlays (a site change, through the protocol).

### 2026-12-27, morning, later still (My board keeps bets a phone will not save)

The owner's screen recording showed "Added 1 bet from the link." and then a board with only his single. The synced
board file on GitHub had not been written since 8:42 pm, though Sync was on: the phone never kept the bet, so the
write to the browser's storage was failing (Safari refuses writes once the storage that every app on
evandamours.github.io shares is full, or the phone is nearly full) and the board swallowed the error, as every write
there did. **What.** `docs/index.html`: every write of a week goes through one helper that checks the write was kept;
a week the phone will not save is kept in memory for the visit (the board shows and tracks it) and Sync still carries
it to GitHub and back, so with Sync on nothing is lost; My board shows a note saying the phone would not save, with
Safari's reason and the largest things in the site's storage; the link's note says the same. An imported bet is now
stamped as changed when it is imported, so it wins a sync over any older removal. The owner's parlay was also written
into his synced board file, so his phone picks it up on its next sync. **Evidence.** Smoke test and browser test
passed, with a new check at both widths: with the browser refusing to save, a link's parlay still shows as a tracked
card, nothing is written, and the note names the full storage. **Revert condition.** None expected; if the phone turns
out to save normally, the note never shows and nothing changes.

### 2026-12-27, morning, later (a transfer link imports without a dialog)

After the count fix the owner's import link still added nothing on his phone (Safari, opened from the Claude app): the
board showed only his single. Two ways it fails there: Safari can drop a confirm box on a page opened from another app
(the import then reads as cancelled and the hash is cleared), and a link opened on a tab already showing the board
changes only the hash, so the page never reloads and the import never runs. **What.** `docs/index.html`: a transfer
link imports at once, without a confirm (it only adds; bets already there are kept and the same link twice adds
nothing), and a note at the top says what it did; a `hashchange` listener imports a link opened on a board already
showing. **Evidence.** Smoke test and browser test passed, with new checks at both widths: a link opened on a board
already showing adds its parlay with no dialog and says so, and the same link twice adds nothing; a fresh load of the
owner's link in a headless browser imports it with no dialog. **Revert condition.** A link that adds bets the owner did
not mean to add.

### 2026-12-27, morning (a transfer link's confirm counted 0 bets)

The owner opened an import link for a Stake parlay and read it as not working. The link imported correctly, but the
confirm box read "Import a ledger with 0 bets": links carry the short form (`v: 2`, bets under `w`) and the count read
the full form's `weeks`. **What.** `importFromHash` in `docs/index.html` expands the short form before counting and
importing. **Why.** Easier site: a confirm that says 0 invites Cancel. **Evidence.** Smoke test and browser test passed,
with a new check at both widths that a link's confirm counts its bets. **Revert condition.** None: a count fix.

### 2026-12-26, afternoon (NHL hits: the tracker takes parlays)

The owner bet a two-leg hits parlay at Stake (Jeffrey Viel Over 1.5 and Dakota Joshua Over 1.5, $40 at +123) and asked
for parlay support on the NHL hits page. Until now it could only hold singles, so the legs went in as two stake-less
singles and the money could not be followed.

**What.** `docs/nhl.html`: a bet may carry `legs` (each leg a player, side, line and game; its own price optional) with
one price, stake and book. The form gains "+ Parlay leg", which gathers legs in a slip, and "Add the parlay", which saves
them with the price and stake typed in. The card shows every leg live (hits, status, on track or behind) and the legs
won; the parlay counts once in the totals. It settles LOST on its first lost leg, WON when every leg is in and none
lost, and void if no leg won. A leg that voids or pushes drops out: the rest is paid at the product of its legs' own
prices when each carries one, else at the slip's price with a note to match the slip (new "Edit odds" on every card,
singles too). A link `nhl.html#add=` takes parlays as well as singles; a parlay's legs added earlier as stake-less
singles are folded into it, with the confirm saying so. Bets already on a device are unchanged (a single is its own
only leg).

**Why.** Easier site: the owner's hits bets are now parlays as often as singles, and he wants to follow them without
typing. It touches neither the tackle model nor its records.

**Evidence.** Smoke test passed; browser test passed, with new checks at both widths: parlays by a link (the stray leg
folded in, a lost leg settling the parlay before its other game ends, a void leg repricing to -212), the same link twice
adding nothing, an open parlay's card (legs live, 1/2, $40 to pay $89.20 at +123), the settled record and profit
counting each parlay once, and a parlay built leg by leg in the form.

**Revert condition.** A parlay that settles wrongly against Stake's own result, or a single that stops tracking.

### 2026-12-22, afternoon (the Baseboard: rebuilt from the ground up; the old and new records kept apart)

**Why.** The owner, after the Slammer's first game (Bolton Under 4.5 solo, 5; Byard Under 3.5 solo, 4): "what are we
anticipating that off of? ... our A picks are trending worse and worse ... We are at 29 A-graded picks and our hit
rate is dog shit compared to our B grades ... The A grade should be a very easy hit ... go back to the baseboards and
fix it and come back with an entirely new model and yes make sure delineate old versus new for week 16 and onward."
And yes to open issues 30 and 31 before Thursday's game.

**What was found (the diagnosis).**
- *Where Monday's expectation came from.* The Slammer cut Bolton from his 5.0 solo a game over his last 8 to 3.7.
  Its inputs held the spread (Chiefs by 10.5) and the total (36.5), but the cut was mostly the trees' noise: the same
  inputs gave 3.6 with the model trained before week 15, 4.4 trained a week later, 4.0 to 4.25 under other seeds.
  The Chiefs' defence then faced 60 plays (carries + completions + sacks), its season high; the Patriots won 23-20.
- *The Slammer's grades were a draw.* Retrained under five seeds on weeks 12 to 15 of 2026 (1,662 lines): its
  expected count moved 0.13 a line on average (0.18 combined); of 45 lines it graded A under some seed, 18 were A
  under all five; of 203 graded A or B under some seed, 78 under all five.
- *Games without a tackle were missing.* Every history here was built from the weekly stat rows, which have none for
  a defender who played and made no tackle: 7,879 player-games since 2022, rolling averages too high for part-timers.
- *The plays a defence faces cannot be called.* Walked forward over 2024 to 2026, the best fit (own and opponent
  volumes, spread, total, home) misses by 7.46 plays a game; the defence's own average by 7.86; the league average by
  7.70. The spread is worth about 2.6 plays per 10 points (2.7 fewer for the Chiefs on Monday, about a quarter of a
  solo tackle for Bolton).
- *Why the A's missed.* The engine's A picks (H1) hit 17-12 (59%) claiming 70%; its own chance at 65-70% hit 53%, at
  70-80% 61%, above 80% 2 of 6. On three seasons no model here hit much over 65% on the chance alone, whatever it claimed.

**What.** `pipeline/baseboard.py` ("The Baseboard" above), `config.BASEBOARD`, `BASEBOARD_ON`, `BASEBOARD_LIVE`;
`run.priced` runs the engine (the card's other numbers), the Slammer (its chance kept as `sl_over`, the second
opinion) and then the Baseboard (pick, grade, stake, chance); the daily builds both (`data/cache/baseboard.pkl` and
`baseboard_feats.csv`). The card's "why" shows the three pieces, the chance against break-even, the busy-game chance,
the second opinion and, for a 62%+ pick that is not an A, why not. Records: decision BB5 (open issues 30 and 31). The
site's legend explains the Baseboard; the Track record tab's first card is the Baseboard's live record, with the old
engine's own record (weeks 10 to 15, closed) beside it, and "Rules on trial" says those were the old engine's rules.
`tools/baseboard_study.py` is the walk-forward.

**Evidence.** BB1 to BB4 and the rejected register. Monday's game scored by the Baseboard out of sample: plays faced
expected 46 for the Chiefs (60) and 52 for the Patriots (49); it would have bet Tranquill Under 4.5 solo (B, won),
Elliss Over 3.5 assists (B, won), Byard Under 3.5 solo (C, lost) and Bolton Under 4.5 solo (C, lost), no A. Honest
limit: even the A's lose about one in four in the test, and weeks 10 to 15 of 2026, the stretch the owner judged the
old A on, went A 17-10 for the new rule too.

**Checked.** Smoke test: the Slammer's checks now read the Baseboard (grade, stake, no leans or sleepers, no combined
or solo Over, the lock score is the chance and only an A is a lock), plus: the three pieces multiply to the expected
count on every call and an A names its role and second opinion; an A needs all three conditions; rule 0 (every price
moved, matched line by line, nothing else moves and no grade rises); the old record ends at week 15 with its own
picks only and the new one starts at week 16; the scoreboard scores each model on its own numbers. Browser test,
both widths. A real daily in a scratch copy: the Slammer trained on 19,528 lined rows, the Baseboard's plays model on
2,158 team-games (miss 7.5 plays), 830 players for week 16; "Since the engine" reads 143-121, +5.47 on 100.6 again
(the two Slammer picks out); week 15's lines priced through it as a check: 3 A, 56 B, 28 C. **Revert:** decisions
BB1 and BB2.

**Watch.** Picks on players at under 70% of the snaps lately claimed 66% to 76% in the test and hit 58% to 60%
(still +6% to +15% a bet; never an A, the role condition stops them). If the live B picks among them hit under 55%
over their first 40, they become C.

### 2026-12-21, afternoon (the rebuild: the Slammer replaces the engine's picks from week 16)

**Why.** The owner, after week 15 (20-21, -1.31 units at the stakes; since the engine 143-121, +5.47 on 100.6, A
17-12 for -0.12 at 1 a bet): "Go back to the drawing board and completely rewrite your entire algorithm ... I want an
entirely new formula ... forget everything from the past." Everything of the old rules was dropped; the past was kept
as test data only, because a formula nobody has tested on past lines is a guess.

**What.** `pipeline/slammer.py` (the formula, "The Slammer" above), `config.SLAMMER` and `SLAMMER_ON`/`SLAMMER_LIVE`,
`run.priced` (every board, the daily, each odds pull and My board's week lines, goes through the Slammer after the
engine fills the card) and `run.train_slammer` (trained in the daily, saved to `data/cache/slammer.pkl` and
`slammer_feats.csv` for the odds pulls). The engine's leans, sleepers, Stack and holes make no pick; parlays stay off.
Locks: the A picks with the highest chance, all three markets (`LOCK_MIN_SCORE` 64). The weekly log gains "Since the
rebuild" (the Slammer's record from week 16, `grade.engine_era(start=...)`); the site's legend explains the Slammer
when the meta carries it (`grading.slammer`); the card's "why" names the expected count, the last 8 games, the snap
share, the win chance against break-even and the grade's bar.

**Evidence.** Decision SL1 to SL4 and the rejected register. Built from raw nflverse stats, snaps, schedules and team
volume and the saved closing lines of 2023 to 2026 (20,041 lines with a result). Two formulas walked forward first
(a classifier of the Over, a count model); the count model won on every season. Its raw chances were far too sure
(claimed returns of +50% on its top picks against about +20% real), hence the calibration and the bands. Week 15 scored
out of sample by the trained model on its closing lines: 34-20, +2.05 units on 29.25 staked (A 10-6, B 8-7, C 16-7),
against the engine's 20-21. Prices: DraftKings' only; with the best price across books the same picks read 2 to 4
points better (pitfall added).

**Checked.** Smoke test: the old engine's rule checks stand down under the Slammer and five new ones run (a pick's
grade is its band, it pays at its price, its stake is its grade's units; no leans or sleepers; never a combined or
solo Over; the lock score is the chance and only an A is a lock; rule 0: moving every price leaves the chance and the
count unchanged and never raises a grade). Browser test, both widths (a week without leans is allowed under the
Slammer). A real daily in a scratch copy: trained on 19,094 lined rows, 855 players. **Revert:** decision SL1.

### 2026-12-14, evening (decision H4: the Stack's solo Unders are B picks)

**Why.** Week 14 went 15-4 (+3.59 units at the stakes; B 5-1, C 10-3) with no A, and the Stack list written down
before Sunday went 9-0 (the recommended ones; 2-4 on those flagged to skip at a price worse than fair). The owner: "We
need to adjust ... some of these picks should have been As to reflect our true intel. There's no way we got this
lucky off that many Cs." The C picks' 10-3 is about a one-in-ten week at their 58% (not a reason to call them A: the
model's surest combined Unders do not hit better); the Stack's leans were the intel left on the table.

**What.** `config.ENGINE["stack"]`; `model.price_lines` scores every solo Under (`stack`, 0 to 4) after the other
grades are set and makes a B of one the engine does not stake at 3+ points with the win chance beating the price,
unless he is out or doubtful, has too few games, is the next man up the share model expects under 60%, or the line
is a misfit; its card names the points. "Rules on trial" gains H4 (from week 15). The site's grade legend says so.
Evidence and revert: decision H4.

**Checked.** Smoke test (a Stack B is a solo Under at 3+ points priced to beat the win chance, staked as a B, and no
unguarded such line is left unstaked; eleven conditions on trial; the synthetic board has no Stack pick to add, its
3+ solo Unders are all A or B already). Week 14 replayed with the rule on the real board (`tools/replay_five.py`):
B 12-3 (+6.2u) against the 5-1 that ran, the Stack adding CJ Allen, Jihaad Campbell, Quincy Williams, Roger
McCreary, A.J. Haulcy, Demetrius Knight Jr., Nick Bolton, Julian Love (at 3.5 on the first pull), and others.
Browser test, both widths. The replays rewritten (`data/replay_seasons.json`, `data/retro_five.json`): every pick at
the stakes 2024 554-365 (+51.4u, from +39.6u), 2025 490-256 (+85.6u, from +79.1u), 2026 weeks 4-9 165-92 (+23.0u,
from +21.2u); B 282-158 (64%), 271-146 (65%), 86-47 (65%), about 28 a week against 17. Like with like (2026 weeks 4-9
replayed the same evening with `stack=None`): +19.5u without, +23.0u with; 75 picks added. Four A picks of that
replay are counted as Stack Bs instead (Turner, Davis, Nohl Williams, Oluokun; 3-1): the player was a Stack B at an
earlier pull and an A at a later one, and one bet per player, market and side keeps the first (decision R2), so the
earlier half-unit B holds the slot. Small and in the rule's favour on units; noted, not changed.

### 2026-12-13, afternoon (the credits reinforce the alternate lines: DraftKings' ladders for 2024 and 2025, and 2023 finished)

**Fetched** (the owner: "do the alt ladders and 2023"; credits 10,378 to 4,159, over 2,000 kept for the live pulls to
the reset on 2027-01-01): DraftKings' alternate ladders at the close (`data/odds_alt`), 2025 weeks 6-18 solo and
combined (3,590 credits; none posted in weeks 4-5) and 2024 weeks 9-18, combined only (1,350; none before week 9, no
solo ladder that season); 2023 weeks 10-18 at the close (1,279; combined only, as weeks 2-9). The ladders are
Over-only ("5+ tackles"): the complement of a rung is the alternate Under the owner bets at Stake.

**What they show.**
- *The book prices tail Overs high on every rung.* Every alternate Over at the close: hit 35.5% and -23.1% a bet
  (2024), 33.6% and -20.3% (2025). A rung priced at 58% (margin included) went Over 50% (2024 combined), 49% (2025
  combined), 46% (2025 solo); at 73%: 64%, 62%, 59%.
- *The A and B picks of the 2025 replay, a tackle up (217):* the alternate Under hit **80.2%**; the ladder's
  complement says at least 66.6%; the engine's chance read back and moved to the line (as the parlay form does)
  77.4%. Two tackles up: **88.9%**, 80.5%, 87.9%.
- *The combined-Under C picks, a tackle up:* 72.9% (2024, 277) and 74.0% (2025, 154) against 58.7% and 59.8% from the
  ladder and 67.7% and 68.7% from the engine; two up 84.5% and 82.5% against 72.1% and 72.9% and 78.4% and 79.2%.
- The engine's alternate-line chance is right to a little cautious (as the replays said on 2026-12-01); the book's
  own ladder runs 10 to 15 points under what happens. The break-even prices that follow, for the owner's Stake bets:
  an A or B a tackle up hits about 80% (break-even -400), two up about 89% (-800); a combined-Under C a tackle up
  about 73% (-270), two up about 84% (-525). One season for solo, two for combined.
- *2023, combined closing lines, no model (2,454 lines, weeks 2-18):* every Under 56.8% and +8.0% a bet, every Over
  -18.5%; Unders at -140 or longer +8.6%, shorter +4.6%: the board leans the way H2's cut does, a fourth season of
  background for it (not a test of the rule: 2023 has no model replay).

Nothing in the model changes. The parlay form's chance already is the engine's; these numbers say it is, if anything,
low for A and B legs and far above the book's ladder.

### 2026-12-13, morning (an experiment, not a rule: the "Stack" score for solo Unders, written down before week 14's Sunday)

**Why.** Owner, with no A pick on week 14's Sunday board: "Invent a new grade and we'll try and test it for this
week ... completely do a new formula just for fun." Three formulas were tried on every closing line of the replays
of 2024, 2025, 2026 weeks 4-9 and the live weeks 10-13 (one unit at the best two-way price, pushes out):
- *The Triangle* (the book's solo + assists lines against its own combined line): the gap is within half a tackle on
  97% of players; the half-tackle lean fails in at least one period on every market and side (best: solo Under where
  solo + assists runs half a tackle high, +5.3 / +9.9 / +15.5 / -2.3%, mostly the flag again). Dead end.
- *Assists share* (the assists line over the combined line): no side pays in all four periods (assists Under at 50%+
  +7.1 / -9.7 / +7.2 / +10.9%).
- **The Stack:** one point each for a solo Under (a) on a flagged line (the book's solo line 58%+ of its combined),
  (b) with the model's own chance 55%+, (c) on a player expected under 95% of the snaps, (d) with the model's number
  half a tackle or more under the line. Hit rate by score, 2024 / 2025 / 2026 weeks 4-9 / live: 0 points 46 / 47 / 47
  / 49%; 1: 53 / 52 / 55 / 46%; 2: 54 / 60 / 60 / 48%; 3: 62 / 67 / 61 / 63%; 4: 68 / 67 / 79 / 59%. **Score 3 or more:
  436-248 (+12.0% a bet), 301-149 (+19.6%), 107-55 (+13.7%), 85-53 (+8.5%)**: positive in all four, against +1.5%
  live for the flag alone. The cuts are the ones already in use (58%, half a tackle) or natural (55%, 95%); the 95%
  came from the filters of 2026-12-01 on the same data, so this is not out of sample. No price or book agreement
  enters it (rule 0): the flag is the book against itself.

**What.** Nothing in the model changes; nothing is staked by the site. Week 14's Sunday Stack list (3+), from the
board of 2026-12-13 10:16 UTC, consensus solo line, best Under price, written before kickoff: score 4 Julian Love SEA
U3.5 (-178), Xavier McKinney GB U3.5 (-174); score 3 CJ Allen IND U4.5 (-118), Jihaad Campbell PHI U4.5 (-117),
Quincy Williams CLE U4.5 (-108), Nick Bolton KC U5.5 (-153), Micah McFadden NYG U4.5 (-105), Demetrius Knight Jr. CIN
U4.5 (-144), Justin Walley IND U3.5 (-166), Cooper DeJean PHI U3.5 (-174), A.J. Haulcy IND U3.5 (-135), Chamarri
Conner KC U3.5 (-180), Brandon Stephens NYJ U2.5 (-140), Brian Branch DET U3.5 (-170), Jacob Parrish TB U3.5 (-126),
Devon Witherspoon SEA U3.5 (-147), David Bailey NYJ U2.5 (-145), Abdul Carter NYG U1.5 (-183), Ji'Ayir Brown SF U3.5
(-135), Cole Bishop BUF U3.5 (-174), Sauce Gardner IND U2.5 (-110). Left out: Sam Williams CLE (a theScore line on
the wrong player, open issue 26). **Read** at the season's end, or after 100 graded from week 14: it becomes a
candidate for the validation protocol only if it pays in those live weeks too.

### 2026-12-07, evening (decision H3: a level for assists, and the engine's assists Overs are staked C picks)

**Why.** After week 13 (3-7 on Sunday) the owner asked for an edge in any market, Overs included ("I'm fine to bet
wherever you think there is an edge"), then "Build and test" for the one lead the Over tests left: the engine's
assists Overs, which paid in 2025, 2026 and live but lost in 2024, the season the assists projection ran 13% low.

**Tested the same evening (rejected register: the solo weight, Overs in every market; P3: role shift).** Role shift's
full test does not agree with the daily's flag (regulars -0.0011, t -0.6): stays out. The solo weight toward the book
would satisfy E2 on the solo market alone (live -0.0062, t -6.8) but costs A and B units in every period: kept. No
Over idea pays in every period except this one.

**What.** `config.LINED_LEVEL["kinds"] = ("combined", "assists")` (the same shrink and clip as combined);
`run.lined_level_now` returns every level and `run.set_lined_levels` puts them on the projections (`lined_level`,
`lined_level_ast`); `model.price_lines` prices an assists line with the assists level. `config.ENGINE["c_stake2"]`:
an assists Over C pick is a staked C (0.25 units). "Rules on trial" gains H3 (from week 14). The site's grade
legend, stake line and glossary say so. Evidence and revert: decision H3.

**Checked.** Smoke test (a new check: every line priced with its own market's level, solo with none; a staked C is a
combined Under at -140 or longer or an assists Over; ten conditions on trial). The real daily in a scratch copy: the
levels for week 13 are combined 1.005 and assists 1.041; Monday night's board has no assists Over pick. Browser test,
both widths. The replays rewritten (`data/replay_seasons.json`, `data/retro_five.json`): every pick at the stakes 2024
432-305 (+39.6u), 2025 401-200 (+79.1u), 2026 weeks 4-9 116-66 (+21.2u). Their assists Over C picks, priced without
the level in the past seasons (every level is 1 there): 15-22 (-3.6u at one unit) in 2024, 38-17 (+20.9u) in 2025,
31-22 (+10.8u) in 2026; with the level, as the daily now runs, 2024 is the +2.4% above. A and B differ a little from
the replays of 2026-12-05 (2024 A 16-7 now, 15-10 then): drift in the feeds, as on 2026-12-05; the rule does not
touch A or B.

### 2026-12-05, afternoon (the owner's go-ahead for this week: C-grade solo-Under sleepers come off the list; A and B unchanged)

**Why now.** The owner: "I would prefer to remove the rule freeze that is set for December 8 ... I am giving you
permission to go ahead and make the changes that you think are reasonable for our sleeper and A & B pics for this
week." The freeze itself was already lifted on 2026-11-30 (R4); what the date still held was each rule's own read.
The evidence rule stays the bar: one change, a gain in each of the three replayed seasons or the live weeks agreeing
with 2024.

**What was tested (the same day; 753 replayed A and B picks with 2024's assists lines, 53 live; the sleepers'
lists of the three replays and weeks 10 to 12).**
- *A and B:* the twelve filters of 2026-12-01 (rejected register) and four new definitions of A: A only with an
  A-grade sleeper, with an A- or B-grade sleeper (identical to today: no A has a C sleeper), with expected snaps
  under 97%, with a 70%+ model chance. None beats today's A in every period (today's A beats B in 2025 and 2026
  weeks 4-9, ties in 2024, trails live); each loses units in two replayed seasons or more. **No change to A or B.**
- *Sleepers by grade (solo Unders):* A 67/69/76/61% (+16, +18, +23, +3% a bet), B 70/67/84/50% (+22, +22, +39,
  -17%), **C 57/67/38/25% (-6, +17, -35, -57%)**. **Change: C off the list** (decision R1, amended).
- *The A-sleeper review* (due since 2026-11-27): no change (R1).

**What.** `config.SLEEPER["c_under_off"] = True`; `model.price_lines` drops a solo-Under sleeper graded C after the
pick's grade is set, so no pick or grade moves. The site's sleeper legend says so. Smoke test gains a check.

**Checked.** Smoke test (a new check: no C-grade solo-Under sleeper on the board while the switch is on); browser
test, both widths; the real daily in a scratch copy (Saturday's thin board, 48 lines, no pick or sleeper yet). The
replays rewritten under the change (`data/replay_seasons.json`, `data/retro_five.json`). The sleepers' own list, one
unit each: 2024 47-25 (+10.3u), 2025 116-54 (+32.4u), 2026 weeks 4-9 53-16 (+17.4u); the C sleepers it drops went
4-3 (-0.4u), 68-34 (+17.3u) and 4-8 (-5.5u). **No pick moved:** 2026 weeks 4-9 replayed the same afternoon with the
switch off gives the same 132 picks, grades and results; the only difference is 12 C sleepers. (Against the replays
of 2026-11-30 and 12-01 the A and B counts differ by a few, 102 to 106 A in 2025: drift in the feeds since, not this
change.) Within the same runs, the list's hit rate with the C sleepers and without: 67.9% to 69.0% in 2024 (+13.8 to
+14.2 units), 67.8% to 68.5% in 2025 (+50.0 to +32.6 units: 2025's C sleepers paid), 70.4% to 76.8% in 2026 weeks
4-9 (+11.9 to +17.4 units). The hit rate rises in all three; units rise in 2024 and 2026 and fall in 2025.
**Revert.** `c_under_off=False`.

### 2026-12-01, morning to afternoon (the December exploration: when to bet, assists 2024, 2023, alternate lines)

The plan of 2026-11-10 ("The December exploration"), run by the scheduled task on the day the credits reset.
Measures and logs; no rule changed. Credits: 19,997 at the start, **10,657 left**, 1,500 of them kept for the live
pulls to 12-10 (the key ends then: open issue 7). Fetches one at a time with the "Fetch past lines" workflow;
analyses in scratch copies (`tools/season_test.py`, single-threaded).

1. **When to bet (2025, 24 h and 6 h before each kickoff, solo and combined, weeks 4 to 18, into `data/odds_early`;
   5,690 credits).** At 24 h most tackle lines are not up yet: 115 of the replay's 552 picks had a line then, 541
   at 6 h. For the A and B picks the replay made at the close (1 h), betting the same picks 6 h earlier returned
   2.4 points a bet less (give or take 1.8; 373 picks: +24.3% against +26.7%), at 24 h 4.7 less (give or take 4.3;
   81). The Under's line was higher at the close than 6 h before on 10% of them and lower on 2%, and at the same
   line the close's price was a touch better (decimal 1.867 against 1.853). Combined-Under Cs: no difference
   (+0.4 points at 6 h). With this season's weeks 1 to 6 (16 h against 1 h, "no difference"), the answer is the
   same twice: **bet at the pre-kickoff pull; nothing is gained by betting early.** The schedule stays.
2. **Alternate lines, graded on the three replayed seasons (no credits; item 6, raised by the owner's Stake
   parlays).** Every A and B pick of the replays of 2024, 2025 and 2026 weeks 4 to 9 (753; combined-Under Cs 636)
   with its line moved 1 to 3 tackles in its favour, the engine's chance read back as a mean and moved to the new
   line (as the site's parlay form does), against the box score:

   | Tackles added | A and B: said | hit | by season (hit minus said) | C combined Unders: said | hit |
   | --- | --- | --- | --- | --- | --- |
   | 0 | 61.6% | 66.8% | +3.8, +6.0, +6.0 | 55.1% | 58.6% |
   | 1 | 77.0% | 82.1% | +6.5, +4.2, +4.2 | 68.2% | 72.2% |
   | 2 | 87.4% | 91.4% | +6.2, +2.9, +2.1 | 78.6% | 83.3% |
   | 3 | 93.6% | 96.3% | +3.7, +1.8, +3.4 | 86.3% | 91.0% |

   Each A-and-B gap is about three standard errors and positive in every season: **the engine's number is cautious
   for these Unders moved up, by 4 to 5 points at one or two tackles.** A alone: 87% hit at +1 against 79% said
   (171). Sunday all-A parlays: at +1, 10 of 12 Sundays (2024, 1.7 legs a Sunday; 8.1 expected), 5 of 13 (2025,
   6.5 legs; 3.6 expected), 3 of 6 (2026; 1.7 expected); at +2, 12 of 12, 6 of 13 and 4 of 6 (9.7, 6.5 and 3.1
   expected). A Sunday of six or seven A legs misses often even at +2 (2025: 6 of 13). The live weeks (A at +1, 37
   of 41) agree. The parlay form keeps showing the engine's number as it is and now says how it graded. No rule
   uses it; whether a Stake parlay pays still depends on Stake's price per leg.
3. **Assists, 2024 (the third season for open issue 21; weeks 4 to 18 at the close into `data/odds/2024`, 2,170
   credits).** Replayed: the engine's assists picks (a pick, or a C lean with a cautious edge at or above zero; one
   bet per player and side at the last pull) **Unders 246-289 (46.0%), -8.3% a bet on 535; Overs 13-20, -12.6% on
   33.** By the same count 2025: Unders 65-42, +19.0% on 107 (the review of 2026-11-30 counted +20.1% on 169). The
   cause is the projection's level, not the data: on 2024's 1,794 assists lines the model's mean is 1.90 against
   2.19 that happened (2025: 2.53 against 2.62), its Over chance 0.43 against the book's fair 0.50, so it backed
   Unders five times as often. League assists rose from 1.48 to 1.60 a defender-game from 2024 to 2025, and the
   2024 projection learned on 2023 alone; assists have no level for lined players (combined has one). **Under the
   evidence rule (a gain in each of three seasons) assists Unders do not qualify for promotion.** Open issue 21
   updated; the candidate it leaves is a level for lined players on assists, tested on all three seasons.
4. **Assists at the close, 2026 weeks 7 and 8 (270 credits): fetched.** The daily's scoreboard now has assists for
   every week from 4.
5. **2023 (a one-game probe, then weeks 1 to 9 at the close; 1,210 credits): combined tackles only** (DraftKings, Caesars, William Hill;
   2,387 lines, no solo market, week 1 empty). The book-share flag needs both lines, and the projection has no
   season before 2023 to replay it, so 2023 can test neither; the rest of the season was not fetched.
6. **Left:** about 9,150 credits over the 1,500 kept. Candidates, in order: 2024 at 6 h (a third season for item
   1, about 4,800), 2025 assists at 6 h. The plan says to spend what is left by 12-09; the owner decides.

### 2026-12-01, night (the parlay tracker takes any alternate line, with the model's chance at it)

**What.** "Track a parlay" builds each leg at the book's own line. The search finds any defender the model
projects this week, with or without a line on the board (lined players first); a leg starts at the board's solo
line (Stake's "Tackles" is solo), or the model's fair line when the board has none. Each leg's side, line (−
and + move it a tackle, or type it) and market can be set; it reads "board 3.5 (alternate +1)". Each leg shows
the model's chance at its line, and the parlay its chance, fair price and edge against the price typed in. A
tracked leg's line can still be corrected on the card until its game kicks off. The chance each leg and the
parlay were given is kept on the parlay (and in backup codes) so alternate lines can be graded later.

**How the chance is made.** The page's copy of `model.p_over` (binomial below Poisson spread, negative binomial
above) and `model.implied_mean`: a leg starts from the engine's own win chance at the board line, read back as a
mean with the player's spread (`phi_solo`, `phi`, `phi_ast` from the projections), and that mean is moved to the
leg's line; a player with no line starts from the model's projection ("projection only"). The page's numbers
match the Python to the fourth decimal on tonight's legs (Moehrig U4.5 solo 0.8249, Lloyd U5.5 0.7687). The legs
are taken as independent. No pick, grade, stake or rule uses these numbers; alternate lines have never been
graded (the December exploration's sample is the test), and the form says so.

**Why.** The owner: "The parlay feature needs to be able to track an alternate line." The first version only
offered lines on the board, with the line in a number box that did not read as editable. Easier site (vision 1).

**Checked.** Smoke test. Browser test, both widths (210 checks): a leg moved a tackle above the board reads as an
alternate and its Under chance rises; the parlay's chance is set against the price; a defender with no board line
becomes a leg at the model's line on the projection alone; the tracked parlay keeps the alternate line and the
chances (the parlay's the product of its legs'); a leg's line corrected on the card moves the parlay's chance.
Screenshots at a phone's width.

**Revert.** The previous commit's form (board lines only); tracked parlays keep working either way.

### 2026-12-01, evening (My board tracks tackle parlays: Stake's alternate lines)

**What.** "Track a parlay" on My board. A parlay is a list of legs (player, market, side, line), a price, a stake
and a book (Stake by default; added to the book list). The legs come from this week's A picks with 0 to 3
tackles added ("Add +1 tackle to each", then "Use this week's A picks still to play") or from any line pulled this
week, and each leg's line can be moved to the book's own. Each leg is followed live like any tackle bet (ESPN's
box score, the pace for the time left) and graded on the official box score; the parlay loses when one leg loses
and wins when every leg has won. A leg that is void or pushes drops out, and the card asks for the lower price
the book paid. The parlay is one bet in the week's list, so the totals, the "By grade" chips (a "parlays"
chip), the ledger (one row with legs won), the backup codes (a custom-looking row with the legs at index 8, so a
reader that only knows custom bets still shows it) and the sync carry it. No model, pricing, stake or data change:
nothing is pulled for a parlay and it costs no credits.

**Why.** The owner bets the A picks as parlays at Stake (ab.stake.ca), whose "Tackles" market is solo tackles
(its "Last 5" for Zyon McCollum, 7-1-1-4-2, matches his solo tackles in weeks 6 to 9 and 11) and whose solo lines
can sit a tackle above DraftKings' (McCollum 3.5 at Stake, 2.5 at DraftKings; a 9% margin on that pair). The Odds
API carries no Stake feed, so these bets were not on the site. Easier site (vision 1). For the record, what the
A picks would have done as all-A parlays with tackles added (weeks 8 and 9 from the replay under today's rules,
weeks 10 to 12 live): **+2 tackles**, every Sunday's parlay hits in all five weeks (29 of 29 Sunday legs; 38 of
39 legs on every day, the miss Joey Porter Jr. on Thanksgiving, 5 against U4.5); the model said about 90% a leg,
so all five Sundays had about a 4% chance together. **+1 tackle**, four Sundays of five (week 10 missed on Kaden
Elliss, 6 against U5.5, and Jalen Pitre, 5 against U4.5); 36 of 39 legs against about 80% said. Thirty-nine legs
cannot tell a model too cautious in its tails from five lucky weeks (by luck alone, 38 of 39 at 90% is about 1 in
12), and the alternate lines have never been graded: the December exploration's alternate-line sample is the
test. Whether a Stake parlay pays depends on Stake's price per leg; the site now keeps the owner's own record.

**Checked.** Smoke test. Browser test, both widths (200 checks): a parlay built in the form from this week's
lines with its legs, price, stake and book; in play, each leg's count and pace, behind while a leg heads past its
line; final, WON at $7.87 on $10 at -127 and moved to Settled; a stat correction turns it LOST; a backup code
carries it with its legs, price, stake, book and result; the ledger row shows the result, legs won and money.
Screenshots of the card and the form at a phone's width.

**Revert.** Remove `parlayForm` from `mineTools`; parlays already tracked stay in the ledger as bets with a result.

### 2026-11-30, morning (open issue 29 fixed: a lean or sleeper on a player who did not play is void)

**What.** `grade._did_not_play`: a lean or sleeper whose team's game is in the official box scores while the player
has no row is graded "Void" (no units, out of the W-L and out of the pending count), as a pick already is
(`grade.py`, the picks' void branch). `grade_leans` and `grade_sleepers` use it. Live stats do not count, so a
player without a row in the middle of a game is never voided early. **Why.** The standing post-mortem of week 12
found Will Anderson Jr.'s solo Under 1.5 lean (Texans, Sunday) Pending for good: he did not play. A more reliable
record (the vision): the leans' pending count never cleared. **Evidence.** A real daily in a scratch copy: Anderson's
lean is Void; the eight leans and three sleepers on Monday night's game (Panthers at Buccaneers) stay Pending. No
win or loss can move: the branch only reads rows with no box score (leans 34-35, sleepers 45-39 in that run). Smoke test gains a check (a lean whose game is in the
books and has no row is void; one whose game is to come is not). No pick, grade, stake or rule changed. Sleepers
had the same gap and are fixed with it. **Revert.** Drop the `_did_not_play` term from the two `result` lines.

### 2026-11-30, night (the owner's review after week 12: combined Unders at -140 or longer are staked C picks again)

**Why now.** The owner lifted the freeze eight days early after week 12 ("I personally think we have had enough data
after this week... make changes where necessary to have a better hit rate"; decision R4). Rule 7 still holds: one
change, with its revert condition written first.

**The evidence frame.** Every priced line of the replays of 2024 (out of sample for every pricing rule), 2025 and
2026 weeks 4 to 9, and the line log of weeks 10 to 12 live, graded on the official box scores, one bet per player,
line and side at the best price; the book's solo share per player and week from the consensus lines. A "pick" is
the engine's pick or a lean with a cautious edge at or above zero (a C lean since 2026-11-24).
- *Live, weeks 10 to 12 (results.json, as logged):* 103-83 (55.4%), +13.3 units at one a bet. A 14-7, B 21-9, C
  68-67. Flagged solo Unders 35-16 (+24.6% a bet); unflagged solo Unders 22-25. Combined Unders 15-7 as picks
  (weeks 10-11), 4-5 as leans (week 12). Assists Unders 12-12 as picks, 12-6 as leans. Overs 19-23. Locks 6-1.
  Solo-Under sleepers A 14-9, B 6-4, C 1-3; combined-Over sleepers 21-21 (off since 11-24).
- *A and B, every period:* 64.3% / 68.4% / 69.5% / 70.0% (+19.0 / +26.3 / +24.3 / +25.6% a bet). The rule is stable.
- *What hit rate can still be bought:* nothing tested raises A and B's hit rate in every period (rejected register:
  the review's candidates b to h). The one gain that holds everywhere is a return, not a hit rate: combined Unders.

**What.** `config.ENGINE["c_stake"]`: a C pick that is a combined Under priced -140 or longer stays a staked C (0.25
units); every other C is still a lean. `model.price_lines` applies it before the lean rule; the lean's card says
so. `config.PARLAYS_ON = False` keeps the parlay off (the owner took it off the Plays tab on 2026-11-26; it is not
part of this change), `grade.build_parlays` honours it. "Rules on trial" gains H2 (read from week 13). The site:
the grade legend, the stake line and the glossary say which C is staked, and the Plays week bar shows a C chip when
the week has C picks.

**Evidence (decision H2).** Combined Unders at -140 or longer: +14.6% a bet (410; 2024), +23.5% (174; 2025), +29.6%
(29; 2026 weeks 4-9), +7.9% (26; live). Shorter than -140: -15.9%, +4.8%, -66.6%, -18.8%. At the stakes, added to A
and B: +42.7 / +73.7 / +18.4 / +7.6 units against +27.7 / +63.5 / +16.2 / +7.1, for a staked hit rate 3 to 5 points
lower (a C is a smaller, less likely bet, not a worse one). Re-priced on week 12's stored board, the rule makes 9
combined-Under C picks (2.25 units) beside 5 A and 14 B.

**Checked.** Smoke test (a staked C is only ever a combined Under at -140 or longer and every other C a lean; the
synthetic board has 25 of them; no parlay while they are on; nine conditions on trial). Browser test, both widths.
The real daily in a scratch copy. The replays of 2026 weeks 4 to 9 (`data/retro_five.json`) and of the three
seasons (`data/replay_seasons.json`) are rerun under the new rule and follow in their own commit. Also fixed in the
smoke test: its record only had picks when the ticker happened to run the daily (pitfall added).

**The replays under the rule (second commit, same night).** `tools/season_test.py` for each season and
`tools/replay_five.py` for 2026 weeks 4 to 9, in scratch copies. Every pick at the stakes: 2024 424-281 (60%),
+43.4 units on 258 staked; 2025 363-189 (66%), +72.0 on 284; 2026 weeks 4-9 89-43 (67%), +20.1 on 80. The new C
picks alone: 245-183 (57%, +13% a bet, +13.6u on 107), 106-68 (61%, +20%, +8.7u on 44), 22-12 (65%, +30%, +2.5u on
8), each added to A and B, which the rule does not touch: 2026 weeks 4-9 replayed again with `c_stake=None` gives the
same A and B cells (35-9 and 32-22; one lock priced 0.01u apart) and +17.5u on 71 in all. The stored replays of
2026-11-24 differ a little in A and B (2024 A 12-5 then, 16-9 now; 2025 B 176-89, 182-94; 2026 B 32-20, 32-22):
that is drift from the code and feeds since that night, not this rule. A profit at the stakes in 13 of 15, 14 of
15 and 5 of 6 weeks. The hit rate of all staked picks falls 3 to 5 points in every period, as written above: the
owner reads the Track record's hit rate with that in mind.

Also in that commit: `config.FROZEN_UNTIL` is 2026-11-30, the day the owner lifted the freeze (R4), not 2026-12-08,
so the site no longer says nothing changes before 12-08. The Plays tab's stake note and "Rules on trial" read
"were frozen until 2026-11-30, when the owner reviewed them" once the date has passed. Two comments in
`config.ENGINE` that had drifted to the end of the block (on `misfit_model` and `rho`) are back beside their
settings. No number changed. Note for the runner: three replays at once on four cores starved each other
for two hours (each process takes every core for its arithmetic); with `OMP_NUM_THREADS=1` the three ran together in
17 minutes (pitfall added).

**Revert.** `c_stake=None` in `config.ENGINE`. Automatically raised in "Rules on trial" if the combined Under C picks
hit under 54.5% over their first 40 graded from week 13.

### 2026-11-26, afternoon (Track record: "Every pick, game by game" folds into a dropdown)

At the owner's request, to cut scrolling: the section is one line until opened (the week, its counts of picks, C
leans and sleepers, and the picks' record), remembers being open, and the "This week" jump opens it. Changing the
week keeps it open. Site only; smoke and browser tests pass.

### 2026-11-26, morning (the Plays tab tidied: this week's record on top, no A-pick parlay, locks one line each)

The owner found the Plays tab cluttered. Changes, site only: (1) the season records strip (locks, every play, grades,
sides, parlays, sleepers, the replay line) is replaced by this week's running record of the picks (A and B, each bet
once, units at the stakes, pending) with a button to the Track record tab, where the season's record lives; the
Sleepers bar and box drop their season record too. (2) The "Every A pick at DraftKings" parlay box is gone (the slip
can be built on DraftKings itself), and so is the "Parlay · none open yet" box (no parlay is built while combined
picks are leans). (3) The locks are one line each, like the grade groups below (a tap opens the card; "Show full
cards" brings the cards back). (4) The filters fold into a "Filters" bar, closed on a phone and open on a computer,
with a count of those set. (5) "How to read this board" is the legend's whole title; the pick count is one short
line. Also: the deliberate break "a stale grade on My board" pointed at a line changed on 2026-11-16; it is pointed
at the current one and caught again. Smoke and browser tests pass. Revert: restore the two removed functions
(`recordsBar`, `aGradeSlip`) from git.

### 2026-11-25, 10 pm (Track record: every pick of a week, game by game; the C leans are logged and graded)

**What.** The owner could not see what the model had backed on Wednesday's game beyond what he bet. The Track record
tab now opens with "Every pick, game by game": for a chosen week (this week by default), each game in kickoff order
with every line the model backed: the staked picks (A and B; C before 2026-11-24), the C picks shown as leans since
2026-11-24, and the sleepers, one row per player, market and side (a pick that is also a sleeper carries both
badges), with price and book, when it was first logged, the box-score number, the result, the units, and a tick
when it is on his board. A pick logged at one pull stays even if the line moved and it stopped being a pick later
(Josh Wallace, an A at Under 3.5 at 9 am, a lean at 2.5 by kickoff). Totals for the week: picks at their stakes, C
leans and sleepers at 1 unit each.

The C leans were not kept anywhere a page could read (the line log keeps the engine's last read of each line, with no
game). `grade.log_leans` now records them at every pull like the sleepers (`data/leans.csv`: following the board
until kickoff, then frozen), `grade.grade_leans` settles them on the box score at 1 unit, with a record by kind
(side x market) for the 2026-12-08 review, and `results.json` carries them (`leans`, `summary.leans`). This week's
leans so far were rebuilt once from the line log (C lean: tier "lean" with a cautious edge at or above the pick bar)
and the game from the schedule; 26 rows.

**Checked.** Smoke test (leans logged once per player, market and side; one graded on a box score at 1 unit; the
results file carries them). Browser test, both widths (the section opens the tab, has rows and games and the C
leans, the week can be changed, it fits a phone). A real daily in a scratch copy with this week's data. Site and
record only; no pick, grade or stake changed.

**Revert.** Drop the section and the `log_leans` calls; `data/leans.csv` is read by nothing else.

### 2026-11-24, afternoon (three conditions met and applied: C picks become leans, unflagged solo Unders off, combined-Over sleepers off)

**What.** At the owner's go-ahead, after the standing post-mortem reported them met. (1) H1 C: a pick that would be
a C is shown as a lean and not staked (`config.ENGINE["c_as_lean"]`); its card says why. Only A and B picks, the
solo Unders on a flagged line, are staked. (2) H1, solo Unders on an unflagged line: every one is a C, so (1) takes
them. (3) R1: the combined-Over sleepers are no longer named (`config.SLEEPER["comb_over_off"]`); the solo-Under
sleepers stay. Consequences: every combined pick is a C, so there is no parlay (they were built from combined
picks); combined Unders, 15-7 since the engine, go with the C. Also fixed: open issue 28 (the first N of a
condition were cut inside a tied kickoff in any order): `watch` sorts stably on kickoff, player, market, side and
line; H1 C reads 45-55 over its first 100. A condition applied shows "applied 2026-11-24" in the weekly log.

**Evidence, live (since the engine, 2026 weeks 10 and 11).** C picks 45-55 over their first 100 (45%, likely range
32% to 59%; break-even 52.4%). Unflagged solo Unders 17-23 over their first 40. Combined-Over sleepers 21-19 over
their first 40, under their 55% bar. A 8-5, B 15-5 (running).

**Evidence, replayed under the new rules** (`tools/replay_five.py` weeks 4 to 9 of 2026, `tools/season_test.py` for
2024, 2025 and 2026 weeks 4 to 9; `data/retro_five.json` and `data/replay_seasons.json` rewritten), against the
rules before:

| Season | Before: every pick, at its stakes | Now: A and B only |
| --- | --- | --- |
| 2024 (no rule was chosen on it) | 908 bets 537-371, +49.0 on 305.2 (+16.1%) | 279 bets 182-97 (65%), +31.5 on 148.0 (+21.3%), 12 of 15 weeks up |
| 2025 | 1,134 bets 721-413, +105.3 on 426.2 (+24.7%) | 369 bets 253-116 (69%), +65.6 on 236.5 (+27.7%), 12 of 15 weeks up |
| 2026 weeks 4 to 9 | 372 bets 216-156, +25.4 on 135.0 (+18.8%) | 96 bets 67-29 (70%), +18.5 on 70.0 (+26.4%), 5 of 6 weeks up |

**What it costs, plainly.** The return per unit staked rises in every season; the profit falls by about a third,
because in the replays the C picks made money: 2024 355-274 (+17.7 at their stakes), 2025 468-297 (+41.7), 2026
153-131 (+6.5). Most of it was combined Unders (2024 254-190, 2025 124-69, 2026 22-16) and, in 2025, assists. Live,
C has lost (45-55) while combined Unders inside it went 15-7. The rule was written before week 10 and its count is
in, so it is applied as written; the replays are mostly in-sample for 2025 and 2026, and the market ran Under in both
live weeks (the board, no model: the Over won five to six points less often than the book's fair chance).

**Revert / next.** `c_as_lean=False` restores C; `comb_over_off=False` the combined-Over sleepers. At the 2026-12-08
review, re-read the C leans on the line log by kind: a kind that clears 52.4% over 40 more (combined Unders first,
the only one strong both live and in the 2024 replay) can come back as its own grade with its own condition.

**Checked.** Smoke test (picks are A or B with a stake, leans unstaked, no parlay while combined picks are leans, no
combined-Over sleeper). Browser test. A real daily in a scratch copy: clean; the conditions table reads H1 C 45-55
"applied 2026-11-24", unflagged solo Unders 17-23 "applied 2026-11-24".

### 2026-11-24, 10:30 am (pulls for Thanksgiving week: a game on a Wednesday or a Friday gets its morning looks)

**What.** Week 12 has a Wednesday game (Packers at Rams, 7 pm), three on Thanksgiving Thursday (noon, 3:30 pm,
7:20 pm) and one on Friday (Broncos at Steelers, 2 pm), all Edmonton time. The fixed slots know Thursday, Saturday
night, Sunday and Monday only (`run.PULL_SLOTS`), so the Wednesday game had a single pull an hour before kickoff and
nothing looked at the Thanksgiving lines before Thursday 9 am. `run.slots_on(day, games)` now adds a 9 am and a 1 pm
look (`GAME_DAY_LOOKS`, covering that day and the next) on any game day other than Thursday, Sunday and Monday,
each kept only if it comes before the day's first pre-kickoff pull. Every caller (the ticker's plan, the schedule
shown on the site, the next pull, the credit budget) passes the games.

**The week's pulls, Edmonton time.** Wednesday 9 am and 1 pm (Wednesday's and Thursday's games), 6 pm (an hour
before the Wednesday game). Thursday 9 am and 1 pm (Thursday's and Friday's games), 11 am, 2:30 pm and 6:20 pm (an
hour before each kickoff). Friday 9 am (Friday's and Saturday's), 1 pm (an hour before kickoff). Then the usual
Saturday 8 pm, Sunday 10 am and the Sunday and Monday pre-kickoff pulls. The same rule covers the Saturday and
Christmas games later in the season.

**Why.** The owner asked for proper pulls on the holiday days; the vision's "timelier updates". Cost: about 3
credits a game a pull, some 40 credits for the week's added looks; 1,500-odd are left until the 2026-12-01 reset.

**Evidence.** The schedule and the plan of each run printed for the week against `data/cache/games.json` (as
above), the kickoffs checked against ESPN's scoreboard. Smoke test: a Wednesday and a Friday with games get their
looks, covering that day and the next; a week later, with no game, none; Thursday's slots unchanged.

**Revert.** Empty `GAME_DAY_LOOKS`.

### 2026-11-24, morning (the home tiles get shield badges)

The owner found "NFL" and "NHL" hard to tell apart at a glance (one letter differs). Each tile now carries a shield
badge above its label: navy and red with a football for NFL, ice blue and charcoal with crossed sticks and a puck for
NHL, and the tiles' top edges take the same colours. The badges are our own drawings, inline SVG: the leagues'
shields are trademarks and the repo and site are public. Badges aligned to the top of each tile. Browser test: both
badges drawn at 60 px or wider at both widths; the home screen fits a phone. Site only.

### 2026-11-23, 6 pm (a home screen with NFL and NHL tiles; an NHL hits bet tracker)

The owner wants the model to branch into NHL hits; analytical data comes later. For now: a home screen with two
tiles, and under NHL a way to track his hit bets (he bets them at Stake), followed live.

**What.** `docs/index.html` opens on a home screen with an NFL tile (the tackle board, unchanged behind it) and an NHL
tile. The NFL data keeps loading behind the tiles, so choosing NFL is no slower. Once NFL is chosen the screen stays
away for that tab (a reload keeps the board); "← NFL / NHL" under the title brings it back; a transfer link opens the
board directly. `docs/nhl.html` is a new page: add a hit bet (game from that day's schedule, player, Over/Under, line,
odds, stake, book, Stake by default), Active and Settled lists, totals (active stakes and payout, settled record and
profit), and each bet followed from ESPN's live NHL box score every minute while its game is on: hits so far, period
and clock, time on ice, and where he is heading (his hits plus, for the time left, a rate that counts one game at the
line as a prior, so one early hit does not project to six). Settled when the game is final: Win, Loss or Push on the
box-score hits; Void when he is not in the box score (did not dress). A result can be set by hand, since the book
settles on the official NHL count. Bets live in this browser (`nhl-bets-v1`); a link `nhl.html#add=...` adds bets,
used to put the owner's five Stake bets of 2026-11-23 on his devices (the bets are in the link, not in the repo).

**Why ESPN and not NHL.com.** NHL.com's API (api-web.nhle.com) answers without a CORS header, so a page cannot read
it; ESPN's NHL scoreboard and summary do, and carry hits and time on ice per skater (checked on a final of
2026-11-22). The five players of the night are named exactly as on ESPN's rosters.

**Not done, on purpose.** No model, no lines, no sync across devices for NHL bets, no NHL record on the Track record
tab. Nothing in the NFL model or the pipeline changed.

**Checked.** Browser test, both widths: the home screen and its tiles, a reload keeping the board; the NHL tile
opening the page; a bet added through the form and followed in a simulated second period (1 hit halfway through an
Over 1.5: heading for 1.8, on track, $20 at -208 paying $29.62); bets added by a link settling on a final (4 hits over
2.5 a win, 2 a loss, a player not in the box score void), the same link twice adding nothing, the settled record
and profit by hand (1-1, -$10.57), a result by hand. Smoke test. The Test workflow now also runs on a change to
`docs/nhl.html`. Not seen: a real game; tonight's are the first.

**Revert.** Delete `docs/nhl.html` and the home screen block in `docs/index.html`; nothing else depends on them.

### 2026-11-19, 7:45 pm (the transfer link carries each open bet's projection, for the owner's IPTV player and TV app)

The owner, during Thursday's game: the BETS ticker in his IPTV player said the day was heading for +$1.64 while My
board said about +$22. The player had paced each bet the old straight-line way (Jake Hansen U7.5 with one tackle
early in the first quarter "on pace for 9.9", a $10 loss), the very method the pace entry of 2026-11-08 replaced.
The player and his TV app now use projectedFinal's formula, but its prior is the model's projection, which the
short form of the transfer link leaves out ("nothing the site can rebuild"), so they fell back on the line, and
near the line that still flips a bet (Hansen heads for 7.8 on the line, 7.5 on the projection).

**What.** The short form gets a 20th field (index 19): an open bet's projection, rounded to a tenth (the bet's own
`proj`, else this week's line projection, as projectedFinal finds it). Settled bets carry none. Restoring a link
ignores the field: the site keeps rebuilding its own from the week's data, so nothing on My board changes. A link
made before this has no field and readers fall back on the line, as before. Site only; no model, pricing or stake
change.

**Why.** Easier site (vision 1): a bet followed elsewhere reads the same as on My board.

**Checked.** Smoke test and browser test pass, both widths. Older readers ignore extra fields.

**Revert.** Drop the field if a link grows past what a QR code or a message can carry.

### 2026-11-16, 4:15 pm (a defect: "+ My board" on a sleeper added the other side of the line; both grade boxes shown)

The owner, on his board before Monday's game: Daiyan Henley showed a grey C and no purple A, and Roquan Smith
showed no box at all, "but he's a purple sleeper".

**Henley** is a C pick and an A sleeper on the same bet (solo Under 3.5). The box showed the pick's grade alone.
A bet that is both now shows both: the pick's grade, then the sleeper's in purple (stacked in the one-line view on
a phone).

**Smith is a defect, and an old one.** The sleeper is Roquan Smith **Over** 7.5 combined at theScore Bet (-150; the
model has 8.2). The board holds **Under** 7.5 at +115. The "+ My board" button on a sleeper's row passed the row as
it stands, and a row's `side` and `pick` are the pricing engine's side of that line, not the sleeper's; where the
two differ the button put the engine's side on the board, at that side's price. It has done so since sleepers got
the button. A sleeper that is also the engine's side (Henley) was added correctly; a sleeper against the engine's
lean was added backwards. The site's own sleeper record is not touched by this (it is graded by the pipeline from
`data/sleepers.csv`); what is wrong is any such bet on a device's board and ledger, which then tracked, settled and
paid the wrong side. The button now adds the sleeper's side, with no pick grade unless the engine picks that side
too. Bets already stored are not changed: the page cannot know which side was really bet (a bet can also be added
from the line picker on either side), so the owner checks his slip and re-adds.

**Checked.** Browser test, both widths: a row with the sleeper on the Over and the engine's side on the Under goes
on the board as the Over at the Over's price with the sleeper's grade; a pick that is also a sleeper shows C and a
purple A in the card and in the one-line view. Two more deliberate breaks. Site only.

**Revert.** None wanted for the button. The second box: show the sleeper's grade only when there is no pick grade.

### 2026-11-16, 3:40 pm (My board: the book each bet is at; a sleeper's grade in a purple box)

Two requests from the owner, on a screenshot of the one-line view.

**The book.** Every bet on My board carries a small pill with its book (the full name on a computer, a short code
such as DK or FD in the one-line view on a phone). It opens the list of books; choosing one records where the bet
was placed (`placed` on the bet; the line's own book and the bet's key do not change, so the grade still follows
the board). Under "By grade" a "By book" row counts the bets at each book with the stakes still open there; a tap
shows that book's bets only. A custom bet can be given a book too. The choice syncs like a stake, shows in the
ledger and travels in a backup code. The price is not changed by the choice: a bet moved to another book keeps the
price it was added at.

**Sleepers.** A bet taken from the sleepers' list is not a pick of the pricing engine, so it showed no grade box at
all. It now shows the sleeper's own grade (A, B or C) in a purple box, in the card, the one-line view, the "By
grade" chips and the ledger. The sleeper grade is stored on the bet when it is added (`sg`) and, like the pick's
grade, is read off the board until kickoff; a bet added before today picks it up from the board while its line is
still up, and a settled one from the graded sleepers. A bet that is both a pick and a sleeper keeps its pick grade.
The sleepers' own lists (Plays, Track record) use the same purple, so a green A always means a pick's grade and a
purple A a sleeper's. Purple is not a stake: the grade ladder is for picks, and a sleeper's units are the owner's.

**Checked.** Browser test, both widths: a book chosen on a card, counted, filtering the board and restored from a
backup code; the pill in the one-line view not opening the card; a sleeper's purple box by its computed colour, on
a new bet and on an older one, following the board. Two more deliberate breaks. Site only.

**Revert.** Site only; `placed` and `sg` on stored bets are ignored by an older page.

### 2026-11-16, 3 pm (the stake caps removed, at the owner's instruction)

**What.** `config.STAKE`: `game_cap`, `kind_cap` and `slate_cap` are None, and `grade.size_stakes` skips a cap that
is None. The stake on a pick is its grade's units (A 1, B 0.5, C 0.25) and nothing else. The site's legend and
glossary say so. Decision S3 is rewritten; open issue 27 is closed by it.

**Why.** The owner: "remove the daily cap of units. I don't want to ever miss a good pick because of caps." A cap
never removed a pick, but it cut the stake of every pick in a busy game or day, the A picks with the rest. The
frozen rules are his to lift, and he lifted this one; nothing else in ENGINE, STAKE, FACTORS or GBM moved. The
per-game cap went with the two daily ones: it was the cap that had cut A picks (week 10, Vikings at Packers), and
leaving it would have kept the thing he asked to be rid of.

**Evidence.** The caps were nearly idle. Over 36 replayed weeks (2024 weeks 4 to 18, 2025 weeks 4 to 18, 2026 weeks
4 to 9) one game was held: 2025 week 7, Raiders at Chiefs, 14 picks, 6.25 units to 5. `data/replay_seasons.json`
restated for 2025 from the same replayed picks at the bare ladder (the picks, records and flat units are
identical, as they must be): 426.25 staked for +105.30 against 425.0 for +105.53; three seasons +179.8 on 866.5
(20.7%) against +180.0 on 865.25 (20.8%). `data/retro_five.json` is unchanged (no stake in its six weeks was
trimmed). Week 10 live: 20 of 137 logged rows had been trimmed, 0.8 units of 50; they stay as recorded. This is not
evidence that no cap is safer; it is evidence that the caps as set cost and saved almost nothing on the record. The
day they were built for is one the record does not hold yet: week 10's Sunday carried 31.3 units as bet (the caps
held board by board, not over the day) in a week that came out +3.45 at the stakes. A Sunday like it that goes the
other way now loses in full.
Smoke test: the stake check now asserts the ladder with no cap, and that a cap given a number is still applied.
A real daily in a scratch copy: clean; week 10's board (Monday's game, 36 priced lines, 7 picks: 2 B and 5 C) carries
each pick at its grade's units, the site's meta shows the three caps as none, and the record since the engine is
unchanged (50-43, +3.45 at the stakes on 33.6).

**Revert.** Give a cap its number back in `config.STAKE` (5, 20, 25 were the old ones). Raised with the owner, not
done without him, if one slate day loses more than 15 units.

### 2026-11-16, 2:45 pm (the site opens on My board, fast; a Ledger tab and a Sync tab; My board trimmed for a phone)

Seven requests from the owner, one of them a complaint: on his phone the page sat blank for 5 to 10 seconds.

**Why it was slow, measured.** (1) The nine sealed data files were 7.6 MB and were downloaded in full on every
visit (`cache: "no-store"`). Encrypted bytes do not compress, and they were sealed as plain JSON. (2) Each file
asked for the plain copy first, which is never there on the sealed site: nine wasted round trips before the real
ones. (3) The key from the password takes 200,000 rounds; the cache of derived keys stored the key after the wait,
so nine files asking at once each worked it out, for each of three password entries: up to 27 derivations where 2
were needed (an entry that is tried last costs three per sealing run). (4) Nothing was drawn until all nine files were in and
every tab had been built, the 400 KB Patch log and the Projections table included. (5) The font stylesheet blocked
the first paint.

**What changed.** `pipeline/seal.py` gzips a file before encrypting it (`z: 1` in the envelope; the page inflates
it with DecompressionStream; files sealed the old way still open, so the page and the next pipeline run can land
in either order). The page asks for the sealed copy first, lets the browser keep a copy and ask only whether it
changed (`no-cache`), keeps the promise of a key so it is derived once, tries the entry that opened last time first,
draws My board as soon as the three small files are in (meta, the board, the parlays) and loads the other six
behind it, and builds a tab the first time it is opened. A line says "Opening the board…" in place of a blank
page. On the smoke test's site, sealed with three passwords and opened on a simulated phone (4x slower processor,
12 Mbit/s, 70 ms latency): 3.6 seconds to the first board before, 1.0 after; 3.1 MB of sealed data before, 0.42 MB
after. The real files are about two and a half times that size, so expect the same ratio, not the same seconds. A browser older
than Safari 16.4 cannot inflate the files and is told so.

**The tabs.** In the owner's order: My board, Plays, Track record, Model check, Assists, Glossary, Patch log,
Ledger, Sync; Projections, which his list left out, is kept at the end rather than dropped. The page always opens
on My board, whatever tab the address names. The bar wraps (two rows of five on a phone) and never slides. The
season ledger has its own tab; the sync and the backups have theirs, with a dot on the Sync button for the state
(green in step, amber syncing, red not synced).

**My board.** A custom bet moves to the Settled group once it has a result; an open one waits under "Custom bets".
"Where today is heading" shows only while a bet of today's is open (in play, or waiting for a kickoff later today)
and counts the bets of games that kick off today only: yesterday's result stays in the week's panels and is not
carried into a new day. The three panels are one row each on a phone (title, lead number, one line) and open on a
tap, 137 px tall together where they took more than a screen; a little smaller on a computer. "Money" is now
named for the week ("Week 10") and shows the top line (every pending bet hits) and the bottom line (every pending
bet loses) side by side. Every number of the old panels is still there.

**Checked.** The browser test: the page opens on My board from a link to another tab; the tabs are in order and
none is off the screen; the banner by hand on today's bets with a win from yesterday on the board; the week's two
lines by hand; a custom bet moving to Settled; the banner gone when nothing is open; the ledger and the sync on
their tabs; and a new part that seals the site with three passwords and opens it through the gate (a wrong
password, the right one, three derivations on the first visit and one on the next). Four more deliberate breaks in
`tests/browser_breaks.py`. Not seen: the owner's own phone, and GitHub's servers answering "not changed".

**Revert.** Site and sealing only. The old page opens the new files' format only if `z` is honoured, so revert
`pipeline/seal.py` before `docs/index.html`, never the page alone.

### 2026-11-16, 1:30 pm (sync: "cannot reach the repo" now says why)

The owner's first real connection answered "That token cannot reach the repo" (he then fixed it himself). GitHub
gives the same "not found" for a repo that does not exist and for one the token may not see, and the message left
him to guess. On that answer the page now asks GitHub which repos the token can write to and says which case it is:
the right name when only the owner or the spelling is off; the private repos the token can reach when the one typed
is not among them; or that the token sees no private repo at all (left on "Public repositories"), with where to
edit its Repository access. If that second question fails it falls back to a plain message. Checked in the browser
test against the simulated GitHub (three more checks); not seen against the real one. Site only; both tests pass.

### 2026-11-16, 1 pm (sync: the setup steps written for anyone, not only the owner)

The owner no longer has the lifting token and wants to send the setup to someone else. The box's steps named the
lifting app, which means nothing to another visitor. They now stand alone: a private repo at github.com/new (with
a README, so the repo is not empty), a fine-grained token for that repo with Contents read and write, the repo and
token pasted here, the same step on each other device; the two GitHub pages are links. The one-tap lifting button
still shows only in a browser that holds that connection. Each visitor syncs to a repo of their own: nothing is
shared between visitors. Site only; smoke test and browser test pass.

### 2026-11-16, 12:30 pm (the scoreboard leaves out the lines the pricing guard bars: open issue 26)

A defect in a measurement, found by the standing post-mortem and fixed at the owner's word. No pick, grade or stake
changes. One number the model reads moves in the fourth decimal (the level, below).

- **The defect.** theScore Bet posts "Sam Williams" lines (7.5 combined, 3.5 solo) that belong to another player
  than the rotational lineman the model knows (2.4 combined). The pricing guard has barred them as picks since
  2026-11-09 (one book posts the line and the model's own chance is 93% or more either way: `misfit`), but
  `evaluate.closing_frame` still scored them against the lineman's box score. The model looked right about the
  Under for the wrong reason, and the engine's margin over the book was credited with it.
- **The fix.** `closing_frame` applies the guard's own test (the model's chance at the line from the logged number
  and spread, the books posting that player and market at the close) and leaves those lines out;
  `keep_misfit=True` keeps them for comparison. The frame feeds the scoreboard and the level for lined players, so
  both are clean of them.
- **What moved** (real data, scratch copy; 13 lines left out, weeks 3 to 6 and 8 to 10, every one a "Sam Williams"):
  - Engine against the book, all weeks: +0.0072 on 2,922 lines became **+0.0058 on 2,909** (t +2.4, 9 weeks).
  - Since week 10 (the live read, decision E2): +0.0012 on 355 became **-0.0020 on 353**.
  - The replays' published figure (`data/replay_seasons.json`, recomputed from the stored replay lines): 2026 weeks
    2 to 9, +0.0081 on 2,560 became **+0.0068 on 2,556** (t +2.7, 7 of 8 weeks); 2024, +0.0051 to +0.0052 (two
    lines; 11 of 17 weeks better, was 12); 2025 unchanged (no such line). The records by grade are not touched.
  - The level for lined players (combined): week 10, 1.0083 became 1.0088; week 11, 1.0063 became 1.0071. That is
    0.005 of a tackle on a six-tackle projection. It is a projection input, moved by removing rows that were never
    this model's players; too small to change a pick, and logged here because the freeze asks for it.
- **Evidence.** Smoke test (a check added: lines one book posts beyond the model's doubt are left out, and stay when
  a second book posts them); a real daily in a scratch copy (713 projections, level 1.0088, +0.0058 on 2,909 lines);
  the Test workflow read after the push.
- **Reading it.** The honest margin is smaller than the one published on 2026-11-10 and its sign since week 10 is
  the standing post-mortem's first figure, not its second. Nothing is decided on it before week 13.
- **Revert if** a real player's only line is being dropped (a book alone on a line, the model 93% sure): raise
  `ENGINE["misfit_model"]`, which moves the guard and the scoreboard together.

### 2026-11-16, 11:40 am (My board syncs across devices through a private GitHub repo, as the owner's lifting app does)

The owner asked for My board on the phone and the computer without sending links back and forth, the way his
lifting app does it with a GitHub token. Site only; no rule changed, no credit spent, nothing of the owner's bets is
written to this (public) repository.

- **What.** "Sync across devices" on My board. The ledger is one file, `slammer-board.json`, in a private repo of the
  owner's, read and written from the browser with a fine-grained token (Contents, read and write, that repo only).
  It is the lifting app's mechanism (`EvanDAmours/Lifting`, read for this), so the same repo and token work: the
  file has its own name. Where this browser already holds the lifting app's connection (both apps are served from
  the same site, so they share its storage), one button uses it. A public repo is refused.
- **How it merges.** Each device keeps its own copy; a sync reads the file, merges, and writes only if something
  differs. Bets match by key; the later change wins (a time is put on a bet when it is added, its stake changes, it
  is cleared or brought back, a custom bet is settled); a removal is a tombstone, so it carries across and a bet
  added again later comes back; a tackle bet's result is the best either device has (official, then live, the
  earlier of two alike); a deleted week is deleted everywhere. The clock on a bet past its line stays on its device.
  A bet's grade is left out until kickoff, because each device reads it off its own board until then. The merge
  gives the same board whichever device runs it, so two devices cannot overwrite each other in turns.
- **When.** After every change (a second and a half later), when the site opens, and when the page comes back to
  the front. A save that collides with another device's is read again and merged, up to four times.
- **The token.** Stored in this browser only, sent only to api.github.com, in no backup file, code or link.
  Disconnecting forgets it and keeps the board. For the owner to know: browser storage is shared by every page
  under evandamours.github.io, so any of his projects served there (forks of other people's code among them) could
  read a token kept this way, by either app. The token reaches one private repo and nothing else, which is the
  right limit to keep.
- **Evidence.** `tests/browser_test.py` now runs two devices against a simulated GitHub (18 more checks): a public
  repo refused, a bad token named, the form connecting, a second device receiving the board with nothing written
  back, a stake change, a removal and a settled custom bet crossing, four further syncs writing nothing, changes
  made apart both kept, a colliding save retried, a week deleted on both, a removed pick added again, the lifting
  connection in one tap, disconnecting; and the merge checked for giving the same answer either way round. Smoke
  test and browser test pass; the Test workflow read after the push. Not tested against the real GitHub from here:
  the first real connection is the owner's.
- **Revert if** unwanted: remove `syncBox()` from `mineTools`; boards stay where they are, the file stays in the repo.

### 2026-11-16, 10:30 am (a browser test in the Test workflow; three phone defects it found on its first run)

The post-mortem of week 10 named the cause of five site defects in one weekend: the smoke test reads the page's
text, never its rendering. The owner asked for the test that does. No rule, grade or stake is touched.

- **What.** `tests/browser_test.py` opens the synthetic site the smoke test writes (`SMOKE_SITE_OUT`) in Chromium
  at 390 px and 1,200 px. It visits every tab, then opens every dropdown, and fails on a script error, a page wider
  than the screen, garbled text ("[object", "undefined", "NaN"; the Patch log is exempt, it quotes the log), or
  text squeezed to about a word a line (counted on the words themselves). It then drives what has broken before:
  a pick opened from the one-line list and its "Why" table, the full-card view, the kickoff slots in Edmonton
  time, the live card with a result in it, the calculator's two stake choices, "Then and now", "+ My board", a
  stale grade, a custom bet through the form, a simulated third quarter (confirming, LOST, WON, behind, a stat
  correction; both money figures summed by hand), the season record's size, a week of the ledger, a backup code.
  88 checks. The Test workflow runs it after the smoke test (Playwright is pinned in
  `tests/requirements-browser.txt`, kept out of `requirements.txt` so the pipeline's jobs do not install it).
- **Does it catch what it is for?** `tests/browser_breaks.py` puts back seven defects that reached the owner, one
  at a time, in a copy of the page: the "[object HTMLElement]" card, the pick squeezed into the grade column, the
  season record stacked small, the noon games under "Afternoon", the stale grade, the mangled "Why" table, the
  Patch log wider than a phone. The browser test fails on all seven.
- **Three defects it found on its first run, fixed here** (all on a phone):
  1. The "Why" table inside a pick opened from the one-line list was mangled: the list's phone styles (a grid of
     30 px columns, block cells) reached every table nested in an opened card. The list's styles now apply to its
     own rows and cells only (`table.mine-compact > tbody > tr > td`), on My board's list too.
  2. The "Why" table's label column ran a word a line at 80 px. On a phone each row is now the label and its
     number on one line with "where it comes from" under them.
  3. The Patch log ran 23 px past the screen with a dropdown open (a long file name in code type does not wrap)
     and its tables squeezed their columns. Code wraps anywhere; a table keeps 560 px and scrolls sideways.
- **Evidence.** Smoke test and browser test both pass (the smoke test's library check reads the browser test's
  pin from its own file); the seven breaks are caught; the Test workflow on GitHub read after the push.
- **Standing rule** (CLAUDE.md rule 5, protocol step 1): a change to the page needs the browser test to pass, and
  its result is read before the commit.
- **Revert if** the browser step makes the Test workflow unreliable (a browser that will not install): drop the
  step from `.github/workflows/test.yml` and run the test by hand.

### 2026-11-16, 11 am (Plays tab: a card opened from the one-line list was squeezed into the grade column)

On a phone, tapping a pick in the one-line Plays list opened its full card one word to a line: the style that keeps
the grade column 48 px wide also applied to the opened card's cell, the first cell of its row. The opened card's
cell now takes the full width and wraps normally. Checked in a browser: the card is 326 px wide on a 390 px screen
(916 px on a computer), no overflow, no script error. Site only; smoke test passes.

### 2026-11-16, morning (the season ledger: each week opens to what was wagered and what was won)

The owner wanted more than the week's net when opening a week of the ledger. Site only; no rule changed.

- **What.** Each week's fold opens with a "Wagered and won" panel: the net and the return on stakes (large), the
  amount wagered on settled bets, the amount paid back (stakes returned plus winnings), what the winning bets made
  (with the best of them), what the losing bets cost (with the biggest), the stake still pending and what it would
  win, and the pushes. A voided bet is refunded, so it counts as neither wagered nor won. Custom bets count.
- **Evidence.** On a seeded week 9 with a custom win added: $205 wagered, $309.97 paid back, +$104.97 net, +$164.97
  on 9 wins, -$60 on 5 losses, the same as a count by hand. No script error, no overflow at 1,200 px and 390 px.
- **Revert if** unwanted: drop `weekMoney(r.list)` from the week's fold.

### 2026-11-15, 1:20 pm (My board: LOST in red, WON in green, once past the line for ten minutes; behind in orange)

The owner asked for a decided bet to read as LOST in red, after a wait so a stat correction cannot flip it, and for a
bet pacing to lose to show in orange. Site only; no rule changed.

- **What.** An Under past its line (or an Over past it) shows "Past 2.5: confirming the count (n min)" for ten minutes
  (`CONFIRM_MIN`), then a red LOST badge on a red-tinted card (a green WON badge for an Over). The first time the bet
  is seen past its line is stored on the bet, so a reload keeps the clock; if the count drops back (a stat crew takes
  a tackle away) the call clears and the bet is graded on its pace again. A bet still short of its line but heading
  past it on its projection is orange ("Behind", an orange edge, an orange pill in the one-line view); on track stays
  green. A final result shows the same LOST or WON badge. The money figures already counted a bet past its line as
  decided; only the display changed.
- **Evidence.** A simulated halftime with five bets: an Under at 3 against 2.5 read "confirming (10 min)", then LOST
  after eleven minutes, then went back to orange "Behind" when its count was cut to 2; an Over at 3 against 2.5 read
  WON; an Under heading for 4.7 against 3.5 read orange. No script error, no overflow at 1,200 px and 390 px.
- **Revert if** unwanted: set `CONFIRM_MIN` to 0 to call at once, or drop the badge in `renderMine`.

### 2026-11-15, 12:55 pm (My board: the banner shows where the day is heading, on each bet's projection)

The owner meant the banner to show where the day ends up, not where it stands: early in a game nearly every Under is
"winning", which says little. Site only; no rule changed.

- **What.** The banner is now "Where today is heading": settled results plus every bet in play graded on its projected
  final, his tackles so far plus the model's expected tackles for the time left (the same `projectedFinal` the cards
  use: the projection for the rest of the game, nudged by today's rate with the weight of one game against four of
  the projection). An Under already past its line is lost and an Over past it is won, whatever the projection. Green
  when up, red when down; the line under it counts the bets heading for a win, a loss or a push. The count right now
  ("if every bet ended right now") moved into the Results panel in place of "on current pace", which the banner
  replaces.
- **Evidence.** A simulated third quarter with an Under at 3 against 3.5 heading for 4.2: the banner read +$25.42
  (that bet lost) and the right-now tile +$44.52 (that bet won), both matching the sums by hand. No script error, no
  overflow at 1,200 px and 390 px. Smoke test passes.
- **Revert if** unwanted: swap the two figures back in `renderMine`.
- **A red push, fixed.** The commit went out with one smoke check failing (an older check still looked for the "on
  current pace" label, which the banner replaces); the command that pushed did not stop on the failed test. The check
  now looks for the banner. Pitfall added.

### 2026-11-15, 12:35 pm (My board: "If every bet ended right now")

The owner asked for a running figure of what the week would pay if every bet closed this second, green when up and
red when down. Site only; no rule changed.

- **What.** A banner above My board's panels: settled results (custom bets included) plus every bet in play graded on
  the count it has right now (an Under below its line wins, at the line pushes, above loses; an Over the other way),
  as if its game ended now. Bets not started are left out. Green with a green edge when the figure is up, red when
  down, plain at zero; a line under it says how much is settled and how many bets in play are winning and losing at
  the current count. It refreshes with the live feed, every minute while a game is on. It differs from "on current
  pace", which grades each bet on where its count is heading, not where it is.
- **Also.** "On current pace" now counts settled custom bets, as "settled so far" already did.
- **Evidence.** A simulated third quarter (three Unders and one Over on one team, a settled custom win): the banner
  read +$35.42, the sum by hand ($12 settled; +$13.33, -$10, +$11, +$9.09 in play). No script error, no overflow at
  1,200 px and 390 px. Smoke test passes.
- **Revert if** unwanted: remove the banner block in `renderMine`.

### 2026-11-15, 12:00 pm (Track record: the live card's units read "[object HTMLElement]")

Once week 10 had results, the first Track record card printed "[object HTMLElement],u on 5.3 staked, · 75 pending":
its sub-line was passed as one array, which the page turned into text. It is now passed as separate pieces, so it
reads "+x.xu on 5.3 staked · 75 pending". Untested until now because the card had no live result before Thursday.
Site only; smoke test passes.

### 2026-11-15, 10:45 am (My board: the season record in the ledger panel shown full size)

The owner found the season record in the ledger's Season panel tiny and broken over three lines ("32", "-", "11").
The panel's style for a tile's label (small, grey, one per line) also caught the two coloured halves of the record.
The tile styles now apply to the tile's own number and label only. Checked in a browser at 1,200 px and 390 px: the
record reads "15-13" on one line at the panel's number size. Site only; smoke test passes.

### 2026-11-15, 10:30 am (My board: a bet's grade follows the board until kickoff)

The owner saw Shemar James as an A lock on the Plays tab and a B on My board. Two causes, one a defect:

- **Two bets, two grades.** He has two solo Under lines: DraftKings 3.5 at +117 (an A and a lock) and theScore Bet
  4.5 at -190 (a B). A grade belongs to a line at a book, not to a player. The B on the owner's board is most likely
  the theScore 4.5.
- **The defect.** My board copied a bet's grade when it was added and never updated it, and grades move between
  pulls (the DraftKings 3.5 was a C at 5:30 pm Saturday and an A by Sunday morning). Now an unsettled bet whose game
  has not kicked off takes the board's current grade and lock score at every render; after kickoff, or once
  settled, it keeps what it had, so the ledger records the grade it was bet at kickoff.
- **Evidence.** In a browser: a bet stored as C on a line now graded A shows A; after kickoff a stored grade stays.
  Smoke test passes.
- **Revert if** the owner wants the grade at the moment of adding: remove the block at the top of `renderMine`.

### 2026-11-15, 10:15 am (the Plays tab: picks grouped by grade, one line each, a jump bar)

The owner found the Plays tab hard to scroll now that it carries locks, the parlay, sleepers and 80-odd picks.
Site only; no rule changed and nothing was removed.

- **What.** Under the filters, a "Jump to" row (Locks, Parlay, Sleepers, A, B, C, with counts). The picks are grouped
  by grade in folds (A and B open, C folded when it has more than eight, leans and unpriced lines last), each with
  its count and units staked, and shown one line per pick: grade (a star for a lock), player, team, opponent and
  kickoff, the bet, the price and book, the win chance, the stake and "+ My board". A tap on a line opens its full
  card in place; "Show full cards" brings back the old view and is remembered. The rules for locks fold under "How
  locks are chosen"; a parlay that is not there yet is one line; the sleepers box starts folded. Sorting by
  anything but grade gives one list in that order.
- **Evidence.** On a synthetic board of 100 lines the page went from 14,680 px to about 3,000 px on a computer and
  4,500 px on a phone; no script error, no page overflow. Smoke test passes.
- **Revert if** unwanted: "Show full cards" restores the cards; the grouping is in `renderPlays`.

### 2026-11-15, 9:35 am (My board: the same numbers, grouped in three panels)

The owner wants every number of the old strip kept, laid out better. Site only; no rule changed.

- **What.** The board's numbers sit in three panels with a coloured top edge: Results (settled so far, large; the
  settled record with a win-loss bar; on current pace), Right now (bets this week, large; in play; trending right with
  a bar; the last live update) and Money (if every pending bet hits, large; in play or settled; to win if every
  started bet hits; still withdrawable). Three across on a computer, stacked on a phone. The season ledger's numbers
  are one Season panel the same way. Nothing was dropped.
- **Evidence.** Driven in a browser at 1,200 px and 390 px with custom bets added, settled, flipped and removed and
  a backup restored: every figure moves as before, no script error, no page overflow. Smoke test passes.
- **Revert if** unwanted: the strip is in the previous commit.

### 2026-11-15, 9:20 am (My board: the numbers strip back in place of the summary cards)

The owner preferred how My board looked before the repackage of 2026-11-10 ("the data here is lacklustre"). Site
only; no rule changed.

- **What.** The board's summary is the strip of numbers it had before (bets this week, settled record, in play,
  trending right, staked on started games, to win, if every pending bet hits, still withdrawable, settled so far, on
  current pace, last update) in place of the three or four cards, with custom bets counted, and a "By grade, this
  week" row under it. The season ledger's summary is its old strip too (record, settled stakes, up or down, return,
  weeks). The folds, the custom bets, the backup and the rest of the repackage stay.
- **Evidence.** Driven in a browser at 1,200 px and 390 px on a seeded board with custom bets added, settled,
  flipped and removed: every figure moves as before, the backup code restores the bets identically, no script
  error, no page overflow. Smoke test passes.
- **Revert if** the owner wants the cards back: `git show 2bb6a04` has them.

### 2026-11-14, 6:20 pm (the Slate filter: an international morning slot, and the noon games back under "Early")

The owner asked to filter the Plays tab to the international morning game (Patriots at Lions, 8:30 am Edmonton on
2026-11-15). Site only; no rule changed.

- **What.** The Slate filter on the Plays tab and the Sunday slate filter on the Projections tab gain "International
  (morning)": games kicking off before 10 am Edmonton time (the overseas games at 7:30 or 8:30 am). No stateside game
  kicks off that early.
- **A defect found on the way, fixed.** The slots were cut at noon and 5 pm Edmonton, set when the early games kicked
  off at 11 am (UTC-7). Alberta has been UTC-6 all year since 2026-11-01, so the early games kick off at noon and the
  filter had been putting them under "Afternoon" since week 9. The cuts are now 10 am, 2 pm and 6 pm (overseas,
  early at noon, afternoon at 3:05 and 3:25 pm, prime time from 6:15 pm), and the labels say noon and 3 pm.
- **Evidence.** In a browser: 14:30 UTC reads as the morning slot, 18:00 as early, 21:05 as afternoon, 01:20 as prime
  time; on a synthetic board of 100 lines the morning filter shows only the six lines set to the morning game, no
  script error. Smoke test: 188 checks.
- **Revert if** unwanted: drop the option; keep the corrected cuts.

### 2026-11-12, 1:20 pm (the first priced board under H1 and S3: the checks pass; DraftKings posted at mid-morning)

Scheduled check after the Thursday 1 pm pull, and two pulls by hand before it at the owner's request (9:53 and
10:58 am, once DraftKings was up). Nothing changed in the code or the rules.

- **When the lines came.** Nothing two-way at 8:30 or 9 am; DraftKings had all three markets up for nine players by
  9:53 am, 9 hours 20 minutes before kickoff (open issue 20). theScore Bet had nothing by 1 pm. The 1 pm slot ran on
  time (commit "Pipeline 2026-11-12T19:00"): 40 prices, 27 two-way, the same players; five lines and 36 prices had
  moved since 10:58.
- **The board against the rules in force: no break.** Six picks, all C at 0.25 units (1.5 units, far inside the
  caps): every pick has its chances, edge, tier, grade and stake; no A or B, because the only solo line at 58% or
  more of the two-way combined line (Nick Cross, 3.5 against 5.5) is no pick (the model's number is above it); no
  solo Over pick on a flagged line; the level is 1.008 on the priced combined rows and 1 on solo.
- **A near miss worth knowing.** Micah McFadden's solo line moved from 4.5 to 5.5: against DraftKings' combined 9.5
  that is 57.9%, a hair under the flag. The share is taken on two-way books only, as written; Bally Bet's
  Over-only 8.5 does not count. It stays a C.
- **Four of the six picks are Unders on McFadden** (combined 9.5, assists 3.5, solo 4.5 as first posted and solo
  5.5 after the move). His card says why the book is high: 100% of the snaps last game against 40% on the season.
  The model alone says 86% on the solo Under, which is the zone the bias audit found overstated (open issue 24a),
  and the checklist already bars him as a lock ("new role, only 2 games in this role"). One opinion, one unit.
- The ticker's run was still going and its log could not be read; the pull's commit and log entry show it done.

### 2026-11-12, 10:10 am (the Thursday 9 am pull: ran clean, still no two-way line; the role-news rebuild fired)

Scheduled check of the first week 10 pull. Nothing changed.

- The 9 am slot ran on time (ticker log, 15:00 UTC; commit "Pipeline 2026-11-12T15:01"): one game, one book, 13
  combined lines at Bally Bet with an Over price only, the same as the pull by hand at 8:30. No two-way line and
  no solo line ten hours before kickoff, so 0 picks. Cost 1 credit; 1,872 left.
- **The rebuild on role news fired live for the first time** (open issue 13): the refreshed report moved Trent
  McDuffie from questionable to out, and the projections were rebuilt before pricing (709 projections, the level
  for lined players 1.008). It ran in under a minute and the second refresh found nothing further.
- No "tick failed", no traceback, no rejected key in the log. The lines log shows level 1.0 on these 13 rows only
  because an unpriced row carries the default; the projections carry 1.008.
- The checks of a priced board (A only on flagged solo Unders that are sleepers, B the other flagged solo Unders,
  no solo Over on a flagged line, stakes 1, 0.5 and 0.25 within the caps of 5, 20 and 25) still wait for a book to
  post both sides: the 1 pm pull is the next chance, and a check is scheduled after it.

### 2026-11-12, 8:30 am (a pull by hand, half an hour before the Thursday 9 am slot, at the owner's request)

The owner was home early and asked for the 9 am lines at 8:30. "Pull tackle lines" was run by hand with a 12 hour
window (tonight's game only, as the 9 am slot covers; there is no Friday game). Nothing in the code or the schedule
changed, and the 9 am and 1 pm slots still run on their own (a pull by hand does not mark a slot served).

- **What came back** (commit "Lines 2026-11-12T14:29"): 13 combined lines for Commanders at Giants, all at Bally
  Bet, each with an Over price only. No book had a two-way line and none had a solo line, 10 hours 45 minutes
  before kickoff, so nothing could be priced: 0 picks. One more data point for open issue 20 (when lines open):
  on this Thursday the board was not up at 8:30 am.

### 2026-11-11, 3:20 pm (My board: a custom bet, typed in and settled by hand)

The owner asked to track bets the site does not price (a Giants moneyline and spread, for example) without pulling
lines for them. Site only; no rule changed and no credit is spent.

- **What.** "Add a custom bet" on My board: what the bet is, the odds (American, or a decimal price that is turned
  into American), the stake, the week (this one or an earlier one) and the result if it is already known. A custom
  bet has its own card on the board with a result to set (pending, won, lost, push, void), a stake and a remove
  button. It counts in the board's totals ("Settled so far", "If the rest all hit"), in the season ledger (its own
  "custom" chip beside the grades, a result that can be changed there, and removal) and in the backup file, code
  and link. The live feed and the official grading skip it: nothing is fetched for it.
- **Why.** Vision: an easier site. One ledger for everything the owner bets, at no cost in credits.
- **Evidence.** Driven in a browser at 1,200 px and 390 px on an empty board and on a board of nine tackle bets:
  a +150 win on $20 shows +$30, a 1.91 (-110) win on $20 shows +$18.18, and the week, season and by-grade totals
  move by exactly those; changing a result on the card or in the ledger moves them back; a backup code restores
  the custom bets identically and a second import adds none; no script error, no page overflow (the by-grade
  chips now wrap: the fifth chip pushed the row four pixels past a phone's edge). Smoke test: 187 checks.
- **Kept in the browser only**, like the rest of My board: nothing about these bets is written to the repo.
- **Revert if** unwanted: remove `customForm` from `mineTools`; bets already stored stay in the ledger.

### 2026-11-11, 2:30 pm (a bias audit: where the math leans, measured on three seasons; nothing changed)

The owner asked whether biases built into the model's math could hurt the picks. Measured on every stored line of
the three replayed seasons (11,537 line rows with a result; 4,479 solo, 5,002 combined, 2,056 assists lines) and the
2,541 replayed picks. `tools/bias_audit.py` repeats it. No rule, grade, stake or projection changed: the rules are
frozen to 2026-12-08 and nothing found is a defect. The questions it opens are open issue 24.

What leans, most consequential first:

1. **The surer the model alone is, the less that is worth.** Its own chance of the Under at 70%+ came in at 61.3%
   on combined (411 lines, said 75.7%) and 68.9% on solo (431, said 75.2%). Among the picks, the hit rate does not
   rise with the cautious edge (60.6%, 59.3%, 61.4%, 62.2%, 60.1% from the smallest edge to the largest), and by
   the model's own chance it peaks at 70 to 75% (263-115, 69.6%) and falls back above (176-98, 64.2%). A big
   disagreement with the book is partly the model's own error. The engine's weights, grades that ignore the size
   of the edge and stakes by grade already answer most of it. What is left: locks are picked by the model's own
   sureness, and they hit like any A (40-14, 74.1%, against all A 127-41, 75.6%).
2. **An Under is a bet on playing time.** By the share of defensive snaps played: under 50%, the Under hit 89% on
   combined and 86% on solo; 50 to 70%, 72% and 68%; at 95% and more (59% of all lines), 48.6% on combined and
   52.6% on solo. The model's expected playing time is right on average (2025: 90.6% expected, 90.5% played), so
   this is no error in the number. It is where the Under's margin comes from: with the player on the field all
   game, a combined Under is a coin flip and only the flagged solo line has a cushion.
3. **The flag lives on a league trend.** The league's official solo share of combined tackles fell from 0.644
   (2023) to 0.602, 0.552 and 0.542 (2026). The book's solo share for players with both lines trailed it each
   year (0.639 against 0.621 in 2024, 0.593 against 0.563, 0.558 against 0.538), and so did the model's in 2024
   (0.665; its solo number was 0.15 high that season, level in 2025, 0.08 high in 2026). The book is catching
   up: 77% of solo lines were flagged in 2024, 55% in 2025 (70% early, 37% late), 41% in 2026, and the flagged
   Under's break-even price rose from 54.2% to 55.0% to 56.7%. The flagged Under still hit 57.5%, 63.1% and
   66.7%, so the margin has not shrunk yet, but there are fewer of them and the fall in the league share is
   slowing. If it stops, the flag fades. Unflagged solo Unders are at break-even (2026: 50.1% against 50.5%).
4. **Picks are not independent, and the records count them as if they were.** A solo Under and a combined Under on
   the same player (427 pairs) end the same way 79% of the time (correlation +0.56); two picks on one team in one
   game +0.13; weekly results swing 1.18 times wider than independent picks would. So the "likely range" beside a
   record is too narrow by about a fifth, a bad week is more ordinary than the ranges say, and 121 of 2,414 bets
   are the same bet at a second book.
5. **Overs.** The engine's chance for a solo Over is 3 to 6 points high in four of the five buckets with 40 lines
   or more (1,162 lines, three seasons; in 2025-26 every one of those buckets lost money). The Over block on flagged lines removed most of them (solo Over
   picks 44-36). Over picks on corners and linemen are 33-45 on 78 (said 52%), on linebackers and safeties 124-75.
6. **Small leans in the number itself**, players with a line, 2025-26: combined 2% low (+0.12, se 0.05), from
   linebackers (+0.22) and safeties (+0.16), which tilts the model to the Under there; linebackers' assists 7% low
   (+0.23, se 0.08); linemen's solos 0.23 low (se 0.10); solo overall right (-0.02, se 0.04).
7. **The Under is the market's own soft side on combined and solo, not on assists.** Every line once, no rule:
   the Under hit 53.8% on combined, 56.9% on solo and 50.0% on assists against a book's fair chance of 50%.

What does not lean: home or away, favourite or underdog, the part of the season, the size of a combined line, the
plays a defence was expected to face (within 0.6 of a play each season).

What the record itself cannot settle: the replays price at the close; the rules were chosen on these weeks; and the
solo count. The first pass used the plain solo column in place of the official one and made every solo Under look
five points better (pitfall added), which shows how much rides on how DraftKings settles a solo tackle. The owner's
check of one settled slip is still the missing piece.

**Revert:** nothing to revert. `tools/bias_audit.py` is new and measures only.

### 2026-11-11, 1:15 pm (the calculator: the stake spelled out by grade, and the locks in their own box)

The owner read the calculator's "Money out" box as wrong: it showed $400 under "1 unit on every pick" and under
"By grade (A 1, B 0.5, C 0.25)". Site only; no rule changed.

- **What was found.** The sum was right. The calculator opens with only the A grade ticked, and an A pick is 1
  unit under both stake choices, so 40 A picks are $400 either way; with B and C ticked the two choices part
  ($3,720 flat against $1,350 by grade on weeks 4 to 9). The box gave no way to see that, which is the defect.
- **What changed.** The box is now "Money staked" and spells out how the stake was built ("40 A at $10, 48 B at
  $5, 284 C at $2.50"). When every chosen pick stakes 1 unit under both choices it says so and says to tick B
  or C. A fourth box, "Just the locks", shows what the locks of the chosen source and weeks paid at 1 unit each
  (2026 weeks 4 to 9: 7-2, +$22.70 at $10; 2025: 31-10, +$118.63); the other filters do not apply to it, and it
  is hidden when "Locks only" is already the selection.
- **Evidence.** Driven in a browser at 1,200 px and 390 px across both stake choices, the three sources and the
  three "Show" choices: the figures match the replay records already logged, no script error, no overflow.
- **Revert if** the owner prefers the three boxes: remove the fourth card in `whatIfSection`.

### 2026-11-11, 12:40 pm (then and now: what the A picks alone, A and B, and every pick paid)

The owner asked for the "Then and now" table on the Track record tab to show what the new model's picks would
have paid betting only the A picks, only A and B, and every pick. Site only; no rule, grade or stake changed.

- **What.** The table's "New, units" column became three, at 1 unit a pick: "A only", "A + B" and "All picks"
  (the last is the old column), beside the records by grade and "All, at its stakes". A second total row adds up
  every replayed week (4 to 9) for the new model alone, under the row for the weeks both exist for (7 to 9). A
  line under the table gives the same three answers in dollars at the unit value set in the calculator (and
  follows it when it changes), at 1 unit a pick and at the model's own stakes. On a phone the table shows the
  week, the new model's record and the three paid columns; a note points to the week list for what was bet.
- **Why.** Vision: an easier site. The question "what if I only bet the A picks" needed the calculator; it is
  now read off the table the owner was already looking at.
- **Evidence.** The figures come from `data/retro_five.json` (`by_grade[].units` and `.staked`, `plays`), with no
  new computation in the pipeline. Weeks 4 to 9, replayed: A only +13.5 units on 40 bets (32-8), A and B +24.4
  on 88, every pick +50.3 on 372 (216-156); at its stakes +13.5, +18.9 and +25.4. They match the replay record
  already logged (2026-11-10) and the calculator. Checked in a browser at 1,200 px and 390 px: no script error,
  no page overflow, the dollars line follows the unit value. Smoke test: 185 checks.
- **Caution, as before.** These are replays of the weeks the rules were chosen on (weeks 4 to 9 are in sample);
  the page says so. The out-of-sample read starts at week 10.
- **Revert if** the owner finds the table too wide: drop the three columns back to one in `historySection`.

### 2026-11-11, 11:10 am (the first Wednesday early look: no book had a line; the daily ran on the new rules)

Scheduled check of the first early look (`config.OPENER_DATES`, Wednesday 10 am Edmonton). Nothing changed.

- The pull ran on time (commit "Pipeline 2026-11-11T16:00", `data/cache/pull_log.json`: `"2026-11-11 10:00": games 0`).
  No book had a tackle line for any week 10 game, the Thursday game included, about 32 hours before its kickoff.
  It cost no credits. That is what the week 8 sample and weeks 1 to 6 said it would find (open issue 20). Next
  Wednesday's look (2026-11-18) stays in place as asked; if it is empty too, the trial has its answer and the
  dates come out.
- The morning's daily (10:17 UTC) ran on the rules of 2026-11-10: 708 projections for week 10, the level for
  lined players 1.008, and `data/weekly_five.md` lists the conditions of H1 and S3. No week 10 line, pick or log
  row exists yet, so the checks of the first priced board (grades, the ladder, the caps, the flag in the "why")
  wait for Thursday's 9 am pull, which has its own scheduled check.
- The ticker's run in progress could not be read for errors until it ends; the pull's own commit and log entry
  show it completed.

### 2026-11-10, 3:01 pm (the calculator: locks only, and the sleepers' own list)

Owner: "How about sleepers? And locks? Can you add those into the filter too." The site only.

"What would it have paid?" has a "Show" choice: every pick, locks only, or sleepers. Sleepers are their own list
(a line where the model's number sits clear of the book's, one unit each whether or not the board picked it, with
the sleeper's own grade), so choosing them swaps the grades for sleeper grades and drops the stake choice. Every
other filter works on all three. The week range now follows the first and last week on offer until the reader
narrows it: while testing, switching from locks (which end in week 17 of 2025) to sleepers silently left week 18
out, and that is fixed.

Data: `tools/season_test.py` keeps the replay's graded sleepers and marks which picks were locks, and writes both
into `data/replay_seasons.json` (pick cells carry a lock flag; `sleeper_cells` by week, sleeper grade, market, side
and position). The three seasons were re-run for it and reproduce the published records exactly (216-156, 721-413,
537-371). What the re-runs add, replayed under today's rules, one unit each:

| | locks | sleepers, their own list | A sleepers |
|---|---|---|---|
| 2026, weeks 4 to 9 | 7-2 | 129-61, +30.9u | 34-9 |
| 2025, weeks 4 to 18 | 31-10 | 268-153, +48.9u | 75-33 |
| 2024, weeks 4 to 18 | 2-2 | 203-134, +20.9u | 14-10 |

Sleepers are frozen rules of their own and nothing here changes them; the numbers are the same kind of replay as the
picks' (open issue 1 for what that is worth). Checked in a browser against sums made from the re-runs' own files,
twelve selections over four sources; the earlier filter checks still give the same answers. Smoke test 184 of 184
(one new check). Revert: `git revert` of this commit.

### 2026-11-10, 2:26 pm (the calculator filters by market, side and position, and lists the picks)

Owner: "I want to be able to sort too. Like with the new model last week if I wanted to bet solo under A graded CB
S what would my results have been." The site only.

"What would it have paid?" now also takes a market (solo, tackles + assists, assists), a side (Overs, Unders or
both) and positions (LB, S, CB, DL; none ticked means all). Under the answer: the same selection broken down by
grade, by position and by market and side, and, for this season's sources, the picks themselves with each one's
result and dollars. The owner's example (new model, week 9, A, solo Unders, corners and safeties, $25 a unit):
3-1, +$29.83.

`data/replay_seasons.json` carries each replayed season as cells of week, grade, market, side and position
(`tools/season_test.py`), so 2025 and 2024 filter the same way; their individual picks are not on the site.
Checked in a browser against sums made independently from the replay's own files, four selections across three
sources, at phone and desktop widths. Smoke test 183 of 183 (one new check: each season's cells add up to its
record). Revert: `git revert` of this commit.

### 2026-11-10, 2:14 pm (Track record: "What would it have paid?", a unit value turned into dollars)

Owner: "In the track record, I want to be able to input your unit value and see how much you would be up if you
were to bet one unit per pick... if I went back to week eight and I put one unit on all of the A's, what I would
be." The site only; no rule, number or pick changes.

A section under the cards: one unit's worth in dollars (kept in the browser), which picks (the new model this
season: replayed before week 10, live from it; the picks as bet at the time; the new model replayed on 2025 and on
2024), from which week to which, which grades, and one unit on every pick or the grade's units. It answers with
the dollars up or down, the record, the money put out and about how much a week, and a week-by-week table with a
running total. Each source says under the answer whether it is a replay or real bets.

`data/replay_seasons.json` now carries each week's wins, losses and units by grade (`tools/season_test.py`), which
the calculator needs for 2024 and 2025. Checked in a browser against sums made independently from the same data:
A picks of weeks 8 and 9 of the replay 14-1, +$205.29 at $25 a unit; A and B of weeks 4 to 9 63-25, +$608.96 flat
and +$473.62 at the grade's units; 2025 A and B 253-116. The unit value survives a reload; phone and desktop
widths; no script error. Smoke test 182 of 182 (one new check). Revert: `git revert` of this commit.

### 2026-11-10, 2 pm (My board repackaged the same way; both tabs made to read well on a phone)

Owner: "Ensure the same goes for the My Board page. Cross ref both for mobile and ensure pleasurable viewing
experience." The site only; no rule, number or pick changes, and nothing stored on a device changes shape (the
board and the ledger are read from the same browser storage as before).

**My board:** the row of nine loose numbers is now cards (this week's board, settled so far, in play now, if the
rest all hit), each shown only when it has something to say; the long explanation, the clear-the-week button and
"add a bet from a game that has started" sit behind dropdowns; the season ledger opens with two cards (up or down,
record) and one dropdown a week, each with a table of four columns (bet with its price, stake and book under it,
result, tackles he had, profit) that fits a phone without sideways scrolling; back-up and transfer is a dropdown;
the two unstyled buttons are styled; a voided bet is no longer counted as pending.

**Phones (390 pixels wide), both tabs:** tables put the number that matters second and drop the secondary columns
(`ph(table, "5 6")` hides those columns on a narrow screen; the full table is there on a wider one). Against the
market: week, margin, book, engine. Every pick: grade, player, bet with its market, actual, result. Then and now:
week, as bet, new model. Seasons: season, record, return, weeks up. Tighter type and padding in tables, cards one
to a row, the filter bar two to a row.

**Checked** at 390 and 1,100 pixels with a seeded board of 38 bets over four weeks, every dropdown closed and
open: no script error and no sideways scroll of the page on either tab. Smoke test 181 of 181. Revert: `git
revert` of this commit.

### 2026-11-10, 1:45 pm (the Track record tab repackaged; what was bet beside what the new model would have picked)

Owner: "Clean up the way the track record page looks. Add a section at the bottom that clearly shows our historical
data and picks and outcomes vs new model... every pick open in a scrollable browser, we don't need that... a lot of
data on the screen that could adjust behind drop-down menus, but I do like having rules on trial... and the against
the market stuff." A change to the site only (vision: an easier site); no rule, number or pick changes.

**The tab, top to bottom:**
1. Four cards: the new model live (from week 10; "no result yet" until it has one), the new model replayed on
   past lines, the record as bet before it, and the margin over the book's own price. The live number and the
   replayed number are never added together.
2. Rules on trial, in view: one line a rule (name, state, count), the wording behind a tap.
3. Against the market, in view: the three scores, the margin, the verdict and the latest weeks; earlier weeks, the
   tiers, calibration, the candidates in the shadow and how to read it behind dropdowns.
4. Locks, parlays, sleepers, by grade, by side and the luck tables: one line each with its record, opening to the
   full section.
5. Every pick: the totals in view; the filters and the list behind "Open the list".
6. New, at the bottom, "Then and now": by week, the record as bet beside the new model's replay of the same weeks
   (units at 1 a bet in both columns, so like is compared with like); what the new model does with the bets of
   weeks 7 to 9 (bet then and still a pick 67-46, bet then and dropped 133-137, not bet then and a pick now 54-34);
   every pick and its outcome for each week, the two lists side by side; and the three seasons replayed (2024,
   2025, 2026) with a week-by-week dropdown each.
The closed page is half as long as it was (about 4,000 pixels against 7,900); dropdowns stay as the reader left
them when a filter redraws the tab.

**Data.** `data/replay_seasons.json` holds the replayed seasons (record, grades, stakes, by week, weeks ahead of the
book); `tools/season_test.py --json data/replay_seasons.json` rewrites a season's entry, and `run.replay_seasons`
hands the file to the site. It must be re-made when a rule changes (with `data/retro_five.json`), or the tab shows
the old rules' replay under the new rules' name.

**Checked.** Smoke test 181 of 181 (one new check: the section, the dropdown and the seasons file agree with
themselves). A real daily in a scratch copy writes the seasons into the site's data. The page rendered at 1,100
and 390 pixels wide, closed and with every dropdown open: no script error, no sideways scroll of the page. Revert:
`git revert` of this commit; nothing else depends on it.

### 2026-11-10, 12:40 pm (the 2024 season: today's rules on lines they never saw; the December plan)

Owner: "Do it" (the Over block: it went in at noon). "Plan resets Dec 1, I will have access until Dec 10. Explore
accordingly. Maybe Dec 1 can plan for another big exploration?"

**Fetched:** the 2024 season's closing lines, solo and combined, weeks 1 to 18: 8,562 prices (`data/odds/2024`).
Credits left: 2,174 before the alternate-lines sample below, about 1,890 after: three live weeks cost about 900.

**Why 2024.** The grade (H1), the Over block and the stake ladder (S3) were drawn at noon on the 21 replayed weeks
of 2025 and 2026 and scored on the same weeks. 2024 was not in them. Its limits: the projection of 2024 is trained
on 2023 and the weeks before each game only (the model alone lost to the book there, 0.6887 against 0.6862), the
constants were tuned on seasons that include it, one snapshot a week, the final injury report.

**Result** (`python tools/season_test.py --season 2024`, a new tool that replays a season and prints all of this):

| 2024, weeks 4 to 18 | record | a bet | at the stakes |
|---|---|---|---|
| every pick | 537-371 (59%) | +14% | +49.0 units on 305 (+16.1%) |
| A | 12-5 (71%) | +24% | +4.0 on 17 |
| B | 170-92 (65%) | +21% | +27.3 on 131 |
| C | 355-274 (56%) | +11% | +17.7 on 157 |

The order holds in both halves of the season (B 66% and 64%, C 56% and 57%), a profit at the stakes in 13 of 15
weeks, a worst week of -1.6 units, and the ladder beat one size (+16.1% against +14%). DraftKings alone: A 12-5,
B 170-92, C 148-121. Solo Under picks on a flagged line 182-97 (65%), unflagged 76-60 (56%). The engine against
the book on 4,543 closing lines: +0.0051 (t +2.2), better in 12 of 17 weeks. The book-share flag with no model:
1,037-757 (58%, +5.7% a bet) against 239-224 for the rest, ahead in each of the 18 weeks; weaker than in 2025 and
2026 (63% to 66%) because in 2024 four solo lines in five carried the flag.
What it does not show: an A is rare there (one a week; 7 a week in 2025-26), so 12-5 says little, and locks were 2-2.

Three seasons of replays under today's rules: 1,474-940 (61%); A 118-40, B 380-198, C 976-702.

**Alternate lines, sampled** (week 9 of 2026, DraftKings, 2,219 prices): Over-only ladders, no Under. All Overs
on them: combined hit 43% where the prices imply 45% (-5.7% a bet), solo 36% against 40% (-13.8%). The hole cannot
be bet there and their Overs lose: off the December plan (rejected register).

**Also:** `tools/season_test.py` is in the repo so this can be repeated by any session. "The December exploration"
above is the plan for the 20,000 credits of 12-01 to 12-10, and a scheduled task wakes the owner's session for it on
12-01. Open issue 7: the key ends on 12-10. No rule changed in this entry.

### 2026-11-10, noon (the grade and the stake rebuilt on what two seasons of lines show; no solo Over on a flagged line)

Owner: "Take creative liberty. I trust you to do whatever you think is best to ensure the model is easiest to bet
and gives us the best return." The freeze is lifted for this entry (R4). Week 10 has no line yet, so the engine's
live record starts under these rules. Everything below was decided on the 21 replayed weeks of the entry before
(2025 weeks 4 to 18, 2026 weeks 4 to 9) and the 27 weeks of closing lines behind them.

**What the replays said about the old rules.** A picks won (72%); B and C were the same bet (60% each): the size
of the cautious edge, which set B against C and the stake, ordered nothing, and the stakes returned what one size
did. One thing did order every kind of pick in every stretch: the book's own solo share (open issue 15).

| the engine's picks, 21 weeks | 2025 wk 4-11 | 2025 wk 12-18 | 2026 wk 4-6 | 2026 wk 7-9 | all |
|---|---|---|---|---|---|
| solo Under, flagged line | 186-83 | 67-33 | 23-12 | 40-13 | 316-141 (69%) |
| solo Under, unflagged | 87-60 | 72-51 | 15-22 | 33-32 | 207-165 (56%) |
| solo Over, flagged line | 1-3 | 4-6 | 1-5 | 2-5 | 8-19 (30%) |
| every other pick | 128-83 | 181-103 | 57-42 | 48-35 | 414-263 (61%) |

**Changed** (decisions H1 and S3):
1. **Grades.** A: a solo Under pick on a flagged line (the book's solo line 58%+ of its own combined line) that is
   also a sleeper, checklist clear. B: any other solo Under pick on a flagged line. C: every other pick.
2. **No solo Over pick on a flagged line.**
3. **Stakes by grade:** A 1 unit, B 0.5, C 0.25; caps of 5 a game, 20 a kind a day, 25 a day as a safety net.
4. **The site:** the board sorts by grade first; the legend, the card's stake line, the locks box, the glossary and
   "Rules on trial" say the rules above; the replay record is the one under them.

**Replayed under the new rules** (`res/v1_25`, `v1_26`), against the rules of this morning:

| | before | new rules |
|---|---|---|
| picks | 945-588 (62%) | 937-569 (62%) |
| A / B / C | 134-53 / 433-283 / 378-252 (72%, 60%, 60%) | 106-35 / 210-106 / 621-428 (75%, 66%, 59%) |
| A, B, C a week | 9, 34, 30 | 7, 15, 50 |
| locks | 43-17 | 38-12 |
| units at the stakes | +143.1 on 719 (+19.9%) | +131.0 on 560 (+23.4%) |
| 2026 weeks alone | +10.7 on 166 (+6.5%) | +25.4 on 135 (+18.8%) |
| weeks with a profit at the stakes | 18 of 21 | 20 of 21 |
| worst week | -4.5 units | -0.1 units |
| DraftKings alone, A / B / C | 85-28 / 259-168 / 251-173 | 65-18 / 117-61 / 409-279 |

Fewer units are out (27 a week against 34), so the total won is a little lower and the risk lower still; the unit
is the owner's to size. 99% of stakes are exactly 1, 0.5 or 0.25.

**Tested and not adopted** (rejected register): the combined weight at 0.5 (more picks for less a unit, and a loss
on the 2026 weeks), and a wider A.

**What this is not.** The flag is confirmed out of sample twice; the grade built on it, the Over block and the
ladder were drawn on the same 21 weeks they are scored on. 2025 was a soft year for the books (open issue 1), the
replays read one closing snapshot a week with the final injury report, and the best price is across three books.
Weeks 10 to 13 decide: each rule has its number under "Rules on trial" and its revert in the register.

**Validation.** Smoke test 180 of 180 (the grade check now tests H1 on a synthetic board that carries flagged solo
lines; the stake check tests the ladder and the caps). A real daily in a scratch copy: clean, the site's data
carries the rules, the page renders with no script error. Replays of both seasons on the final code: the table
above. The Test workflow on GitHub read after the push.

### 2026-11-10, 11:40 am (last season's lines: the edge holds on 2025; one more flag dropped; a final validation run)

Owner: "put the solo share fix in before week 10. Then use the key to pull historical odds and gain better
insights. Then a validation run at the end." The solo share fix was already live (commit 0d45764, 11 am).

**Fetched** (`run.py history --season`, new): the 2025 season's closing lines, weeks 1 to 18, an hour before each
kickoff: 7,784 prices in solo and combined, 1,759 in assists (`data/odds/2025`). 2024 was probed and is there
(open issue 23). Credits: 7,482 left of 20,000.

**How it was tested.** `tools/replay_five.py` on each week of 2025: the projection rebuilt from the games before
that week (corrector, spread and levels refitted on those games only), priced and picked by the live functions,
graded on the box scores. No pricing rule, weight, grade or candidate had seen 2025: all were chosen on weeks 7 to
9 of 2026. What is not clean: the projection's constants (shrinkage, factors, the new solo share) were tuned on
seasons that include 2025; the injury report is the final one; one snapshot a week.

**1. The engine against the book, 2025** (3,843 decided closing lines, weeks 2 to 18): book 0.6878, model alone
0.6707, engine 0.6734: +0.0143 (t +5.5), better in 16 of 17 weeks; solo +0.0219 (t +3.9), combined +0.0114
(t +4.1), assists +0.0098 (t +3.7). The model's level was right (actual over projected 0.989 solo, 0.999
combined) and the books' lines were high: the box score came to 0.936 of the solo line and 0.972 of the combined
line; Overs hit 41% on solo and 44% on combined where the books' prices say 50%. That is the edge: the books shade
tackle lines up, as the public bets Overs, and the model does not.

**2. The picks, 2025 weeks 4 to 18:** 726-422 (63%), +260.9 units at 1 a bet, +132.4 on 553 staked; a flat profit
in 14 of 15 weeks. A 96-39, B 355-209, C 275-174; locks 35-14. With 2026 weeks 4 to 9 (219-166): 945-588 over 21
weeks, DraftKings alone 595-369. By kind: solo Under 523-306, combined Under 146-85, assists 195-117, combined
Over 44-37, solo Over 37-43. Open issue 1 holds the reading and its limits.

**3. The book-share hole, 2025:** 609-363 (63%, +14% a bet), up in 16 of 18 weeks, against 392-343 for the rest
of the solo board. Second out-of-sample confirmation (open issue 15, with the split of the engine's own picks).
Part-time and Rotowire's confirmation added nothing over the season and the hot flag failed again (rejected
register). The card now carries the one flag.

**4. The weight** (open issue 22): solo 0.65 confirmed on 25 weeks; combined 0.35 probably low, not changed.

**5. Changed in the code.** The part-time flag is off the card. A look-ahead in the replays is closed:
`upcoming_rows` read each offence's latest starting quarterback and back of the whole season to set the
"opponent's starter is out" flags; it now reads the weeks before the one projected (no effect on a live week,
none on the replayed picks of 2026 weeks 4 to 9). The "Rules on trial" lines quote the 21-week numbers.

**6. Validation run, on the final code.** Smoke test in the clean environment: 180 of 180. A real daily in a
scratch copy: 708 projections for week 10, level for lined players 1.008, the scoreboard on 2,567 closing lines
+0.0081 (t +2.7), no error. Replay of 2026 weeks 4 to 9: 219-166, each week identical to the record published
at 11 am (`data/retro_five.json` rewritten from it). Replay of 2025 weeks 2 to 18 in three markets: section 2.
The Test workflow on GitHub read after the push.

Scripts: scratchpad `replay_season.py`, `res/h30_holes25.py` to `h34_weight.py`; replays `s25f` (2025), `rn9` (2026).

### 2026-11-10, 11 am (the season's past lines fetched; the solo share corrected; one hole confirmed, one flag dropped)

Owner: "I gave you a brand new API key. 20,000 credits, with historical odds data. Run whatever historical tests
you want for this season to improve model prediction and find any other discrepancies we can correct and any holes
in the books lines that we can win on." And, of the site's banner ("169 credits to spend"): "is it right or no?"

**The banner was wrong.** It repeated the count of Monday's last pull, made with the old key. `write_site` now asks
the keys at every daily and pull (a free call; commit ea7ec87). The "Check odds keys" workflow read 20,000, and
15,414 after the fetches below.

**What was fetched** (`run.py history`, extended: it finds a past week's games in the feed, takes a snapshot per
game any number of hours before kickoff, and can save early looks apart in `data/odds_early`): the closing lines
(an hour before kickoff) of weeks 1 to 6 in three markets, 3,620 prices, into `data/odds`; the same weeks 16 hours
before kickoff in two markets; week 8 at 96, 72, 48, 24 and 6 hours as a timing sample. None of weeks 1 to 6 was
seen when the rules, the weights or the candidates were chosen (weeks 7 to 9), so they are an out-of-sample test of
all of them, with two limits: one snapshot a week, and the replay's injury report is the final one.

**1. The engine against the book on weeks 2 to 6** (1,655 decided closing lines; week 1 has no projection history):

| | book | model alone | engine | engine's margin |
|---|---|---|---|---|
| current solo share | 0.6817 | 0.6843 | 0.6779 | +0.0038 (t +0.8) |
| cautious solo share (adopted below) | 0.6817 | 0.6772 | 0.6742 | +0.0075 (t +1.7) |

With the cautious share the margin is positive in each market (solo +0.0089, combined +0.0076, assists +0.0060)
and in four of the five weeks; over all eight weeks +0.0081 (t +2.7). At the best closing price, the engine's side
with a cautious edge of 2% or more went 112-70 (+20% a bet) on weeks 2 to 6. The shadow candidates on the same
weeks: flat weight +0.0003 (t +0.8), centred combined gap -0.0012 (t -2.5: it failed where it was not found), solo
level -0.0001. None is adopted; they keep running.

**2. The picks, replayed** (`tools/replay_five.py`, weeks 4 to 6 on the closing snapshot, weeks 7 to 9 on every
pull; weeks 1 to 3 make no pick, a player needs three games):

| | weeks 4 to 6 | weeks 7 to 9 | all six |
|---|---|---|---|
| rules of 2026-11-09 | 94-89, +2.7u flat, -4.1u staked | 117-85, +28.6u, +7.4u | 211-174 |
| with the cautious solo share | 96-81, +11.1u flat, -3.0u on 87.5 staked | 123-85, +32.9u, +13.7u on 78.4 | 219-166, +44.0u, +10.7u |

A picks 14-8 and 24-6; locks 2-3 and 6-0. On weeks 4 to 6 the stakes lost where flat bets won (open issue 18) and
B picks (37-39) did no better than C (45-34): grades and stakes are not shown to order (issue 3). `data/retro_five.json`
now holds weeks 4 to 9 under the adopted rules.

**3. Adopted: the cautious solo share** (decision P6; open issue 16 closed). `SOLO_SHARE_PSEUDO` 25 to 150,
`POS_SOLO_SHARE` to the measured CB 0.66, S 0.57, LB 0.49, DL 0.44. Why: a player's own solo share over a season
is mostly noise, and the model believed it (the hour's search, below). Evidence, in the protocol's order: smoke
test 180 of 180; walk-forward on the final solo projection, regulars, three seasons: -0.0174 deviance (t -5.9),
each season; on this season's lined players 1.224 against 1.235 (weeks 2 to 6) and 1.124 against 1.136 (weeks 7
to 9); the scoreboard and the replay above, better on the weeks it was not found on as well as the ones it was;
a real daily in a scratch copy (708 projections, level and scoreboard as expected). It is a defect in the
projection, so the freeze (R4) allows it; no pricing rule moved. Week 10 has no line yet, so the engine's
out-of-sample record starts clean. Revert: P6.

**4. The level for lined players now reads the whole season.** The line log held weeks 7 to 9 only, so the
combined level (R7) was about 1.03 from three weeks in which combined ran high. Weeks 2 to 6 are added to
`data/lines_log.csv` from the replay (the model's number at each closing line, `pulled_at` marked `-replay`, as
weeks 7 and 8 already were). On the eight weeks the ratio is 1.01: the level for week 10 is 1.008. The site's
"Against the market" table therefore shows eight weeks; its verdict is still read on the weeks since the engine.

**5. Holes in the books' lines, on weeks 1 to 6** (`tools/holes.py`; each was written down from weeks 7 to 9):

| candidate | weeks 7 to 9 | weeks 1 to 6 |
|---|---|---|
| solo Under, book's solo line 58%+ of its combined line | 117-49 | 176-103 (63%, +12%); 4 of 6 weeks up, 2 flat |
| the same, and Rotowire's solo number well under the line | 35-9 | 68-30 (69%, +21%) |
| solo Under, share gap -0.04 or lower | 99-40 | 179-119, but 44-42 without a high book share |
| solo Under, part-time player | 82-40 | 66-47 (58%); 35-33 with neither a high book share nor a gap |
| combined Over, hot player | 75-47 | 36-45: failed |
| solo Under, neither gap nor part-time | 84-81 | 149-153 |

The book's solo share is the signal and it needs no model: where a book sets a solo line that is a large part of
its own combined line, the Under has won two in three, at the early price as well as the last one. Where the
engine also picks the Under: 51-25 and 33-11. As a probability inside the engine it fails (rejected register), so
nothing in the pricing changes. On the card: the "solo share" flag now fires on the book's share (58%+), the "hot"
flag is gone, "part-time" stays. In the replays the flag splits the engine's own solo picks in both halves: solo
Under picks on a flagged line 63-25, on an unflagged line 48-54; solo Over picks on a flagged line 3-10; A picks on a
flagged line 32-8, the rest 6-6. That is the case for a pick rule, and it is a pick rule: frozen (R4), so it is
counted from week 10 under "Rules on trial" (three new lines, rule H1) and put to the owner. Open issue 15 holds
the test.

**6. Also measured, nothing changed.** Lines open about a day before kickoff and barely move after (open issue
20): the Wednesday early look stays as asked but will most likely be empty. Solo Unders at a favourite's price
(1.83 or shorter) went 191-107 on weeks 1 to 6 and 115-58 on 7 to 9: the same lines as the book-share hole, mostly.
Corners' and linemen's Unders in both markets were 57% to 67% in both halves at the best price: a base rate to
re-read with more weeks, not a rule. Combined Unders as a whole: 55% on weeks 1 to 6, 49% on 7 to 9: no base rate.

Smoke test: the synthetic board had no solo line, so no solo-only flag had ever been exercised: a dozen solo lines
added (`tests/fake_data.py`), and the A-grade check, written for the older rule and passing by coincidence,
now tests the rule in force. 180 of 180. Scripts: scratchpad `res/h20_oos.py` to `h26_early.py`, replays `rn6`
(old share), `rn7`, `rn8` (adopted).

### 2026-11-10, 10 am (an hour's search for signals: the solo share is far too extreme; nothing changed yet)

Owner: "use one hour of real time to dive deep into the analytics and find any other signals." Sixteen parts,
9:08 to 10:08 am. Four seasons of the model's own out-of-sample projections where a question could be put to
them (thousands of games), the closing lines of weeks 7 to 9 where it could not (three weeks: hints only).
Scripts: scratchpad `res/h1_scan.py` to `h17_poslevel.py`. Nothing in the model changes in this entry.

**1. The solo share is over-dispersed (the finding of the hour; open issue 16).** Given the tackles a player
makes, the share that are solo regresses to his position's norm far more than the model allows. Regulars,
2024-26, by the model's share: it says 0.72 and they post 0.68; it says 0.46 and they post 0.49. A calibration
slope fitted walk-forward is 0.3 to 0.4 where 1.0 would be right. The share is built as his solo tackles plus 25
tackles of a position prior (`config.SOLO_SHARE_PSEUDO`, chosen on absolute error in round 5) and the priors
themselves are high (CB 0.72 against 0.67 posted, S 0.62 against 0.58, LB 0.52 against 0.49).
- As it would ship (the position's share from earlier seasons as the prior, 150 tackles of it): solo given
  combined -0.0375 (t -6.7) on 5,986 regular games, better in each season (-0.038, -0.029, -0.057); the solo
  projection itself -0.0174 of Poisson deviance (t -5.9). Counting last season's tackles at half weight too:
  -0.0194 (t -6.1). The surface is flat from 100 to 250 tackles; 25 is worth nothing (-0.0000).
- For scale: the whole rebuild of 2026-11-09 was worth -0.0089 on the combined projection.
- Against the books (384 solo lines, weeks 7 to 9): the model's typical miss 1.433 with the cautious share against
  1.451 now and 1.475 for the line itself; where the model sits 0.75+ under the line the Under went 28-10 against
  35-15 now. Replay through the engine with 150 tackles and corrected priors: 123-86, +32.2 units flat, +13.6 at
  the stakes, A 24-6, locks 6-0, against 117-85, +28.6, +7.4, 25-6, 8-1 now: no harm, a little better (three weeks).
- Not adopted here: the hour was for finding. Recommended to the owner as the next change.

**2. Corners and safeties: the combined projection is too spread out (open issue 17).** Top fifth of corners by
projection: 0.914 of projected over three seasons (t -4.0, each season); safeties 0.938 (t -3.7); the bottom
fifths 5 to 9% over. And safeties run over against an opponent the market expects to score (25.5+ implied points:
+5.6%, t +3.1, each season). A slope for the two positions plus the opponent's implied points for safeties,
fitted on earlier seasons: regulars 2025-26 -0.0085 (t -3.1), 2025 -0.0093, 2026 -0.0066. Six variants were tried
and it is worse for defensive backs expected at 50 to 80% (+0.016, t +1.7), so it is a candidate, not a result.
Linebackers need nothing (slope 0.93 to 0.98).

**3. Checked and found sound.** The corrector's weight by position (0.6 is the best or within noise for each; a
higher weight is worse everywhere). The chance the model quotes across the range of lines (within 1 to 3 points
of what happened, 18,000 synthetic lines; a little low on Overs at lines of 2.5 and under, which the two fixes
above address). Part-time players in the model's own history (level: 0.985 to 1.001), so the part-time solo
Under is the books' error, not ours.

**4. Tested and rejected** (rejected register): opponent and game effects on the solo share; an in-season level
by position; the league's recent tackle volume; a correction of the snap forecast's biases; games of prior by
position.

**5. On the books' lines (three weeks; hints).**
- **The books make the same mistake as the model, and their own lines show it.** Where a book's solo line is 58%
  or more of its own combined line, the solo Under went 117-49 (70%; by week 43-14, 42-18, 32-17) against 121-103
  below that, with no model at all: players the lines put at 0.58 to 0.65 posted 0.495. With the cautious share,
  his share 0.10 or more under the book's implied share: 42-10. In `tools/holes.py` as a sixth line
  (`config.HOLES["book_share"]`). It is the same at each book on its own two lines (DraftKings 112-47, theScore
  92-39) though the Under already costs about -131 there, and it is where the whole solo edge sat: under 58% and
  full-time, the solo Under was 71-77. Week 9 alone, the week the board did not go Under: 29-16 against 42-49.
- The two solo flags as a book: 153-72 (68%), +26% a bet, 75 lines a week; by week +38%, +28%, +11%. The edge is
  shrinking: the share the books' lines imply fell 0.583, 0.575, 0.558 while the share posted rose to 0.558.
- Left out one week at a time, the flags add to the book's price in each week (solo); "hot" and "corner or
  lineman" do on combined.
- Combined lines where the model sits half a tackle or more under the line: the Over won 39-21. The model's
  combined Unders have been wrong; the engine already gives combined disagreement little weight.
- A team's lead tacklers went Over 59-37 and Over 28-11 when also hot, but over 2024-25 the model shows no such
  lean (0.98) and the lean is one three-week burst (1.13 in weeks 7 to 9): probably luck, not a hole.
- Nothing in line movement (1,231 series), spread, total, home or away, opponent pace, or the assists market
  (one week of lines).

**Not finished.** The first replay run was stopped at its time limit during week 9; week 9 was re-run alone.

### 2026-11-10, 9 am (a validation pass against outside sources: the formula stands, nothing changes)

Owner: "creative liberty to re-dive into the formula and the things we source... anything to validate it:
injury reports, team sources, online pundits." Six checks, each against something the model did not build.
Numbers for the three tested as inputs are in the rejected register.
1. **An outside projection.** Rotowire's weekly tackle projections (Sleeper's public feed, 2024 to 2026): the final
   projection is far closer to the box score on the same 5,575 regular games (deviance 1.31 against 1.81), and no
   blend helps. The model is not behind what a pundit publishes.
2. **Recent form.** The sweep suggested the model lags hot players. Over four seasons it does not (level within
   1%); no input for it helps. The books' lag on hot players is theirs.
3. **The snap forecast.** Regulars are expected at 92% of the snaps and play 90.5%; the typical miss is 10 points;
   4% play under half of what was expected. Knowing the true snaps in advance would remove 10% of the tackle miss
   for regulars and 14% for players expected at 50 to 80%. So "faster on role changes" is worth a tenth of the
   miss at the very most: real, and smaller than it was pitched on 2026-11-09.
4. **The injury report.** Players listed questionable and expected at half the snaps or more play 3 points fewer
   snaps than expected and make 98.6% of their projected tackles; 1% do not play. The status handling is sound.
5. **Stat crews.** The stadium effect on solo against assisted credit was real through 2025 and is gone in 2026.
   Leaving it out of the solo share stands.
6. **A third box score.** Sleeper's stats feed against the official count we settle on, weeks 7 to 9 (1,361
   player-games): solo equal in 93.4%, combined in 89.1%; 5 of 374 solo lines would settle differently. The count a
   book settles on can flip about one solo bet in 75: open issue 11 stays open until a settled slip is seen.
One new candidate: on solo lines with the share gap or part-time, Rotowire's solo number well under the line too
(times 1.075, at least 0.75 under) went 47-16 (75%) against 104-58 without that agreement; alone, with neither
pattern, it calls nothing (17-14). An outside opinion as a confirmer, never a selector. In `tools/holes.py` as a
fifth line. Scripts: scratchpad `res/n6_outside.py`, `n7_snaps_crew.py`, `n8_pundit_lines.py`, `ext/`.

### 2026-11-10, 8:45 am (the part-time and hot flags on the card)

At the owner's request the two candidates of the sweep are named in a card's "why" where they apply, as the
solo-share gap already was: "part-time" on a solo line (under 85% of the snaps this season) and "hot" on a
combined line (last three games half a tackle or more over his season average). `config.HOLES` holds the two
numbers, shared with `tools/holes.py`. Each clause says it is a measurement on trial and in no grade; no pick,
grade or stake reads them. Smoke test 180 of 180. Revert: remove the two clauses in `model.price_lines`.

### 2026-11-10, 8:30 am (a sweep of the closing lines for other holes: two more candidates, written down before week 10)

Owner, after the solo-share gap: "are there any other holes in the books' lines like that?" Twelve things knowable
before kickoff were cut against the result at the closing line of weeks 7 to 9, solo and combined (about 120
cells). With that many looks some cells are luck: only patterns with 100+ lines, the same sign in each of the
three weeks and a plain reason were kept. Nothing is adopted; `tools/holes.py` scores them with fixed definitions
on any weeks (790 decided lines here, best closing price of the side).
- **Part-time players, solo Under** (under 85% of the snaps this season): 82-40 (67%, +30% a bet); by week 28-10,
  27-12, 27-18. It is not the share gap again: without the gap they went 55-31. Reason: the book's line follows
  his totals; a part-timer's good games came on more snaps than he will get.
- **What is left of the solo board is a coin flip.** Solo Unders with neither the share gap nor part-time: 84-81
  (-0.4% a bet). The "solo Under edge" of weeks 7 to 9 was these two kinds of player, not solo lines in general.
- **Hot players, combined Over** (his last three games average half a tackle or more over his season average):
  75-47 (61%, +21% a bet); by week 21-14, 24-17, 30-16. Reason: the line sits near the season average and trails
  a role that has grown. The model is the other way on these (it damps a hot streak), which may be why it has no
  edge on combined lines.
- Seen and left: corners and linemen combined Under 74-51 (59%); lines of 5.5+ on linebackers and safeties Over
  117-88 (57%), mostly the hot players again (big and not hot: 70-71). No sign at all: the last game alone, games
  played, back from a missed game, how many books post him, how swingy his games are.
Read at the end of week 13 with the share gap (open issue 15): each needs 58%+ out of sample and to beat the rest
of its market before it becomes a rule. Sweep script: scratchpad `res/n5_holes.py`.

### 2026-11-10, 8:20 am (an early look at the week for weeks 10 and 11; the solo-share gap measured and logged)

Owner: "add one early pull for week 10 and 11, and test solo share per player."

**The early look** (`config.OPENER_DATES`, `run.OPENER_SLOT`, `run.slots_on`). Wednesday 10 am Edmonton on
2026-11-11 and 2026-11-18: every game from Thursday to Monday, an "early" pull in the credit budget (about 28
credits each on two markets). It is a normal pull: lines priced, picks logged at the price of the moment. With 500
credits the budget runs every scheduled pull on two markets; the assists trial market stays out (540 needed).
Why: on the replay the price when a pick first appeared beat the closing price of the same line (+29.9 units
against +25.0), and books sharpen prop lines through the week; nothing earlier than Thursday had ever been pulled.
Read after week 11: how far Wednesday's lines and prices sit from the close, and what Wednesday's picks did.
Revert: empty `OPENER_DATES` (it ends by itself after 2026-11-18).

**The solo-share gap** (`config.SHARE_GAP`; `share_gap` on every solo line in `data/lines_log.csv`; a clause in
the card's "why"; in no grade, pick or stake). On the 386 players with both lines at the close in weeks 7 to 9:
- The book's solo line is not a flat share of its combined line, as this log had said: it follows the player's
  own share (correlation 0.59, slope 0.94; mean 0.57). But it follows it loosely, and his own share (shrunk over
  25 tackles) still predicts the share he actually posts beyond the book's (coefficient 0.62, t 2.5).
- Gap = his share minus the book's implied share. Solo Unders at the close with a gap of -0.04 or less: 96-39
  (71%, +25% a bet), in each week: 36-12, 35-16, 25-11. With a gap above -0.04: 136-111, and 46-54 in week 9, the
  one week the whole board did not go Under.
- It is not the model's picks restated: of those 135 lines the model picked 49 (35-14) and passed on 86, which
  went 61-25. The model's solo Under picks without the gap went 35-29 (16-17 in week 9).
Three weeks, one definition tried, thresholds in round steps; the weeks are the unit and all three agree. Not
adopted (the freeze): from week 10 the gap is in the line log, so weeks 10 to 13 score it out of sample with no
further code. Candidate rule if it holds: a solo Under with a gap of -0.04 or less is a pick and an A input.
Script: scratchpad `res/n4_soloshare.py`.

**Validation.** Smoke test 179 of 179 in the clean environment (two new checks).

### 2026-11-10, 5 am (five more ideas tested at the owner's request: none adopted)

The owner asked what else could find better picks, was given five ideas marked "measurable" or "a guess", and
said to do them. Each was tested first; none passed, so nothing in the model changes. Numbers are in the rejected
register (projection inputs; pricing and pick rules).
- Books disagreeing on a line, or on a price: no edge; the books price the half tackle and never beat each
  other's fair chance. Blind, DraftKings' Unders returned +2.3% and theScore's -0.8% over weeks 7 to 9.
- The game total as an input: no gain. A backup quarterback for the opponent: the right direction (linebackers
  up 4%), short of the bar. Weather: mixed, and there is no forecast before the game.
- Stale lines after another book moved: 13 cases, 4-9.
Scripts: scratchpad `res/n1_features.py`, `n2_books.py`, `n3_stale.py` (not in the repo). Also from the morning
check: the first daily on the new code ran clean at 4:16 am; the four-leg parlay given to the owner on Monday
night after kickoff lost on paper (Bishop and Turner Unders won, Cashman had 6 solo against 5.5).

### 2026-11-09, 10:45 pm (a free check of the odds keys)

**What.** `python run.py keys` and a by-hand workflow, "Check odds keys" (`.github/workflows/keys.yml`): for each
key name in `config.ODDS_KEY_ENV`, whether a secret is set, whether the Odds API accepts it, and the credits left.
It uses the free events call and prints names and counts only. **Why.** The owner added a key and asked whether it
works; until now the only way to find out was to wait for a pull. **Revert.** Delete the workflow and the command.

### 2026-11-09, 10 pm (six changes at the owner's instruction, before week 10 has a line)

Owner, after asking what would find better hits and being given six ideas: "do 1-6." That lifts the freeze for
these six and nothing else; it stands again until 2026-12-08. All of it is live from week 10's first pull, so
`config.ENGINE_LIVE` still marks the first week none of it was chosen on. Each was measured first; two of the six
did not turn out the way they were pitched, and the entry says so.

1. **Role news rebuilds the projections at pull time** (`run.role_news`, `run.reproject_on_news`). A pull already
   refreshed each player's status, but a starter ruled out after the 4:15 am run only made his own lines a pass:
   his backup's snaps and the next-man-up flag waited for the next morning. Now a player expected at 30%+ of the
   snaps who is newly out (or newly cleared), on a team that has not kicked off, triggers one rebuild (the daily,
   90 seconds, no credits) before the pull prices anything. No evidence yet beyond the mechanism: it cannot be
   replayed (the week's injury report in the replay is the final one). Revert: remove the call in `cmd_odds`.
2. **A level for lined players, combined only** (`config.LINED_LEVEL`, `evaluate.lined_level`). Pitched as "fix the
   lean toward Unders". Measured: on combined the model ran 3 to 4% under the box score of lined players in each of
   weeks 7, 8 and 9 (actual over projected 1.03, 1.04, 1.04), so each week's combined numbers are now multiplied by
   that ratio from the season's earlier lined games (shrunk, clipped to 0.9 to 1.1; 1.018 for week 10). On solo the
   pitch was wrong: the model ran 9 to 14% HIGH in weeks 7 and 8 and 7% low in week 9, so the solo lean to the Under
   is the book's line, not the model's level; a solo level would only chase the last two weeks. Solo is left alone
   and its level runs in the shadow.
3. **A weight per market: 0.65 on solo, 0.35 on combined** (`ENGINE["beta_by_kind"]`, `model.engine_betas`; assists
   stay at 0.5; the cautious chance is half the weight). Log-loss on the 880 closing lines 0.6833 against 0.6845
   flat (book 0.6913), and better on the rebuilt projection's numbers too (0.6853 against 0.6864). Combined picks at
   the close fall from 52 to 16: the model has no edge to claim there. The flat 0.5 runs in the shadow.
4. **An A is a pick that is also a sleeper on the same side** (`ENGINE["a_rule"]`, `model.engine_grade`), checklist
   clear. Was: cautious edge 2%+ and the model's own chance 70%+. Replay under the old rule: picks that were also
   sleepers 19-7, the rest 84-78; the old A 10-6, of which four wins were the mis-posted Sam Williams lines (6-6
   without). Rule 0 holds: a sleeper is the model's number against the line, and a book that agrees more moves the
   line toward the model and ends the sleeper. The old A is counted beside the new one ("Rules on trial").
5. **When to bet: no rule.** Pitched as "we lose to the close, so bet later". Measured on the replay's picks whose
   line was the same at the close (186): +29.9 units at the price logged against +25.0 at the closing price, so
   the price when a pick first appears has been the better one. Picks first logged inside two hours of kickoff
   went 13-7. Nothing supports waiting. The no-vig closing-line value reads -2 points on the same picks, which
   contradicts the prices themselves: open issue 12.
6. **A line that does not fit the player is not a pick** (`ENGINE["misfit_model"]`). Only one book posts the
   player and market, and the model's own chance is 93% or more: theScore's "Sam Williams" (8.5 tackles + assists,
   4.5 solo, for a rotational lineman projected 2.6) was the top lock of weeks 8 and 9 in the replay. The card says
   to check the name on the slip.

**Replay of weeks 7 to 9 with all six** (in-sample for all of it, and the sleeper rules were themselves found on
these weeks): 117-85 (58%), +28.6 units at one a bet, +7.4 on 73.3 at the stakes; A 25-6, B 34-36, C 58-43; locks
8-1; solo Unders 71-47; combined 16-12. Before: 103-85, +17.7, -0.0 on 69.1; A 10-6; locks 6-4. An A record of
25-6 on the weeks its rule was written from is a description, not a forecast: expect far less.

**Validation.** Smoke test 176 of 176 in the clean environment (new checks: the weights, the A rule, the level on
earlier weeks only and on the number before any level, role news). Real daily in a scratch copy, clean.

**Revert.** `config.py`: drop `beta_by_kind` (flat 0.5), `a_rule="model"`, `misfit_model=2`, `LINED_LEVEL` kinds
empty; remove the `reproject_on_news` call. Or restore `config.py`, `pipeline/` and `run.py` from commit 54f182d.

### 2026-11-09, 9 pm (the out-of-sample test written into the code before week 10 has a line; the evidence in plain text)

**What.** Nothing that chooses, grades or sizes a pick changes (the freeze holds). Four additions to how the
model is measured:
- `config.ENGINE_LIVE` (2026 week 10) splits the scoreboard and the record. `evaluate.scoreboard` returns `since`
  (the weeks from the engine's first week on, by themselves) and `grade.grade` returns `era` (the record of those
  weeks: by grade, side and market, position and week, calibration of the win chance and of the model's own
  chance, units at one a bet and at the stakes).
- The conditions of the decision register are counted by the daily: E2 and S1 on the scoreboard's weeks since the
  engine, E4 (A picks, read at 30), E5 (combined A picks over their first 20; the locks against 70%) and E6 (Over
  picks, re-read at 40) on the picks since. Each shows how far along it is and where it stands.
- The three candidates of open issue 2 are in `config.SHADOW` with their numbers fixed, and the scoreboard scores
  them on every closing line against the engine (`evaluate._shadow`). Their adoption rule is decision R6.
- `data/weekly_five.md` carries all of it in plain text (`grade._evidence_sections`): the scoreboard by week with
  the in-sample weeks marked, tiers, calibration, the shadow, the whole board with no model (how often the Over
  won each week against the book's fair chance), the record since the engine, the conditions on trial, the record
  to date by grade and by side and market, each with its likely range.
- The standing post-mortem's instructions rewritten around that file, the freeze (it measures and records, it
  changes nothing) and one entry a week. `data/cache/blend.json`, a leftover of the retired blend, removed.
- Site, Track record: the "Against the market" verdict is read only on the weeks since the engine (until week 10
  is graded it says there is none); "Candidates in the shadow"; a new section, "Rules on trial".

**Why.** The rebuild promised an out-of-sample test on weeks 10 to 13 and candidates "scored in the shadow", and
nothing in the code told the weeks apart or scored a candidate: both would have depended on someone remembering
to do it by hand, after seeing the results. The site's verdict line was reading a t of +1.9 from the three weeks
the weight was chosen on. And the standing post-mortem cannot read the sealed site: its run of 2026-11-09
stopped after a minute for want of the graded detail. Writing the test down before the data exist is the point.

**Evidence.** Real daily in a scratch copy (90 seconds, no flag); the weekly log and the site read on real data.
Weeks 7 to 9 (in-sample, 880 lines): book 0.6913, model 0.6876, engine 0.6845; the candidates 0.6833, 0.6836 and
0.6833. With the split moved to week 8 or 9 as a check, the weeks since and the conditions count as they should.
Smoke test 174 of 174 (five new checks: the split, each candidate on lines with a known answer, the record since
the engine, the weekly log's sections, the site).

**Rehearsed before it runs live.** The forced live grade and the daily, each on real data in a scratch clone with
this code: both clean; the first writes `data/settled.csv` (617 bets settled on the official count). No pick was
logged for Monday night's game of week 9, so the first live run of the new grader is Tuesday's daily. The ticker
run in progress predated the hand-over step, so the next run was started by hand (see the pitfalls).

**Revert.** Remove `ENGINE_LIVE` and `SHADOW` and the blocks that read them; no pick is affected either way.

### 2026-11-09, 7 pm (the test on GitHub had been failing for a week, unread)

**What.** `PyYAML` and `scipy` added to `requirements.txt`, pinned. The smoke test now reads every import in the
code and in itself and fails when a library is not in that file. The Test workflow also runs when
`requirements.txt`, a workflow file, `tools/` or `docs/index.html` changes. Protocol step 7 added: after a push,
read the Test workflow's result.

**Why.** Checking the rebuild's push, the Test workflow turned out to have failed on every push since 2026-11-03
(runs 50 to 79): `ModuleNotFoundError: No module named 'yaml'`. The smoke test has parsed the workflow files with
PyYAML since 2026-11-02, the library was never in `requirements.txt`, and it is installed on every machine the
test had been run on by hand, so it passed there. The pipeline itself never imports it, which is why the ticker
and the daily kept working. For a week the only run of the test on a clean machine was red and nobody read it;
the rebuild was pushed under the same red check (its code had passed the test locally, 168 of 168). `scipy` is
imported by the backtest since the rebuild and arrived only as a dependency of scikit-learn.

**Evidence.** Reproduced in a clean Python 3.12 environment built from `requirements.txt` alone, as the runner
does: the same error at the same line. With the two lines added: 169 of 169 in that environment.

**Revert.** None needed; removing either line turns the test red.

### 2026-11-09, night MST (the rebuild: one chance per line, the slate sized as one book, the projection judged on regulars, the memory restructured)

Owner, after the review of that evening: "Take full creative liberty in how to make this the most rigorous model
and scientifically optimal model to estimate tackle lines for the nfl, adjust the memory file as needed." Evidence
for everything below is Research round 11; each rule's revert condition is in the decision register. Live from the
first pull of week 10 (Thursday 2026-11-12); the picks of week 9 were made and are graded under the old rules.

**Pricing (`model.price_lines`, `config.ENGINE`).** One chance per line: the book's fair chance moved half of the
way to the model's own, in log-odds. Retired: the blend of the model's number with the raw line, both level
corrections, the shrink of the claim toward 50%, the 55% claim floor, the 6% and 10% return bars, the fade above a
20% return, the segment correction, the hand-weighted lock score. A pick is a line whose bet still breaks even
with the model's disagreement counted at a quarter (the cautious edge); a lean has an edge only at half and is
never staked. Grades from the cautious edge and the model's own chance; the lock score is the model's own chance.
A grades and locks are open to combined tackles again. A one-sided price is priced against the books quoting both
sides of the same line, or passed.

**Stakes (`grade.size_stakes`, `config.STAKE`).** A quarter of Kelly at the cautious chance, then the slate sized as
one book: divided for the number of picks of one kind that day, capped per game (4), per kind a day (10) and per
day (15). Every line of the same bet carries the bet's scale.

**Projection (`config.FACTORS`, `config.GBM`).** Seven factors out of the factor model (stat crew, snap trend,
run/pass mix, bye, injury report, role shift, the vacancy rule), each still an input to the corrector; the
next-man-up flag added to the corrector's inputs; the corrector's weight tested at 0.8 and kept at 0.6 once judged
on regulars; the solo share read without the stat-crew adjustment. The spread is fitted by maximum likelihood
around the out-of-sample final projection, with the new-role addition fitted too.

**Next man up.** Never a lock or an A, and an Under on a next-man-up backup expected under 60% of the snaps is not
a pick: the final projection runs 16% low on exactly those and no correction holds.

**The backtest (`pipeline/backtest.py`).** It now certifies the number the board prices with: the final projection
out of sample, a fold a season, in Poisson deviance; every factor tested each morning on the rows it moves, for
everyone and for regulars, with weeks as the unit; flags on the site when one fails or one that is out passes.
Calibration and the distribution's shape are checked around the same projection.

**Evaluation.** The scoreboard against the book's fair close on every logged line (`pipeline/evaluate.py`; Track
record, "Against the market"). A likely range on every record. A bet settles once (`data/settled.csv`). The line
log keeps the engine's read of every line (`pipeline/linelog.py`, renamed from `blend.py`). Same-game parlays are
recorded at an estimated price and flagged; parlay legs must be picks.

**Game logic on a card.** Each signal's effect is now measured on the final projection (the number rebuilt with
that signal neutral, through both models), not read off the factor model's multipliers, which the corrector mostly
overrides.

**Odds credits (`run.credit_budget`, `run.govern`).** Before each pull the rest of the month is priced and what is
worth most per credit is kept: the pull an hour before kickoff, then the Thursday and Monday looks, then Saturday
night's, then the rest, then the assists market. A look left out is marked "saved" on the site, which also warns
when credits are short.

**Site.** Cards, the "Why" box, the legend and the glossary rewritten around the win chance, the cautious edge and
the stake; the Model check tab shows the fold-by-fold final projection and the daily factor tests.

**Memory.** This file rebuilt as the current specification plus registers; the history moved unchanged to
MODEL_LOG_ARCHIVE.md; the Patch log tab reads both (and now shows research rounds 8 to 10, which its parser had
been skipping). `tools/replay_five.py` rewritten to run the live functions with the clock set to each pull; the
site's "replayed under the current rules" block was re-run with it for weeks 7 to 9.

**Corrected along the way.** The corrector weight was first raised to 0.8 on every defender's score and put back to
0.6 when the test was restricted to regulars. The replay crashed on a pull with nothing priceable (a missing
column); fixed with a check. Stakes on a second line of the same bet could exceed that line's own sizing; fixed.

**Validation.** Smoke test 168 of 168. Real daily in a scratch copy: two minutes, no flag. Replay of weeks 7 to 9:
103-85 (55%), +17.7 units at one unit a bet, -0.0 on 69.1 units at the stakes, locks 6-4, A 10-6; as bet those
weeks were 200-183, +0.1 units. In-sample for the pricing weight; see the table in Research round 11.

**Revert.** Whole: restore `config.py`, `pipeline/` and `docs/index.html` from commit 35a5f13. Piecewise: by the
decision register. Frozen until 2026-12-08 either way, unless a defect is found.

## Ideas backlog

Never tested; each with what would justify it. Anything tested and dropped is in the rejected register above.

- **Play-by-play opportunity model with participation data** (round 1; backlog): tackles per opponent play while on the field, split run/pass, and man-coverage share for corners; needs nflverse participation data published for 2026 again.
- **Two-season player prior** (round 1): weighted by games, instead of last season only; listed with the avenues that need data not loaded yet.
- **Solo-share crews with multi-season venue pooling** (round 1): with neutral-site handling; the crew is unknown overseas.
- **Neutral-site solo lines as C grade or skipped** (backlog): the crew is unknown there; needs a count of such games.
- **Alternate tackle lines** (round 8; backlog): first to test; pull closing lines for two or three weeks and run the blind-board test; double the credit cost per game.
- **Sacks market** (round 8): third to test, from PFR pressures; build only where a bias shows in two or three weeks of closing lines.
- **Receptions market** (round 8): worth a closing-line pull to measure, not worth a model before that.
- **Role-change signal and role flags the book may be slow on** (backlog; round 10): signal 0-3 so far, judge at 30 picks; flags watched until any flag reaches 30 lines.
- **A corrector for solo tackles** (backlog): justified if the solo-line record by grade lags the combined-line record.
- **No price for a questionable player with a Friday "did not participate"** (backlog): needs the daily report timing, which nflverse does not carry.
- **Rain by measured precipitation** (backlog; round 7): Open-Meteo ERA5 archive, mm per game hour at each stadium, to test real downpours separately from drizzle; the API refused requests on the day.
- **Line-level calibration for low lines** ("Why the Overs miss"): on lines of 2.5 or less overs hit 34-36% against a model 45% and a market 51%; pending more weeks.
- **Outside trigger for the scheduler** (changelog 2026-11-03; open issues C2): a cron service or heartbeat that starts a run when none has committed; needs a token the owner would create.
- **Per-pull count of unmatched defensive injury listings** (risk pass): noted as on the backlog.
- **A depth chart read the same morning for the next man up** (round 11): the projection does not know which backup takes a vacated starter's snaps (16% low on the ones it expects under 60%); a same-day starter listing by position would say.
- **A corrector trained or weighted for regulars only** (round 11): the best corrector weight differs between regulars (0.4 to 0.7 by fold) and everyone (0.5 to 1.0); the players who get lines are a fifth of the rows it learns from.
- **A design-test command** (round 11): `backtest.walk_forward_final` and `backtest.paired` are in the code, but comparing two designs still takes a scratch script; a `run.py` command that prints the regulars' table for a set of factor switches would make the full test one line.
- **A better no-vig split** (review, A12): the proportional split is off by about a point at very short and long prices; test a power or log-odds split on the scoreboard once there are more lines at long prices.

## Known pitfalls

- **A boosted-tree model's call on one player moves with its random seed and with one more week of data.** The
  Slammer gave Nick Bolton 3.6 expected solo tackles trained before week 15, 4.4 trained a week later on the same
  inputs, and 4.0 to 4.25 under other seeds; over four weeks only 18 of the 45 lines it graded A under some seed
  were A under all five (2026-12-22). Before trusting a grade from such a model, refit it under several seeds and
  count how many calls survive.
- **A history built from stat rows skips the games a player made no tackle.** nflverse's weekly stats have no row
  for a defender who played and made no tackle; 7,879 such player-games since 2022 (29% of the snaps on average).
  Count games from the snap counts and fill the tackles with zero.
- **Nobody forecasts the plays a defence will face.** The best fit misses by 7.5 plays a game; the league average
  misses by 7.7. Price that miss into every chance; never treat a game script as known.

- **Best price across books flatters a backtest.** Taking the best Over and the best Under across books lifted the
  Slammer's test returns by 2 to 4 points a bet (2026-12-21). Score a study at one book's own line and price
  (DraftKings), the book the picks are mostly taken at.

- Codespaces secrets are invisible to Actions. Only Actions secrets work.
- A library the pipeline imports must be in requirements.txt; the runner installs only that file (the seal step
  failed on `cryptography`, 2026-11-02). A step that protects published output must stop the publish when it fails.
  The same holds for a library only the test imports: `PyYAML` was missing from 2026-11-03 to 2026-11-09. The smoke
  test now checks every import against the file.
- **Measure a pitch before building it.** Two of six ideas given to the owner as likely gains were wrong once
  measured (2026-11-09): "the model leans Under, fix its level" (on solo the model was high, not low, in two weeks
  of three) and "we lose to the close, bet later" (the logged price beat the closing price). Say what is measured
  and what is a guess when proposing.
- **A book's line for a name is not always that player's line.** theScore posted a linebacker's numbers under "Sam
  Williams" two weeks running; the model matched a lineman and called it 98%. A line far outside a player's range
  that only one book posts is a data question before it is an edge.
- **A verdict read on the weeks a rule was chosen on is not a verdict.** The site's "Against the market" line read
  a t of +1.9 from weeks 7 to 9, the weeks the engine's weight was fitted on. A split that is only in the log's
  prose gets forgotten the first good week: it is in the code now (`config.ENGINE_LIVE`), and the candidates'
  numbers are fixed before their test (`config.SHADOW`).
- **Why another session failed is in its transcript, not in its task's record.** This file said for a day that the
  standing post-mortem had no repository attached; its run shows a checkout and a different cause (the evidence it
  was sent to read is sealed on the site). Read the run before writing the reason down.
- **A run in progress keeps the workflow file it started with.** The hand-over step ("a run that ends starts the
  next") was pushed at 5:05 pm on 2026-11-09 while a ticker run that began at 2:38 pm was beating: that run could
  not hand over, and its successor was started by hand at 7:31 pm. A change to a workflow is live only from the
  next run that starts; after one, check that a run started since.
- **Site tables do not wrap** (cells are `nowrap`): a column of sentences pushes the rest off the screen. Rows of
  prose go in the stacked list (`.trials`), not in a table.
- **A test that passes by hand is not the gate; the run on the clean machine is.** The Test workflow failed on every
  push for a week (2026-11-03 to 2026-11-09) while the same test passed wherever it was run by hand, and nobody
  opened the red check. After every push, read the workflow's result (protocol step 7).
- A colon inside a workflow step name breaks the YAML, and GitHub then reports the workflow as having no triggers:
  every schedule and manual run stops without an error anywhere visible. The smoke test now parses every workflow
  file (found 2026-11-02 after the seal step was added; about three hours of pulls lost).
- A pick or parlay handed to the owner must come from the pricer's output (claimed chance, return, pick), never
  from the raw model chance: the segment correction and the bars are the difference between a play and a pass.
- Two feeds that both print a player's name do not print the same name (PFR "Cameron Lewis", league "Cam Lewis").
  Join by id wherever one exists; a name join silently drops the player and the model prices him blind.
- A game's plays faced cannot be forecast beyond the spread (correlation 0.15, residual 7.7 plays on 50). It is the
  largest explainable cause of misses and is noise to the model; do not spend another round on pace features.
- Open-Meteo's free APIs share a daily request limit per network; from this machine's network the limit can already
  be spent by others. Cache every response and treat a refusal as "try tomorrow", not as no data.
- A slate with several kickoff waves (Sunday noon, 2 pm, 6 pm Edmonton) needs pulls up to the last wave; a schedule that stops at the first wave prices the late games on stale lines.
- A week's hit rate is the market's base rate plus our lift. Judge a kind of pick on lift against every closing
  line of that kind (the luck check), never on the record alone: in week 7 every kind of pick hit at exactly the
  board's rate, and the record looked like skill. The segment correction learns hit rates, so after a week of
  board-wide drift it is partly learning the drift; read it beside the luck table.
- The Plays tab is the current board. Anything settled (a parlay whose games are over, a graded pick) belongs to
  the Track record tab only; a weekly file rendered whole will show last Thursday's bet on Saturday.
- A side table that only has a row when the player recorded something (PFR advanced defence, any "box score of
  events" table) conditions on the outcome. Merge it onto the full list of games played before computing any
  ratio from it, and treat a missing row as unknown, not zero. Research round 5's pressure factor was born of
  this and died in the backtest.
- Outside feeds carry their own vocabulary: ESPN's team codes (WSH, LAR, JAC) and statuses ("Injured Reserve",
  "Suspension", and "Active" for a player with a note who plays) must be translated before a merge, and an
  outside status may only raise severity, never lower it, because the two reports are not written at the same time.
- FantasyPros' projection pages embed only the top ten players per position; the full table needs their API key.
  The cross-check covers the high-volume names (the ones with lines) and no one else; do not read a blank as
  "the consensus disagrees".
- `el()` on the site must skip `undefined`/`null`/`false` attribute values: `setAttribute("open", undefined)` writes
  the string "undefined", which is truthy for a boolean attribute.
- A pick's claimed probability is biased upward by the act of picking (the biggest disagreements with the market
  are chosen, and the biggest disagreements are mostly error). Judge claims on hit rates after selection, and keep
  "expected return" as a threshold, not a confidence source.
- Anything priced hours after the morning run must re-read what can change in hours: the injury report (done),
  and ideally the depth chart. A cached projection is a cached status.
- A statistic that is priced must be validated on its own. Solo lines were half the picks and the solo side had
  no backtest row and no dispersion of its own until 2026-10-30.
- An Over "fading" a low game is not a signal. A low game predicts lower (the regression table says so); only the
  Under after a big game in a settled role has evidence behind it.
- A season average is only evidence about a player's current role, and a per-game base can only shade it. The
  per-snap base (round 4) is what lets the model say what a player does when his snaps change.
- A season average is only evidence about a player's current role. When his snap share just jumped (trade, injury
  ahead of him, a benching behind him), every history-based number (average, outlier test, consistency) describes
  someone else. Check the role before trusting the log; the week 8 Thursday post-mortem is the case study.
- GitHub disables scheduled workflows in a public repo after 60 days without a push, and a plain push does not
  re-enable them (only the Actions tab, the API, or a commit that edits the cron line does). The daily run log
  commit and `keepalive.yml` exist for this; do not remove them as "noise". Pushes made with the job's own token
  never trigger other workflows, so the bot's commits cannot re-enable anything themselves.
- GitHub did not register the scheduled workflows on the first push to the empty repo; a second push to the
  workflow files fixed it.
- Cron times are UTC. Alberta does NOT leave daylight time on 2026-11-01: the province moved to permanent UTC-6
  ("Alberta Time", in tzdata 2026e as "CST"). Pull slots are defined in Edmonton local time through zoneinfo, so no
  cron changes; `run.py` guards against a runner with stale zone data by pinning UTC-6 if the zone disagrees. The
  daily job at 11:15 UTC stays 5:15 am all year.
- The Odds API has no Alberta-specific feeds. Canadian feeds are Ontario-facing; prices at a book's Alberta site
  can differ. Empty responses cost nothing; every 10 named bookmakers cost as much as one region.
- The events feed lists games two weeks out. Never pull "all upcoming" without a window.
- pandas 3: `groupby(...).apply(f)` no longer passes the grouping columns to `f`; use `.agg`.
- Duplicate player names within a week (two "Mack Wilson"-type cases) break `.map` on a name index; dedupe first.
- Neutral-site games (international) are flagged `NEUTRAL` and get crew factor 1.0.
- Two jobs can run at the same moment despite the shared concurrency group when they are queued within seconds
  of each other; the second one's rebase then conflicts on generated files and its work is lost. The save step now
  keeps the job's own version of conflicting files and retries; the daily cron sits at 11:15 UTC, off the
  half-hour the pull job uses.
- GitHub scheduled runs can stall for hours: on Saturday 2026-10-31 the half-hourly pull job did not run between
  8:38 and 10:33 am, so the 9 am pull was fired by hand. The job now has a second cron on the quarter hours; slots
  are served once, so the two never double-pull. If both stall, run "Pull tackle lines" by hand from the Actions
  tab: a late run still serves every unserved slot.
- GitHub scheduled runs drift by up to half an hour and some are skipped; a job that keys off "is it 5:30 now"
  misses slots. Key off "has the 5:30 slot been served" instead.
- The smoke test copies the repo into a temp dir; it must skip live data (`data/odds/<season>`, `data/picks.csv`,
  `data/cache`, `data/parlays.csv`, `data/retro_five.json`, `docs/data/*.json`) or the synthetic run appends to real
  picks and parlays and the checks fail (fixed 2026-10-26; recurred when parlays.csv first appeared). Any new live
  data file must be added to that list. Also: chain a push on the test's exit code, never on a grep of its output.
- The daily job runs at 7:30 am Eastern; Sunday's box scores are in nflverse by then, Monday night's are graded
  Tuesday.
- Never run two pipeline processes at once on one machine: the corrector's thread pools oversubscribe the cores
  and both crawl (a 50 s smoke test and an 80 s replay both hit a 10-minute limit when run together).
- A replay must build everything (shrink weight, dispersion, level scale, corrector) from games before the
  replayed week. Training on "all finished games" silently includes the week under test once it is graded.
- Any second model must be reported walk-forward (trained on earlier seasons, scored on the latest). In-sample
  numbers for a boosted model are 3x the honest ones.
- The Odds API historical endpoint (`/v4/historical/...`) is a paid-tier feature: the key in use gets 401 there,
  with nothing charged. A past week can only be replayed for a market that was pulled live at the time, so a
  new market's record starts the week it is added to `ODDS_MARKETS`.
- Judge a projection piece on level-matched miss (`mae_cal`) before raw miss. The team-budget factor cut raw
  miss by 0.013 and level-matched miss by 0.0007: it had lowered the level by 4%, which the backtest's level
  calibration already does, and live it would have pinned at its clip because the projection frame holds more
  bench players than a box score. A factor whose mean is not 1 is a level change until proven otherwise.
- A profitable record on one market is not selection skill until the whole board is tested blind: every solo
  Under at the close made +21% per bet in weeks 7 and 8 with no model at all. Compare each kind of pick with the
  blind board before crediting the model (lift), and expect a market-level mispricing to be corrected by the
  books without notice.
- Count a pick once per player, market and side when judging a grade: the same pick logged at DraftKings and theScore
  Bet doubles its weight in a record (week 9's A grades read 10-9 with duplicates, 9-6 without).
- The weekly injury report drops a player once he goes on injured reserve, and ESPN's feed does not always carry him:
  read the league's weekly roster status too (2026 week 9: Edmunds, on IR since week 7, was priced as active).
- A football read that explains a player's past is not a prediction: test it against his own season rate, out of
  sample. Press-man corners have low tackle averages, and those averages regress up, not down.
- A model-vs-line disagreement has a ceiling: past about a tackle (combined model more than 1.0 over the line, a solo
  line more than a tackle above his season median) the book usually knows a role change the history does not show,
  and the signal turns into a coin flip (9-11, 17-16). Any new "model disagrees with the line" signal needs its
  outer limit tested, not just its inner one.
- Count one bet per player x market x side in every record and calibration: the same pick logs at two books and two
  lines. Measure a correction against the claim before the correction. The board is each game's latest pull, never
  the last price of every line ever seen. Join box scores on team and name (norm_name strips Jr/II). One solo
  definition across the model, the grader and the books (official: solo + tackle with assist). Never take a median
  of American odds. A failing step must not stop the steps after it. A stat whose recording drifts across seasons
  (nflverse's tackle with assist: 16% of official solo in 2023, 2% in 2026) must not be pooled into a training series:
  train on the stable part, adjust to the settled count with the current season's rate.
- The week is the unit of evidence: picks in one week share a shock of about 6.5 points of hit rate, so a count of
  picks overstates what is known by a factor of two to three, and a correction with a short memory fits the shock.
- A line is not a mean: the same line at -190 and at +150 says different things. Anything that uses the line as a
  number must use the price with it (the market-implied mean).
- A factor "proved" on synthetic data with the effect planted is not proved; and a difference in average miss in
  the fourth decimal is not a finding without its standard error over season-weeks.
- GitHub's scheduler can drop every scheduled run for half a day: nothing may depend on it alone.
- Two probabilities live on each line: the pricer's (`model_over`, shrunk toward the market by PROB_SHRINK) and the
  claim (shrunk toward 50% by CLAIM_SHRINK, plus the segment correction). The return bars used the first, so a pick
  could clear 6% while its claim did not beat the price. Any bar on "edge" must be checked at the claim.
- A filter that "agrees with the pricer" can select against a model signal: the pricer's EV leans on the book's line,
  so inside the combined-Over sleeper band the +EV rows went 7-10 while the band went 35-21. Test a signal on the
  model's own number before adding the pricer's return as a second condition.
- `picks.csv` gains columns over time (`uncertain` added 2026-10-27); older rows read back as empty, so every use
  of a newer column must `fillna` a neutral value.
- **Judge a projection change on the players who get lines.** The corrector weight of 0.8 beat 0.6 for every defender
  (t -4.5) and was no better for regulars, worse on one fold: the gain was all on part-timers no book prices. It was
  adopted and put back within the night (2026-11-09). The full test reports regulars first.
- **The rows a factor moves are found before the two variants are brought to the same level.** After level-matching
  every row differs a little and a "touched rows" test silently becomes an all-rows test (the first version of the
  daily factor table, 2026-11-09).
- **A board on which nothing can be priced still needs every column** the log, the sizing and the site read: a pull
  of one-sided prices only crashed the pick log in the replay of week 8 (2026-11-09). The smoke test now prices one.
- **A replay with today's code carries today's level fixes.** The rebuilt solo numbers scored worse than the logged
  ones on weeks 7 to 9 mostly because the official-count factor (2.4%) was not in the old ones; compare like with
  like before reading a difference.
- **A pick has several lines.** A stake sized for the bet's best line must not be shown on its other lines, and the
  caps must hold whichever line is taken (2026-11-09).
- **A slot at a fixed local hour drifts against kickoffs when only one side changes its clocks.** Since 2026-11-01 the
  early Sunday games kick off at noon Edmonton, so the "10 am look that ties with the pre-kickoff pull" became a
  second full pull an hour earlier, before the inactives are out (about 28 credits a Sunday).
- **The Patch log is parsed from this file's headings.** Its research block stopped at "Standing watch", so rounds 8
  to 10 were never shown. When a file's layout is a parser's input, check the count per kind after moving sections.
- **Rule 0 holds for what chooses and grades a pick, not for the stake.** At an absurd disagreement (model 90%, book
  30%) the Kelly fraction rises a hair as the price shortens, because the bet gets less volatile faster than its
  edge shrinks. The smoke test checks the cautious edge and the grade over the whole grid.
- `itertuples` renames a column whose name starts with an underscore; the site's JSON keeps four decimals, so a test
  that recomputes a number from its parts needs that tolerance.
- **A summary written by a helper is checked against its source before it enters this file.** The rejected register
  was compiled by a subagent from the archive; nine figures spot-checked against the text, all matched.

- **A test that cannot fail tests nothing.** The synthetic board had combined and assists lines only, so every
  solo-only card flag passed "where they apply" by never applying, and the A-grade check still tested the rule
  replaced a day earlier, passing because every synthetic A happened to clear the old bar too (2026-11-10). When a
  rule changes, read the check that names it; when a feature is per market, the synthetic board needs that market.
- **A level read on three weeks is those three weeks.** The lined-player level was 1.03 from weeks 7 to 9 and 1.01
  once weeks 2 to 6 were in. A walk-forward statistic says how many weeks feed it, in the log line that prints it.
- **Found on three weeks, checked on six.** Of six candidates written down from weeks 7 to 9, two held on weeks
  1 to 6 at nearly full size, two held only through the first, one was weak alone and one reversed (75-47 to
  36-45). A pattern from three weeks is a coin until other weeks agree.
- A DataFrame column named `level` cannot be read as an attribute (`df.level`, `groupby(...).level`): use brackets.
- **A replay of a past week must not read anything dated after it.** `upcoming_rows` took each offence's latest
  starters of the season, which for a past week is the future (2026-11-10). Small here; the habit is to filter by
  week wherever a frame holds the whole season.
- **A good year for a side is not a good model.** In 2025 every solo Under at the best closing price returned
  +10.8% with no model at all. A record on a season is read against that season's board, and the best price
  across three books is not the price one bettor gets.
- **When a number is supposed to rank picks, check that it ranks them.** The cautious edge set B against C and the
  size of every stake for a day and a half on three weeks of closing lines (37-25 against 31-20). On 21 weeks it
  ranked nothing. Before a number sets a grade or a stake, the record by its buckets is read on weeks it was not
  chosen on, and again whenever more weeks arrive.
- **A solo line is settled on the official count, and an audit must use it too.** The history frame's `solo` is
  nflverse's plain solo, the series the model trains on; the books and the grading settle on `solo_off` (solo plus
  tackle with assist), which is higher in 15% of player-games. The first pass of the bias audit (2026-11-11) used
  `solo` and showed every solo Under five points better than it is, and a model 0.33 tackles too high that is in
  fact 0.02 too high. Check any new frame against the graded picks before reading it (`tools/bias_audit.py` does).
- **A clock change moves every cut-off written in local hours.** Alberta went to UTC-6 all year on 2026-11-01; the
  Slate filter's noon cut had assumed UTC-7 and filed the noon games under "Afternoon" for two weeks before anyone
  noticed. When the offset changes, search the site and `run.py` for hours written as local times.
- **A copy of a pick goes stale.** My board stored a pick's grade when it was added; grades move between pulls until
  kickoff, so the board disagreed with the Plays tab. Anything copied from the board into the browser follows the
  board until the game starts.
- **Never chain a push after the smoke test without stopping on its result.** On 2026-11-15 a commit was pushed with a
  failing check because the test and the push ran in one command that did not test the exit code. Run the test, read
  "ALL CHECKS PASSED", then commit and push.
- **A style written for a table reaches the tables inside it.** `table.x td` matches every cell of any table
  nested in a cell of `x` (a card opened inside the one-line list): write list styles with child selectors
  (`table.x > tbody > tr > td`). A class name shared with a general style (`warn`, `live`) picks that style up too.
- **Chromium keeps the layout of a closed dropdown.** `getBoundingClientRect` has a size inside a closed
  `<details>`; a test that asks "is it visible" must use `checkVisibility()`.
- **Two copies that each "win a tie" overwrite each other for ever.** A sync that lets this device win when two
  changes carry the same time writes its version, the other device writes its own back, and so on. Break ties on the
  content, not on who is asking, and leave out of the comparison whatever each device recomputes for itself.
- **A replay shown on the site is a file, and a file goes stale.** `data/retro_five.json` and
  `data/replay_seasons.json` are written by hand-run tools, not by the daily. After any change to a pick rule, a
  grade or a stake, re-run them before the push, or the Track record tab reports the previous rules' replay.
- **Encrypted files do not compress, and a cache that stores the answer after the wait is no cache for callers that
  arrive together.** The sealed site sent 7.6 MB on every visit because the files were encrypted as plain JSON
  (gzip before sealing: a tenth), and nine files asking for the same key at once each derived it (store the
  promise, not the result). Both were invisible on a computer and 5 to 10 seconds on a phone (2026-11-16).
- **A page and the file format it reads change in two pushes.** The pipeline writes the data files on its own
  schedule, so a page must read both the old and the new format before the writer changes, and a revert goes in
  the other order.
- **The pull slots follow the weekday, not the schedule.** A game on a day without fixed slots (a holiday Wednesday
  or Friday, a late-season Saturday) gets only the pull an hour before it unless `run.slots_on` is given the games
  (2026-11-24, Thanksgiving week).
- **NHL.com's API cannot be read from a browser.** api-web.nhle.com sends no CORS header; a page must use ESPN's NHL
  feed (or a server). Alberta's fixed UTC-6 needs `Etc/GMT+6` on every page: Chromium's zone data still shows
  America/Edmonton an hour behind (2026-11-23, the NHL page first showed 6:30 pm games at 5:30).
- **A row of the board has one `side`, and it is the pricing engine's.** `bets.json` rows carry `side` and `pick`
  for the engine's side of the line and `sleeper` for the sleeper's, which can be the other one. Anything built from
  a sleeper (a button, a link, a key) must name the sleeper's side itself; "+ My board" on a sleeper added the
  engine's side until 2026-11-16.
- **A line barred as a pick is still in every score that reads the line log.** The misfit guard kept theScore's
  "Sam Williams" off the board, and the scoreboard still scored his lines against the wrong player's box score
  (2026-11-16). A guard on picks must be applied, or deliberately not, in every measurement too.
- **A test that reads the clock can pass one day and fail the next.** The smoke test's record only had picks in it
  when its ticker beat happened to land in the hour the daily is due (it did on 2026-11-26, not on Monday
  2026-11-30 at 6 am UTC), so the browser test opened an empty Track record and crashed. The smoke test now runs the
  daily itself when the ticker did not. A test's data must not depend on when it runs.
- **Replays run side by side starve each other unless each is held to one thread.** On 2026-11-30 three
  `season_test.py` runs at once on the container's four cores sat at their first week for two hours and were killed
  (each process's arithmetic library takes every core, so twelve threads fight for four). One at a time a week takes
  under five minutes. Run them together only with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`, which
  ran all three seasons in 17 minutes, and log with `python -u` rather than piping through `tail`, which shows nothing
  until the end and hides a stall.
- **A browser test that reads a card's `innerText` inside a closed `<details>` gets nothing.** Chromium returns an
  empty string for text it does not render, so a settled parlay in the folded "Settled" group read as missing
  (2026-12-01). Read `textContent`, or open the fold first; the same goes for a column a phone's width hides.
- **A grid of `1fr` columns grows to its widest label.** `1fr` has a minimum of the content's width, so a tab bar of six
  columns fit locally and overflowed on GitHub's Chromium, whose fonts are wider (2026-12-30). Use `minmax(0, 1fr)`,
  and test a layout change with a wide fallback font before pushing.
- **The site's `table(headers, rows)` takes each header as `[label, class]`.** A plain string is destructured
  letter by letter, so a header "Leg" shows as "L" with the class "e" (2026-12-30, the Alt lines tab's first draft);
  and `el()` does not flatten an array child, so a conditional `[a, b]` prints "[object HTMLElement]". Pass
  `[["Leg"], ["Kick", "cls"]]` and spread conditional children with `...(x ? [a, b] : [])`.
- **pandas' `itertuples` renames a column that starts with an underscore.** A merged price column `_dk` came out as
  `_7` and the whole Alt lines step was skipped (2026-12-30, caught by the smoke test). Name working columns without a
  leading underscore when rows are read with `itertuples`, or use `getattr(r, name)` only on safe names.
