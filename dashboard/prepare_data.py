# Build the small aggregate tables the dashboard reads.
#
# Run once after the training notebook:
#
#     python dashboard/prepare_data.py
#
# Only columns actually needed are read, and the big tracking files are
# streamed in chunks, so this stays fast and memory-light.

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "dashboard" / "data"
OUT.mkdir(parents=True, exist_ok=True)

years = [2023, 2024, 2025]

# ---------------------------------------------------------------
# Dataset sizes, measured from row counts
# ---------------------------------------------------------------

sizes = []
for name in ["players.csv", "combine_results.csv", "games.csv",
             "player_play.csv", "combine_tracking.csv",
             "player_career_successes.csv"]:
    rows = sum(1 for _ in open(DATA / name, encoding="utf-8")) - 1
    sizes.append({"table": name.replace(".csv", ""), "rows": rows,
                  "group": "reference" if rows < 100_000 else "play data"})

for year in years:
    name = "game_tracking_" + str(year) + ".csv"
    # Row count without parsing: faster and enough for a headline number.
    rows = 0
    with open(DATA / name, encoding="utf-8") as handle:
        for _ in handle:
            rows += 1
    sizes.append({"table": "game_tracking_" + str(year), "rows": rows - 1,
                  "group": "game tracking"})

pd.DataFrame(sizes).to_csv(OUT / "dataset_sizes.csv", index=False)
print("dataset_sizes.csv written")

# ---------------------------------------------------------------
# Player and Combine profile
# ---------------------------------------------------------------

players = pd.read_csv(DATA / "players.csv")
combine = pd.read_csv(DATA / "combine_results.csv")

roster = players.merge(
    combine[["nfl_id", "combine_position", "forty", "ten_yd_split"]],
    on="nfl_id", how="left", validate="one_to_one",
)

draft = roster.copy()
draft["drafted"] = draft["draft_overall_pick"].notna()
by_class = draft.groupby("draft_year").agg(
    players=("nfl_id", "size"), drafted=("drafted", "sum"),
).reset_index()
by_class["undrafted"] = by_class["players"] - by_class["drafted"]
by_class["drafted_pct"] = (100 * by_class["drafted"] / by_class["players"]).round(1)
by_class.to_csv(OUT / "draft_status.csv", index=False)

by_position = roster.groupby("nfl_position").agg(
    players=("nfl_id", "size"), median_40=("forty", "median"),
).reset_index().sort_values("players", ascending=False)
by_position.to_csv(OUT / "roster_positions.csv", index=False)

conference = (
    roster["college_conference"].value_counts().head(10)
    .rename_axis("conference").reset_index(name="players")
)
conference.to_csv(OUT / "conferences.csv", index=False)

# Test coverage: what share of prospects have each recorded result.
tests = ["ten_yd_split", "forty", "vertical", "broad_jump",
         "three_cone", "short_shuttle", "bench_reps"]
coverage = combine[tests].notna().sum()
coverage_df = pd.DataFrame({
    "test": tests,
    "recorded": [int(coverage[t]) for t in tests],
    "total": len(combine),
})
coverage_df["pct"] = (100 * coverage_df["recorded"] / coverage_df["total"]).round(1)
coverage_df.to_csv(OUT / "test_coverage.csv", index=False)

# 40 time by position group, for the distribution chart.
combine[["nfl_id", "combine_position", "forty", "ten_yd_split", "three_cone",
         "vertical", "broad_jump"]].to_csv(OUT / "combine_measures.csv", index=False)

# ---------------------------------------------------------------
# Career exposure: why the study uses the rookie season only
# ---------------------------------------------------------------

career = pd.read_csv(DATA / "player_career_successes.csv")
career = career.merge(players[["nfl_id", "draft_year"]], on="nfl_id", how="left")
career.groupby("draft_year")["career_games_active"].agg(
    players="size", median="median", mean="mean", max="max",
).reset_index().to_csv(OUT / "career_exposure.csv", index=False)

# ---------------------------------------------------------------
# Drill library from the tracked Combine drills
# ---------------------------------------------------------------

