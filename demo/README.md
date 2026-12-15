# Streamlit demo: route speed from the 40-yard dash

A small web app that predicts a Combine wide receiver's rookie route
speed from his dash measurements.

The app loads the trained models from `../models`:

    models/route_speed_40_time.pkl
    models/route_speed_40_time_late_speed.pkl
    models/route_speed_all_features.pkl
    models/metadata.json

Those files are produced by
`model training/train_route_speed_model.ipynb`. The demo never trains.

## Run it

From the project folder:

    pip install -r demo/requirements.txt
    streamlit run demo/app.py

Streamlit opens the app in your browser, usually at
http://localhost:8501.

## What it shows

The app opens on the **40 time only** model, so a single stopwatch time is
enough to get a prediction. Picking a richer model reveals the extra
inputs that model needs.

- **Prediction** — route speed relative to other receivers running the
  same route type, in yards per second. Positive means faster than the
  route-type average.
- **Comparison with the stopwatch** — the delta against the 40-time-only
  model (shown for the multi-input models).
- **Held-out error** — mean absolute error on the draft class the model
  did not see. Differences smaller than this are not meaningful.
- **Route translation** — turns the relative prediction into an absolute
  speed for a chosen route (GO, POST, CROSS, ...).
- **Input effects** — how much each input moved the prediction.
- **All models** — the same measurements scored by all three models.

The sidebar starts with a real receiver loaded, and the button cycles
through five recorded examples. Inputs outside the observed range raise
a warning instead of failing.

## The three models

| Model | Inputs | Held-out MAE (yd/s) |
|---|---|---:|
| 40 time only | 40 | 0.232 |
| 40 time + late speed | 40, tracked late speed | 0.214 |
| All dash features | 40, split, late speed, max speed, 10-yd speed, late acceleration, time to 90% | 0.222 |

The two-feature model had the lowest error, so extra model complexity did
not help at this sample size.

## Caveats

- The sample is 68 receivers from the 2023-2025 classes, so the numbers
  are approximate.
- Route speed is a movement measure, not production. It says nothing
  directly about targets, catches, or yards.
- In the all-features model the speed inputs overlap, so the per-input
  effects are descriptive, not separable.
- Predictions outside the observed input ranges are flagged.
