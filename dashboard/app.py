"""NFL Big Data Bowl 2027 dashboard.

Run from the project root:

    streamlit run dashboard/app.py

The dashboard reads only the small tables in dashboard/data, produced by
dashboard/prepare_data.py, and the trained models in models/.
"""

import json
import pickle
from pathlib import Path

import pandas as pd
import streamlit as st

from style import (
    chart_axes, density_heatmap, hero, histogram, horizontal_bars,
    init_theme, new_figure, page_css, player_path, ramp_colors,
    show_table, theme, theme_toggle, vertical_bars,
)

ROOT = Path(__file__).resolve().parent.parent
TABLES = ROOT / "dashboard" / "data"
MODELS_DIR = ROOT / "models"

POSITION_ORDER = ["DB", "DL", "OL", "TE", "WR"]

st.set_page_config(
    page_title="NFL Big Data Bowl 2027",
    page_icon="🏈",
    layout="wide",
)
init_theme()
page_css()
T = theme()

# Short aliases so the page code reads cleanly in either theme.
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN = T["series"]
GOOD = T["good"]
WARNING = T["warning"]
CRITICAL = T["critical"]
MUTED = T["muted"]
TEXT = T["text"]
CARD = T["card"]
BORDER = T["border"]
SHADOW = T["shadow"]
SURFACE = T["surface"]
RAMP = T["ramp"]
MUTED_BAR = T["series_muted"]
SOFT_BLUE = T["soft_blue"]
SOFT_GREEN = T["soft_green"]
POSITION_COLORS = T["series"][:len(POSITION_ORDER)]


@st.cache_data
def table(name):
    return pd.read_csv(TABLES / name)


def kpi(column, label, value, help_text=None):
    column.metric(label, value, help=help_text)


def show(figure):
    st.pyplot(figure, clear_figure=True)


# ==================================================================
# Sidebar navigation
# ==================================================================