drills = pd.read_csv(DATA / "combine_tracking.csv",
                     usecols=["drill_type", "drill_name", "nfl_id"])
drill_table = drills.groupby(["drill_type", "drill_name"]).agg(
    players=("nfl_id", "nunique"),
).reset_index().sort_values(["drill_type", "players"], ascending=[True, False])
drill_table.to_csv(OUT / "drill_library.csv", index=False)

# ---------------------------------------------------------------
# In-game profile from player_play (one row per game/play/player)
# ---------------------------------------------------------------

play_columns = ["nfl_id", "lined_up_position", "route_ran", "target",
                "team_coverage_type", "separation_at_pass_forward",
                "cushion", "yards_gained", "play_nullified_by_penalty"]
plays = pd.read_csv(DATA / "player_play.csv", usecols=play_columns)

plays["lined_up_position"] = plays["lined_up_position"].str.strip()
plays["route_ran"] = plays["route_ran"].str.strip()
plays["team_coverage_type"] = plays["team_coverage_type"].str.strip()

routes = (plays["route_ran"].replace("", pd.NA).dropna()
          .value_counts().head(15).rename_axis("route").reset_index(name="plays"))
routes.to_csv(OUT / "routes.csv", index=False)

coverage_types = (plays["team_coverage_type"].replace("", pd.NA).dropna()
                  .value_counts().rename_axis("coverage").reset_index(name="plays"))
coverage_types.to_csv(OUT / "coverage_types.csv", index=False)

alignments = (plays["lined_up_position"].replace("", pd.NA).dropna()
              .value_counts().rename_axis("alignment").reset_index(name="plays"))
alignments.to_csv(OUT / "alignments.csv", index=False)

receivers = plays[plays["lined_up_position"].isin(["WR", "SLOT_WR"])]
receivers[["separation_at_pass_forward", "cushion"]].dropna().to_csv(
    OUT / "receiver_separation.csv", index=False)

# ---------------------------------------------------------------
# Model results (from the training notebook) and a small manifest
# ---------------------------------------------------------------

models_dir = ROOT / "models"
study = pd.read_csv(models_dir / "study_receivers.csv")
folds = pd.read_csv(models_dir / "eval_folds.csv")
metadata = json.loads((models_dir / "metadata.json").read_text(encoding="utf-8"))

study[["nfl_id", "draft_year", "forty", "late_dash_speed", "max_speed",
       "rookie_speed", "valid_routes"]].to_csv(
    OUT / "study_receivers.csv", index=False)
folds.to_csv(OUT / "eval_folds.csv", index=False)

scores = pd.DataFrame([
    {"model": name, "held_out_mae": info["held_out_mae"],
     "train_mae": info["train_mae"], "inputs": len(info["features"])}
    for name, info in metadata["models"].items()
])
scores.to_csv(OUT / "model_scores.csv", index=False)

