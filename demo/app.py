"""Streamlit demo: predict a receiver's rookie route speed from his
Combine 40-yard dash measurements.

Run with:

    streamlit run demo/app.py

The trained models live in ../models as .pkl files, and the interface
metadata (ranges, route averages, examples) is in ../models/metadata.json.
"""

import json
import pickle
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Route speed from the 40-yard dash",
    page_icon="🏈",
    layout="wide",
)

MODELS_DIR = Path(__file__).resolve().parent.parent / "models"
METADATA = json.loads(
    (MODELS_DIR / "metadata.json").read_text(encoding="utf-8")
)

# Load the three fitted regressions once, at startup.
MODELS = {}
for model_name, info in METADATA["models"].items():
    with open(MODELS_DIR / info["file"], "rb") as handle:
        MODELS[model_name] = pickle.load(handle)

RANGES = METADATA["feature_ranges"]
ROUTES = METADATA["route_means"]
EXAMPLES = METADATA["examples"]

# key, label, unit
FEATURES = [
    ("forty", "40-yard dash time", "seconds"),
    ("ten_yd_split", "10-yard split", "seconds"),
    ("late_dash_speed", "Late dash speed (25-35 yd)", "yd/s"),
    ("max_speed", "Maximum dash speed", "yd/s"),
    ("speed_10yd", "Speed at 10 yards", "yd/s"),
    ("late_accel", "Late acceleration (25-35 yd)", "yd/s"),
    ("time_to_90", "Time to 90% of top speed", "seconds"),
]
FEATURE_KEYS = [key for key, _, _ in FEATURES]
LABELS = {key: f"{label} ({unit})" for key, label, unit in FEATURES}


def predict(model_name, values):
    """Score one receiver with the saved model."""
    features = METADATA["models"][model_name]["features"]
    row = pd.DataFrame([{feature: values[feature] for feature in features}])
    return float(MODELS[model_name].predict(row)[0])


# ------------------------------------------------------------------
# Sidebar inputs
# ------------------------------------------------------------------

st.sidebar.title("Dash measurements")

# Start with a real receiver so the demo is usable immediately.
if "loaded_example" not in st.session_state:
    st.session_state.loaded_example = EXAMPLES[0]
    for key in FEATURE_KEYS:
        st.session_state["input_" + key] = float(EXAMPLES[0][key])

if st.sidebar.button("Load another example receiver"):
    cursor = st.session_state.get("example_cursor", 1)
    chosen = EXAMPLES[cursor % len(EXAMPLES)]
    st.session_state.example_cursor = cursor + 1
    st.session_state.loaded_example = chosen
    for key in FEATURE_KEYS:
        st.session_state["input_" + key] = float(chosen[key])
    st.rerun()

model_names = list(MODELS)
model_name = st.sidebar.selectbox(
    "Model",
    model_names,
    index=model_names.index("40 time only"),
)
needed = METADATA["models"][model_name]["features"]
st.sidebar.caption(
    "Enter " + str(len(needed)) + " measurement"
    + ("" if len(needed) == 1 else "s")
    + " for this model: " + ", ".join(LABELS[key] for key in needed)
)

# Only show the inputs this model actually uses, so a single 40 time is
# enough to get a prediction.
values = {}
for key, label, unit in FEATURES:
    if key not in needed:
        # Keep the value available for "All dash features" switches.
        values[key] = float(st.session_state.get("input_" + key, 0.0))
        continue
    values[key] = st.sidebar.number_input(
        LABELS[key],
        min_value=0.0,
        step=0.01,
        format="%.2f",
        key="input_" + key,
    )

# ------------------------------------------------------------------
# Main panel
# ------------------------------------------------------------------

st.title("Reading route speed from the 40-yard dash")
st.write(
    "A rookie receiver's route speed, predicted from his Combine sprint. "
    f"Fitted on {METADATA['players']} receivers and "
    f"{METADATA['routes']:,} routes from the 2023-2025 draft classes. "
    "The target is speed relative to other receivers running the same "
    "route type, in yards per second."
)

prediction = predict(model_name, values)
stopwatch = predict("40 time only", values)

col1, col2, col3 = st.columns(3)
col1.metric(
    "Predicted route speed",
    f"{prediction:+.2f} yd/s",
    delta=(
        None if model_name == "40 time only"
        else f"{prediction - stopwatch:+.2f} vs the stopwatch model"
    ),
)
col2.metric(
    "Held-out error",
    f"{METADATA['models'][model_name]['held_out_mae']:.3f} yd/s",
    help="Mean absolute error on the draft class the model did not see.",
)
col3.metric("Receivers fitted", METADATA["players"])

st.caption(
    "A positive number means faster than a typical receiver on that route; "
    "negative means slower. The typical error is about "
    f"{METADATA['models'][model_name]['held_out_mae']:.2f} yd/s, so only "
    "differences larger than that are meaningful."
)

# Outside the fitted range, say so instead of hiding it.
for key in needed:
    low, high = RANGES[key]
    if values[key] < low or values[key] > high:
        st.warning(
            f"{LABELS[key]} is outside the observed range "
            f"({low:.2f} to {high:.2f}). The prediction may be unreliable."
        )

st.subheader("Translate to a route")
route_names = [row["route"] for row in ROUTES]
default_route = route_names.index("GO") if "GO" in route_names else 0
route_name = st.selectbox("Route type", route_names, index=default_route)
route_mean = next(
    row["mean_speed"] for row in ROUTES if row["route"] == route_name
)
st.write(
    f"On **{route_name}** routes, that is about "
    f"**{prediction + route_mean:.2f} yd/s**. "
    f"The average receiver on that route was {route_mean:.2f} yd/s."
)

st.subheader("What each input added")
rows = []
for position, feature in enumerate(needed):
    coefficient = float(MODELS[model_name].coef_[position])
    rows.append({
        "Input": LABELS[feature],
        "Effect (yd/s)": coefficient * values[feature],
    })
contributions = pd.DataFrame(rows).set_index("Input")
st.bar_chart(contributions, horizontal=True)
if model_name == "All dash features":
    st.caption(
        "The speed inputs overlap, so the individual effects are "
        "descriptive, not separable."
    )

st.subheader("All three models on the same measurements")
table = []
for name in model_names:
    table.append({
        "Model": name,
        "Prediction (yd/s)": round(predict(name, values), 3),
        "Held-out MAE (yd/s)": round(
            METADATA["models"][name]["held_out_mae"], 3
        ),
    })
st.dataframe(pd.DataFrame(table), hide_index=True)

example = st.session_state.loaded_example
st.caption(
    f"Last loaded example: {example['display_name']} "
    f"({example['draft_year']} class). Recorded rookie route speed: "
    f"{example['rookie_speed']:+.2f} yd/s."
)

with st.expander("How this works"):
    st.markdown(
        """
The models are ordinary least-squares regressions trained in
`model training/train_route_speed_model.ipynb` on the 68 receivers, then
saved here as `.pkl` files.

- **40 time only** — the official stopwatch.
- **40 time + late speed** — the stopwatch plus median tracked speed
  between 25 and 35 yards in the 40-yard dash.
- **All dash features** — adds the 10-yard split, maximum speed, speed
  at 10 yards, late acceleration and time to 90% of top speed.

Each was tested on the draft class it never saw (2023, 2024 and 2025 in
turn). The two-feature model had the lowest held-out error, so extra
complexity did not help.

Route speed is measured 0-2.5 seconds after the snap and compared with
other receivers running the same route type. It is a movement measure,
not production: it says nothing directly about targets, catches or
yards.
        """
    )