st.sidebar.markdown(
    """
    <div style="display:flex;align-items:center;gap:12px;
                padding:10px 12px;margin-bottom:10px;
                background:linear-gradient(135deg,#013369 0%,#0b3f8f 55%,#d50a0a 100%);
                border:2px solid #c9a227;border-radius:14px;
                box-shadow:0 4px 12px rgba(1,51,105,0.45);">
      <div style="width:44px;height:44px;border-radius:10px;background:#d50a0a;
                  border:2px solid #ffffff;display:flex;align-items:center;
                  justify-content:center;font-weight:900;font-size:0.95rem;
                  letter-spacing:0.02em;color:#ffffff;">NFL</div>
      <div>
        <div style="font-weight:800;font-size:1.02rem;line-height:1.15;
                    color:#ffffff;">Big Data Bowl</div>
        <div class="nfl-gold" style="font-size:0.72rem;font-weight:700;
                    letter-spacing:0.16em;color:#ffd166;">2027 EDITION</div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

page = st.sidebar.radio(
    "Section",
    ["Overview", "Data quality", "Combine profile", "Drill heatmap",
     "Game heatmap", "In-game movement", "Model results", "Try the model"],
)
st.sidebar.divider()
theme_toggle()
st.sidebar.divider()
st.sidebar.caption(
    "Combine movement → rookie route speed. Every figure is computed from "
    "the competition CSVs."
)
st.sidebar.caption("Palette validated for colour-blind safety.")

# ==================================================================
# 1. Overview
# ==================================================================

if page == "Overview":
    hero(
        "From Combine tracking to NFL route speed",
        "Does the movement recorded during a Combine drill tell us anything "
        "about how a player moves in the NFL? One position, one drill, and an "
        "honest answer.",
    )

    sizes = table("dataset_sizes.csv")
    scores = table("model_scores.csv")

    cols = st.columns(4)
    kpi(cols[0], "Prospects", f"{sizes[sizes.table == 'players'].rows.iloc[0]:,}")
    kpi(cols[1], "Games", f"{sizes[sizes.table == 'games'].rows.iloc[0]:,}")
    kpi(cols[2], "Tracking frames",
        f"{sizes[sizes.group == 'game tracking'].rows.sum():,}")
    kpi(cols[3], "Combine frames",
        f"{sizes[sizes.table == 'combine_tracking'].rows.iloc[0]:,}")

    st.write("")

    left, right = st.columns([1.05, 1])

    with left:
        st.subheader("Tables in the competition data")
        display = sizes.copy()
        display["rows"] = display["rows"].map(lambda value: f"{value:,}")
        show_table(display)

        st.subheader("The question")
        st.markdown(
            """
Two receivers can run the same 40-yard time and build speed differently.
The stopwatch records one number; the tracking records the whole run.

We asked whether **speed late in the dash** (25–35 yards) predicts
**rookie route speed** better than the official 40 time alone.
            """
        )

    with right:
        st.subheader("Headline result")
        best = scores.sort_values("held_out_mae").iloc[0]
        worst = scores.sort_values("held_out_mae").iloc[-1]
        st.markdown(
            f"""
<div style="background:{CARD};border:1px solid {BORDER};
            border-radius:16px;padding:20px 22px;
            box-shadow:0 2px 6px {SHADOW};margin-bottom:14px;">
  <div style="color:{MUTED};font-size:0.8rem;font-weight:600;
              text-transform:uppercase;letter-spacing:0.04em;">
    Lowest held-out error
  </div>
  <div style="font-size:2.3rem;font-weight:780;color:{TEXT};margin-top:2px;">
    {best['held_out_mae']:.3f}
    <span style="font-size:1rem;color:{MUTED};font-weight:600;">yd/s</span>
  </div>
  <div style="color:{MUTED};font-size:0.9rem;">
    {best['model']} &nbsp;·&nbsp; vs {worst['held_out_mae']:.3f} for
    {worst['model'].lower()}
  </div>
</div>
            """,
            unsafe_allow_html=True,
        )

        ordered = scores.sort_values("held_out_mae")
        show(horizontal_bars(
            ordered["model"].tolist(),
            ordered["held_out_mae"].tolist(),
            "Held-out error (lower is better)",
            colors=[BLUE if name == best["model"] else MUTED_BAR
                    for name in ordered["model"]],
        ))

        st.caption(
            "Cohort: 68 Combine wide receivers, 2023–2025. Each draft class "
            "is held out in turn."
        )

# ==================================================================
# 2. Data quality
# ==================================================================

elif page == "Data quality":
    hero(
        "Data quality",
        "Each table was audited before any modelling. These are the checks "
        "that changed the analysis.",
    )

    coverage = table("test_coverage.csv")
    exposure = table("career_exposure.csv")

    # st.metric truncates long values, so keep the label short and put
    # the full wording in the caption instead.
    complete = coverage.sort_values("pct", ascending=False).iloc[0]
    least = coverage.sort_values("pct").iloc[0]

    cols = st.columns(3)
    kpi(cols[0], "Best covered test", f"{complete['pct']:.0f}%")
    kpi(cols[1], "Weakest covered test", f"{least['pct']:.0f}%")
    kpi(cols[2], "Draft classes audited", f"{len(exposure)}")

    st.caption(
        f"The {complete['test'].replace('_', ' ')} is recorded for "
        f"{complete['recorded']:,} of {complete['total']:,} prospects "
        f"({complete['pct']:.0f}%); the {least['test'].replace('_', ' ')} "
        f"for only {least['recorded']:,} ({least['pct']:.0f}%)."
    )

    st.write("")
    left, right = st.columns([1.1, 1])

    with left:
        st.subheader("Combine test coverage")
        ordered = coverage.sort_values("pct")
        colours = [CRITICAL if value < 50 else WARNING if value < 80 else GOOD
                   for value in ordered["pct"]]
        show(horizontal_bars(
            [name.replace("_", " ") for name in ordered["test"]],
            ordered["pct"].tolist(),
            "Share of prospects with a recorded result (%)",
            colors=colours,
        ))
        st.caption(
            "40-yard dash and jumps are recorded for most prospects; the "
            "3-cone and shuttle are missing for about two thirds."
        )

    with right:
        st.subheader("Career exposure by class")
        show(vertical_bars(
            [str(year) for year in exposure["draft_year"]],
            exposure["median"].tolist(),
            "Median career games active",
            colors=[BLUE, ORANGE, AQUA],
        ))
        st.caption(
            "Older classes have had more seasons, which is why the study uses "
            "each player's rookie season only."
        )

    st.subheader("Checks made in the audit notebooks")
    checks = [
        ("Keys", "One row per player, game, and player-play; no duplicate or "
                 "missing keys.", GOOD),
        ("Team codes", "`LA` normalised to `LAR` so joins to tracking work.",
         GOOD),
        ("Drill names", "Three inconsistent labels merged, e.g. "
                        "`PASS_PRO-MIRROR_DRILL`.", WARNING),
        ("Tracking frames", "Kept 0.1-second frames with plausible "
                            "coordinates; rejected jumps.", GOOD),
        ("Positions", "Linebackers are split across the DL and DB Combine "
                      "groups, so drill labels are used.", WARNING),
    ]
    columns = st.columns(5)
    for column, (title, body, colour) in zip(columns, checks):
        column.markdown(
            f"""
<div style="background:{CARD};border:1px solid {BORDER};
            border-top:3px solid {colour};border-radius:12px;
            padding:14px 15px;height:100%;">
  <div style="font-weight:700;font-size:0.92rem;margin-bottom:4px;color:{TEXT};">{title}</div>
  <div style="color:{MUTED};font-size:0.82rem;line-height:1.35;">{body}</div>
</div>
            """,
            unsafe_allow_html=True,
        )

# ==================================================================
# 3. Combine profile
# ==================================================================

elif page == "Combine profile":
    hero(
        "Combine profile",
        "Who was measured, what was recorded, and how the stopwatch numbers "
        "differ by position.",
    )

    draft = table("draft_status.csv")
    measures = table("combine_measures.csv")
    measures = measures[measures["combine_position"].isin(POSITION_ORDER)]

    left, right = st.columns([1, 1.25])

    with left:
        st.subheader("Draft status by class")
        labels = [str(year) for year in draft["draft_year"]]
        figure, axis = new_figure(width=6.2, height=3.3)
        axis.bar(labels, draft["drafted"], color=BLUE, width=0.6,
                 label="Drafted")
        axis.bar(labels, draft["undrafted"], bottom=draft["drafted"],
                 color=T["axis"], width=0.6, label="No pick recorded")
        axis.set_title("Prospects by class and draft status", loc="left",
                       color=MUTED)
        chart_axes(axis)
        axis.legend(frameon=False, fontsize=8.5, loc="lower right",
                    labelcolor=MUTED)
        for position, (drafted, total) in enumerate(
                zip(draft["drafted"], draft["players"])):
            axis.text(position, total + 3, f"{100 * drafted / total:.0f}% drafted",
                      ha="center", fontsize=8.5, color=MUTED)
        show(figure)

    with right:
        st.subheader("40-yard dash by position")
        medians = (measures.groupby("combine_position")["forty"].median()
                   .reindex(POSITION_ORDER))
        show(horizontal_bars(
            medians.index.tolist(), medians.tolist(),
            "Median 40-yard time (seconds)",
            colors=POSITION_COLORS,
        ))
        st.caption("Wide receivers at 4.46 s, offensive linemen at 5.15 s.")

    st.subheader("Distribution in one position group")
    position = st.selectbox("Position group", POSITION_ORDER,
                            index=POSITION_ORDER.index("WR"))
    subset = measures[measures["combine_position"] == position]["forty"].dropna()

    cols = st.columns(3)
    kpi(cols[0], "Prospects", f"{len(subset)}")
    kpi(cols[1], "Median", f"{subset.median():.2f} s")
    kpi(cols[2], "Fastest", f"{subset.min():.2f} s")

    colour = POSITION_COLORS[POSITION_ORDER.index(position)]
    show(histogram(subset, position + " 40-yard dash times", "Seconds",
                   color=colour, bins=18))

    st.subheader("Most common conferences")
    conferences = table("conferences.csv")
    show(horizontal_bars(
        conferences["conference"].tolist(),
        conferences["players"].tolist(),
        "Prospects by college conference",
        colors=[BLUE] * len(conferences),
    ))

    st.subheader("Drill library")
    drills = table("drill_library.csv")
    group = st.selectbox("Drill type", sorted(drills["drill_type"].unique()))
    show(horizontal_bars(
        drills[drills["drill_type"] == group]
        .sort_values("players")["drill_name"]
        .str.replace("_", " ").tolist(),
        drills[drills["drill_type"] == group]
        .sort_values("players")["players"].tolist(),
        "Players with a tracked attempt",
        colors=[AQUA] * int((drills["drill_type"] == group).sum()),
    ))

# ==================================================================
# 4. In-game movement
# ==================================================================

elif page == "Drill heatmap":
    hero(
        "Drill heatmap",
        "Where players stood during each Combine drill, then one player's "
        "actual path through it.",
    )

    tracks = pd.read_parquet(TABLES / "drill_tracks.parquet")

    left, right = st.columns([1, 1])
    with left:
        position = st.selectbox("Position group", POSITION_ORDER, index=0)
    drills = sorted(
        tracks.loc[tracks["combine_position"] == position, "drill_name"]
        .dropna().unique()
    )
    with right:
        drill = st.selectbox("Drill", drills, index=0)

    picked = tracks[
        (tracks["combine_position"] == position) & (tracks["drill_name"] == drill)
    ]

    if picked.empty:
        st.warning("No tracked frames for that position and drill.")
    else:
        players_here = (
            picked.groupby(["nfl_id", "display_name", "draft_year"])
            .size().reset_index(name="frames")
            .sort_values("frames", ascending=False)
        )

        cols = st.columns(3)
        kpi(cols[0], "Players in drill", f"{players_here['nfl_id'].nunique()}")
        kpi(cols[1], "Tracked frames", f"{len(picked):,}")
        kpi(cols[2], "Attempts traced", f"{picked['nfl_id'].nunique()}")

        st.write("")
        st.subheader(f"Heatmap: {position} · {drill.replace('_', ' ')}")

        # Density of every player at every frame: one sequential hue.
        figure, total = density_heatmap(
            picked["x"], picked["y"],
            "All players, all frames",
            bins=60,
        )
        show(figure)
        st.caption(
            f"{total:,} player frames across {players_here['nfl_id'].nunique()} "
            "players. Darker cells are visited more often."
        )

        st.subheader("Pick one player")
        legend = {
            row["nfl_id"]: f"{row['display_name']} ({row['draft_year']}) · "
                           f"{row['frames']} frames"
            for _, row in players_here.iterrows()
        }
        chosen_id = st.selectbox(
            "Player", list(legend), format_func=lambda key: legend[key],
        )

        one = picked[picked["nfl_id"] == chosen_id].copy()

        # A player can have several tracked attempts of the same drill.
        # Draw one continuous run: the attempt with the most frames.
        attempts = (
            one.groupby("event_id").agg(frames=("x", "size"))
            .sort_values("frames", ascending=False)
        )
        event = attempts.index[0]
        attempt_rows = (
            one[one["event_id"] == event]
            .sort_values("time")
        )
        name = legend[chosen_id].split(" (")[0]

        figure = player_path(
            attempt_rows["x"], attempt_rows["y"],
            f"{name} — {drill.replace('_', ' ')}",
        )
        show(figure)

        speed = attempt_rows["s"]
        cols = st.columns(3)
        kpi(cols[0], "Frames traced", f"{len(attempt_rows)}")
        kpi(cols[1], "Top speed", f"{speed.max():.2f} yd/s")
        kpi(cols[2], "Median speed", f"{speed.median():.2f} yd/s")

        if attempts.shape[0] > 1:
            st.caption(
                f"This player has {attempts.shape[0]} tracked attempts here; "
                f"showing the longest ({len(attempt_rows)} frames)."
            )

        st.caption(
            "Coordinates are the raw tracking frame positions. Drill areas "
            "sit at different spots on the field, so compare players within "
            "the same drill, not across drills."
        )

# ==================================================================
# 5. Game heatmap
# ==================================================================

elif page == "Game heatmap":
    hero(
        "Game heatmap",
        "Where players went during real NFL plays, then one player's actual "
        "route through a single play.",
    )

    game = pd.read_parquet(TABLES / "game_tracks.parquet")

    # Raw position codes are very specific (T, G, EDGE, INTERIOR_LINE...),
    # so fold them into the usual groups for browsing.
    def position_group(position):
        if position is None or position is pd.NA:
            return "Other"
        if position in ("WR", "SLOT_WR"):
            return "WR"
        if position in ("TE", "SLOT_TE"):
            return "TE"
        if position in ("RB", "FB", "HB"):
            return "RB"
        if position == "QB":
            return "QB"
        if position in ("T", "G", "C", "OT", "OG", "OL", "INTERIOR_LINE"):
            return "OL"
        if position in ("DE", "DT", "NT", "DL", "EDGE", "IDL"):
            return "DL"
        if position in ("LB", "ILB", "OLB", "MLB", "SLOT_LB"):
            return "LB"
        if position in ("CB", "DB", "S", "FS", "SS", "SLOT_CB"):
            return "DB"
        return "Other"

    if "position_group" not in game.columns:
        game["position_group"] = game["nfl_position"].map(position_group)

    groups = sorted(
        name for name in game["position_group"].dropna().unique() if name != "Other"
    )

    left, right = st.columns([1, 1])
    with left:
        default_group = groups.index("WR") if "WR" in groups else 0
        group = st.selectbox("Position group", groups, index=default_group)
    by_group = game[game["position_group"] == group]
    seasons = sorted(by_group["season"].unique())
    with right:
        season = st.selectbox("Season", seasons, index=len(seasons) - 1)

    picked = by_group[by_group["season"] == season]

    if picked.empty:
        st.warning("No tracked plays for that position and season.")
    else:
        play_counts = (
            picked.groupby(["nfl_id", "display_name"]).size()
            .reset_index(name="frames").sort_values("frames", ascending=False)
        )
        cols = st.columns(3)
        kpi(cols[0], "Players tracked", f"{play_counts['nfl_id'].nunique()}")
        kpi(cols[1], "Frames", f"{len(picked):,}")
        kpi(cols[2], "Plays", f"{picked.groupby(['game_id','play_id']).ngroups:,}")

        st.write("")
        st.subheader(f"Heatmap: {group} · {season} season")
        figure, total = density_heatmap(
            picked["x"], picked["y"],
            "All players, all sampled frames",
            bins=70,
        )
        show(figure)
        st.caption(
            f"{total:,} sampled frames. Frames are taken every fifth frame "
            "of each play, so shapes hold but exact counts are relative."
        )

        st.subheader("Pick one player")
        legend = {
            row["nfl_id"]: f"{row['display_name']} · {row['frames']} frames"
            for _, row in play_counts.iterrows()
        }
        chosen = st.selectbox("Player", list(legend),
                              format_func=lambda key: legend[key])

        one = picked[picked["nfl_id"] == chosen]
        plays = one.groupby(["game_id", "play_id"]).size().sort_values(
            ascending=False
        )
        game_id_value, play_id_value = plays.index[0]
        route = one[(one["game_id"] == game_id_value)
                    & (one["play_id"] == play_id_value)].sort_values("frame_index")

        figure = player_path(
            route["x"], route["y"],
            f"{one['display_name'].iloc[0]} — a single play",
        )
        show(figure)

        cols = st.columns(3)
        kpi(cols[0], "Frames in play", f"{len(route)}")
        kpi(cols[1], "Top speed", f"{route['s'].max():.2f} yd/s")
        kpi(cols[2], "Plays available", f"{plays.shape[0]}")

        st.caption(
            "Showing the play with the most sampled frames. Positions are "
            "the raw tracking coordinates, so the field runs left to right."
        )

# ==================================================================
# 6. In-game movement
# ==================================================================

elif page == "In-game movement":
    hero(
        "In-game movement",
        "What receivers actually did on the field, from the tracking and "
        "play tables.",
    )

    routes = table("routes.csv")
    coverage = table("coverage_types.csv")
    alignments = table("alignments.csv")

    left, right = st.columns(2)
    with left:
        st.subheader("Route frequency")
        top = routes.head(10).sort_values("plays")
        ramp_colours = RAMP[-10:] if len(top) == 10 else RAMP
        step = max(1, len(top) // 4)
        colours = [BLUE if index < len(top) - step * 3 else
                   RAMP[2] if index < len(top) - step * 2 else
                   RAMP[1] if index < len(top) - step else RAMP[0]
                   for index in range(len(top))]
        show(horizontal_bars(
            top["route"].str.replace("_", " ").tolist(),
            top["plays"].tolist(),
            "Most common routes (plays)",
            colors=colours,
        ))
    with right:
        st.subheader("Coverage types")
        # Coverage is a magnitude, not an identity: one hue, darker = more.
        ordered = coverage.sort_values("plays")
        show(horizontal_bars(
            ordered["coverage"].str.replace("_", " ").tolist(),
            ordered["plays"].tolist(),
            "Defensive coverage (plays)",
            colors=ramp_colors(len(ordered)),
        ))
        st.subheader("Alignments")
        show(horizontal_bars(
            alignments["alignment"].str.replace("_", " ").tolist(),
            alignments["plays"].tolist(),
            "Lined-up positions (plays)",
            colors=[BLUE] * len(alignments),
        ))

    st.subheader("Receiver separation and cushion")
    separation = table("receiver_separation.csv")
    left, right = st.columns(2)
    with left:
        show(histogram(separation["separation_at_pass_forward"],
                       "Separation at pass forward", "Yards",
                       color=BLUE, bins=40))
    with right:
        show(histogram(separation["cushion"].dropna(),
                       "Pre-snap cushion", "Yards", color=AQUA, bins=40))

    st.warning(
        "Dash movement did **not** predict separation in our test: every model "
        "was worse than a constant baseline. Separation depends on coverage, "
        "route and timing."
    )

# ==================================================================
# 5. Model results
# ==================================================================

elif page == "Model results":
    hero(
        "Model results",
        "Three models on the same 68 receivers, each tested on a draft class "
        "it never saw.",
    )

    scores = table("model_scores.csv")
    folds = table("eval_folds.csv")
    study = table("study_receivers.csv")

    cols = st.columns(3)
    best = scores.sort_values("held_out_mae").iloc[0]
    kpi(cols[0], "Receivers", f"{len(study)}")
    kpi(cols[1], "Routes", f"{study['valid_routes'].sum():,}")
    kpi(cols[2], "Best held-out error", f"{best['held_out_mae']:.3f} yd/s")

    st.write("")
    left, right = st.columns([1, 1.1])

    with left:
        st.subheader("Held-out error by model")
        ordered = scores.sort_values("held_out_mae")
        show(horizontal_bars(
            ordered["model"].tolist(),
            ordered["held_out_mae"].tolist(),
            "Mean absolute error (yd/s)",
            colors=[BLUE if name == best["model"] else MUTED_BAR
                    for name in ordered["model"]],
        ))

        st.subheader("By held-out class")
        show_table(folds)

    with right:
        st.subheader("The two dash measures")
        figure, axes = new_figure(width=7.4, height=3.4)
        axes = [axes] if not hasattr(axes, "__len__") else axes
        # Rebuild as two side-by-side panels inside one figure.
        import matplotlib.pyplot as plt
        figure, (first, second) = plt.subplots(1, 2, figsize=(7.6, 3.2), dpi=150)
        figure.patch.set_facecolor(SURFACE)
        first.set_facecolor(SURFACE)
        second.set_facecolor(SURFACE)
        first.scatter(study["forty"], study["rookie_speed"], s=34, color=BLUE,
                      edgecolors=SURFACE, linewidths=1.2)
        first.set_title("40 time", loc="left", color=MUTED)
        first.set_xlabel("Seconds", color=MUTED)
        first.set_ylabel("Route speed vs route avg (yd/s)", fontsize=9,
                         color=MUTED)
        second.scatter(study["late_dash_speed"], study["rookie_speed"], s=34,
                       color=ORANGE, edgecolors=SURFACE, linewidths=1.2)
        second.set_title("Late dash speed", loc="left", color=MUTED)
        second.set_xlabel("yd/s", color=MUTED)
        for axis in (first, second):
            chart_axes(axis)
            axis.grid(axis="x", color=T["grid"], linewidth=0.8)
        show(figure)

    st.info(
        "The relationships are weak. The honest summary: late-sprint speed adds "
        "a small amount of information beyond the stopwatch, not that it "
        "predicts route speed well."
    )

# ==================================================================
# 6. Try the model
# ==================================================================

else:
    hero(
        "Try the model",
        "Enter dash measurements and see the predicted route speed. The page "
        "opens on the single-input model.",
    )

    metadata = json.loads((MODELS_DIR / "metadata.json").read_text(encoding="utf-8"))
    models = {}
    for name, info in metadata["models"].items():
        with open(MODELS_DIR / info["file"], "rb") as handle:
            models[name] = pickle.load(handle)

    labels = {
        "forty": "40-yard dash time (s)",
        "ten_yd_split": "10-yard split (s)",
        "late_dash_speed": "Late dash speed (yd/s)",
        "max_speed": "Maximum dash speed (yd/s)",
        "speed_10yd": "Speed at 10 yards (yd/s)",
        "late_accel": "Late acceleration (yd/s)",
        "time_to_90": "Time to 90% of top speed (s)",
    }

    left, right = st.columns([1, 1.2])

    with left:
        model_name = st.selectbox("Model", list(models), index=0)
        needed = metadata["models"][model_name]["features"]
        example = metadata["examples"][0]
        st.caption("Prefilled with " + example["display_name"])

        values = {}
        for feature in needed:
            values[feature] = st.number_input(
                labels[feature], min_value=0.0, step=0.01, format="%.2f",
                value=float(example[feature]),
            )

    with right:
        row = pd.DataFrame([{feature: values[feature] for feature in needed}])
        prediction = float(models[model_name].predict(row)[0])
        error = metadata["models"][model_name]["held_out_mae"]

        direction = "faster" if prediction >= 0 else "slower"
        colour = GOOD if prediction >= 0 else CRITICAL
        st.markdown(
            f"""
<div style="background:{CARD};border:1px solid {BORDER};
            border-radius:16px;padding:24px 26px;
            box-shadow:0 2px 8px {SHADOW};">
  <div style="color:{MUTED};font-size:0.8rem;font-weight:600;
              text-transform:uppercase;letter-spacing:0.04em;">
    Predicted route speed
  </div>
  <div style="font-size:3rem;font-weight:780;color:{colour};line-height:1.1;">
    {prediction:+.2f}
    <span style="font-size:1.1rem;color:{MUTED};font-weight:600;">yd/s</span>
  </div>
  <div style="color:{MUTED};font-size:0.92rem;margin-top:4px;">
    {direction} than a typical receiver on that route ·
    typical error {error:.3f} yd/s
  </div>
</div>
            """,
            unsafe_allow_html=True,
        )

        st.write("")
        route_names = [row["route"] for row in metadata["route_means"]]
        route_name = st.selectbox("Translate to a route", route_names,
                                  index=route_names.index("GO"))
        route_mean = next(
            row["mean_speed"] for row in metadata["route_means"]
            if row["route"] == route_name
        )
        st.markdown(
            f"""
<div style="background:{CARD};border:1px solid {BORDER};
            border-radius:14px;padding:16px 20px;">
  <div style="color:{MUTED};font-size:0.85rem;">
    On <b style="color:{TEXT};">{route_name}</b> routes, roughly
  </div>
  <div style="font-size:1.6rem;font-weight:740;color:{BLUE};">
    {prediction + route_mean:.2f} yd/s
  </div>
  <div style="color:{MUTED};font-size:0.82rem;">
    Route average {route_mean:.2f} yd/s
  </div>
</div>
            """,
            unsafe_allow_html=True,
        )
