"""Build only the game-tracks table, for a fast retry loop.

The full prepare_data.py rebuilds every dashboard table, which takes a
while. This reuses the tables that already exist and only produces
dashboard/data/game_tracks.parquet.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "dashboard" / "data"

if not (DATA / "players.csv").is_file():
    raise FileNotFoundError(
        "Run this from the project root, next to the data folder. "
        "Looked in: " + str(DATA)
    )

years = [2023, 2024, 2025]
SAMPLE_EVERY = 5

players = pd.read_csv(DATA / "players.csv",
                      usecols=["nfl_id", "display_name", "draft_year", "nfl_position"])

print("reading player_play positions")
positions = pd.read_csv(
    DATA / "player_play.csv",
    usecols=["game_id", "play_id", "nfl_id", "lined_up_position",
             "play_nullified_by_penalty"],
)
for column in ["lined_up_position", "play_nullified_by_penalty"]:
    positions[column] = positions[column].str.strip()
positions = positions[
    (positions["play_nullified_by_penalty"] == "N")
    & positions["lined_up_position"].notna()
    & (positions["lined_up_position"] != "")
].drop_duplicates(subset=["game_id", "play_id", "nfl_id"])
print("  positions rows:", len(positions))

parts = []
for year in years:
    print("reading game tracking", year)
    kept = 0
    for chunk in pd.read_csv(
        DATA / f"game_tracking_{year}.csv",
        usecols=["game_id", "play_id", "nfl_id", "time", "event", "x", "y", "s"],
        chunksize=2_000_000,
        dtype={"game_id": "int64"},
    ):
        chunk = chunk.dropna(subset=["x", "y"])
        chunk = chunk.merge(
            positions[["game_id", "play_id", "nfl_id", "lined_up_position"]],
            on=["game_id", "play_id", "nfl_id"], how="inner",
        )
        if chunk.empty:
            continue
        # Season comes from the file, not the timestamp: the 2023 file
        # includes January 2024 games.
        chunk["season"] = year
        chunk["frame_index"] = chunk.groupby(
            ["game_id", "play_id", "nfl_id"]
        ).cumcount()
        chunk = chunk[chunk["frame_index"] % SAMPLE_EVERY == 0]
        kept += len(chunk)
        parts.append(chunk)
    print("  kept frames:", kept)

game = pd.concat(parts, ignore_index=True)
del parts

game = game.merge(players, on="nfl_id", how="left")
game["season"] = game["season"].astype("int16")
game["x"] = game["x"].round(2).astype("float32")
game["y"] = game["y"].round(2).astype("float32")
game["s"] = game["s"].round(2).astype("float32")
game = game.dropna(subset=["display_name", "x", "y"])
game = game.sort_values(["nfl_id", "game_id", "play_id", "frame_index"])

columns = ["season", "game_id", "play_id", "nfl_id", "display_name",
           "nfl_position", "lined_up_position", "frame_index", "event",
           "x", "y", "s"]
OUT.mkdir(parents=True, exist_ok=True)
game[columns].to_parquet(OUT / "game_tracks.parquet", compression="zstd",
                         index=False)
print("game_tracks.parquet written:", len(game), "rows")
print("players:", game["nfl_id"].nunique())
print("positions:", sorted(game["lined_up_position"].unique()))