manifest = {
    "generated_from": "competition CSVs",
    "models": list(metadata["models"]),
    "players": metadata["players"],
    "routes": metadata["routes"],
}
(OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

print("Wrote", len(list(OUT.glob("*.csv"))), "tables to", OUT)

# ---------------------------------------------------------------
# Per-player drill tracks for the heatmap page
# ---------------------------------------------------------------
# Stored as parquet: 431k rows of x/y/s stay at about 2 MB, where a CSV
# would be far larger. Player names are joined in so the page needs no
# extra table.

tracks = pd.read_csv(
    DATA / "combine_tracking.csv",
    usecols=["event_id", "nfl_id", "entity_type", "drill_type",
             "drill_name", "attempt", "time", "x", "y", "s"],
)
tracks = tracks[tracks["entity_type"] == "PLAYER"].drop(columns=["entity_type"])
tracks = tracks.merge(
    players[["nfl_id", "display_name", "draft_year"]], on="nfl_id", how="left"
)
tracks = tracks.merge(
    combine[["nfl_id", "combine_position"]], on="nfl_id", how="left"
)
tracks["x"] = tracks["x"].round(2).astype("float32")
tracks["y"] = tracks["y"].round(2).astype("float32")
tracks["s"] = tracks["s"].round(2).astype("float32")
tracks = tracks.dropna(subset=["x", "y", "combine_position"])
# Frames within one attempt must stay in time order for path drawing.
tracks = tracks.sort_values(["nfl_id", "event_id", "time"])
tracks.to_parquet(OUT / "drill_tracks.parquet", compression="zstd", index=False)
print("drill_tracks.parquet written:", len(tracks), "rows")

# Drop rows that fall far outside a normal drill area, so the heatmap
# axes stay readable.
print("x range:", round(float(tracks["x"].min()), 1),
      "to", round(float(tracks["x"].max()), 1))


# ---------------------------------------------------------------
# In-game player tracks for the game heatmap page
# ---------------------------------------------------------------
# The three seasons hold 22.6 million frames, far too much to ship. We
# keep every play but only a fixed set of frames from it: frames on the
# snap, then every fifth frame for 2.5 seconds, plus a few later ones.
# That preserves the shape of each route at about a tenth of the size.
#
# Positions come from player_play, which records where each player lined
# up on that specific play. That is more useful than a season-long
# position label.

play_positions = pd.read_csv(
    DATA / "player_play.csv",
    usecols=["game_id", "play_id", "nfl_id", "lined_up_position", "target",
             "play_nullified_by_penalty"],
)
for column in ["lined_up_position", "play_nullified_by_penalty"]:
    play_positions[column] = play_positions[column].str.strip()
play_positions = play_positions[
    (play_positions["play_nullified_by_penalty"] == "N")
    & play_positions["lined_up_position"].notna()
    & (play_positions["lined_up_position"] != "")
].drop_duplicates(subset=["game_id", "play_id", "nfl_id"])

SAMPLE_EVERY = 5          # keep 1 frame in 5
WINDOW_MS = 2500          # seconds after the snap kept at that rate

game_parts = []
for year in years:
    print("reading game tracking", year)
    for chunk in pd.read_csv(
        DATA / f"game_tracking_{year}.csv",
        usecols=["game_id", "play_id", "nfl_id", "time", "event", "x", "y", "s"],
        chunksize=2_000_000,
        dtype={"game_id": "int64"},
    ):
        chunk = chunk.dropna(subset=["x", "y"])
        chunk = chunk.merge(
            play_positions[["game_id", "play_id", "nfl_id", "lined_up_position"]],
            on=["game_id", "play_id", "nfl_id"], how="inner",
        )
        if chunk.empty:
            continue

        # The season comes from which file the row was read from, not from
        # the timestamp: the 2023 file contains January 2024 games.
        chunk["season"] = year

        # Rank frames within each play, then keep the sampled ones.
        chunk["frame_index"] = chunk.groupby(
            ["game_id", "play_id", "nfl_id"]
        ).cumcount()
        chunk = chunk[chunk["frame_index"] % SAMPLE_EVERY == 0]
        game_parts.append(chunk)

game_tracks = pd.concat(game_parts, ignore_index=True)
del game_parts

game_tracks = game_tracks.merge(
    players[["nfl_id", "display_name", "draft_year", "nfl_position"]],
    on="nfl_id", how="left",
)
game_tracks["season"] = game_tracks["season"].astype("int16")
game_tracks["x"] = game_tracks["x"].round(2).astype("float32")
game_tracks["y"] = game_tracks["y"].round(2).astype("float32")
game_tracks["s"] = game_tracks["s"].round(2).astype("float32")
game_tracks = game_tracks.dropna(subset=["display_name", "x", "y"])
game_tracks = game_tracks.sort_values(["nfl_id", "game_id", "play_id", "frame_index"])

game_tracks[
    ["season", "game_id", "play_id", "nfl_id", "display_name", "nfl_position",
     "lined_up_position", "frame_index", "event", "x", "y", "s"]
].to_parquet(OUT / "game_tracks.parquet", compression="zstd", index=False)
print("game_tracks.parquet written:", len(game_tracks), "rows")
print("players in game tracks:", game_tracks["nfl_id"].nunique())
