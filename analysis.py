
import pandas as pd

stats = pd.read_csv("/Users/christiancabello/Desktop/USC/Sports Case Comp/2023-2024_combined_stats.csv")

### SIXTH-MAN ELIGIBILITY: ALL GAMES ###

away_lineup_columns = ["a1", "a2", "a3", "a4", "a5"]
home_lineup_columns = ["h1", "h2", "h3", "h4", "h5"]
lineup_columns = away_lineup_columns + home_lineup_columns


def get_opening_lineup(game_data):
    """
    Definition: Finds the row that contains the lineups at the opening tip.

    Takes:
        game_data (pd.DataFrame): Play-by-play rows for one game.

    Returns:
        pd.Series: The first-period row at 12:00 remaining and 0:00 elapsed.
    """
    opening_rows = game_data[
        (game_data["period"] == 1)
        & (game_data["remaining_time"] == "0:12:00")
        & (game_data["elapsed"] == "0:00:00")
    ]
    return opening_rows.iloc[0]


def get_team_abbreviation(game_data, team_players):
    """
    Definition: Determines a lineup group's team abbreviation from player events.

    Takes:
        game_data (pd.DataFrame): Play-by-play rows for one game.
        team_players (set): Players appearing for one side of that game.

    Returns:
        str: The most common team abbreviation associated with those players.
    """
    player_events = game_data[game_data["player"].isin(team_players)]
    return player_events["team"].dropna().mode().iloc[0]


def create_game_player_records(game_data):
    """
    Definition: Creates one player-level record for each player in a game's lineups.

    Takes:
        game_data (pd.DataFrame): Play-by-play rows for one game.

    Returns:
        list[dict]: Records containing game ID, team, player, and starter status.
    """
    opening_lineup = get_opening_lineup(game_data)

    away_starters = set(opening_lineup[away_lineup_columns].dropna())
    home_starters = set(opening_lineup[home_lineup_columns].dropna())
    away_players = set(game_data[away_lineup_columns].stack().dropna())
    home_players = set(game_data[home_lineup_columns].stack().dropna())

    away_team = get_team_abbreviation(game_data, away_players)
    home_team = get_team_abbreviation(game_data, home_players)
    game_id = game_data["game_id"].iloc[0]
    game_player_records = []

    for player in away_players:
        game_player_records.append(
            {
                "game_id": game_id,
                "team": away_team,
                "player": player,
                "started": int(player in away_starters),
            }
        )

    for player in home_players:
        game_player_records.append(
            {
                "game_id": game_id,
                "team": home_team,
                "player": player,
                "started": int(player in home_starters),
            }
        )

    return game_player_records


# Process every distinct game in the same order they appear in the CSV.
all_game_player_records = []

# Grouping once is more efficient than filtering the full dataset once per game.
for game_id, game_data in stats.groupby("game_id", sort=False):
    game_player_records = create_game_player_records(game_data)
    all_game_player_records.extend(game_player_records)

player_games = pd.DataFrame(all_game_player_records)

# Aggregate player-game records into an eligibility summary.
player_summary = (
    player_games.groupby(["team", "player"], as_index=False)
    .agg(games_played=("game_id", "nunique"), starts=("started", "sum"))
    .sort_values(["team", "player"])
    .reset_index(drop=True)
)
player_summary["start_rate"] = player_summary["starts"] / player_summary["games_played"]
player_summary["sixth_man_eligible"] = player_summary["start_rate"] < 0.5

print("\nPlayer eligibility DataFrame:")
print(player_summary)

