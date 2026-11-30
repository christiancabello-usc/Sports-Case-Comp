# Sports Case Comp

Analysis workspace for the USC Sports Data Analytics Competition case, **The Sixth Man Advantage**. The project uses NBA 2023–24 play-by-play data to identify reserve players and calculate a transparent Sixth Man eligibility measure based on each player's starting rate.

## Files

| File | Description |
| --- | --- |
| `2023-2024_combined_stats.csv` | Source NBA play-by-play dataset for the 2023–24 season. It contains lineup fields, game context, events, players, and team information used in the analysis. This large source file remains local and is excluded from the repository. |
| `analysis.py` | Python analysis script. It reconstructs opening lineups for every game, creates player-game records, and produces a player-level summary with games played, starts, start rate, and Sixth Man eligibility. |
| `codex.md` | Written log of the early project discussion, including prompt interpretation and initial analytical decisions. |
| `README.md` | Project overview and file guide. |

## Eligibility definition

For this project, a player is considered Sixth Man eligible when their starting rate is below 50%:

```text
start_rate = starts / games_played
sixth_man_eligible = start_rate < 0.5
```

Both `games_played` and `starts` are calculated only from the provided play-by-play dataset. A player is counted as having played in a game when they appear in any lineup field; a start is assigned when they appear in the opening lineup at the start of the first period.

## Run the analysis

Install pandas, then run:

```bash
python3 analysis.py
```
