# What the 40-yard dash stopwatch misses: late-sprint speed and rookie route speed

**NFL Big Data Bowl 2027**

Two receivers can run the same 40-yard time and build speed differently. The Combine now tracks each sprint frame by frame, so the shape of the run is visible, not just the final time. We asked whether the speed a receiver shows late in the dash helps predict how fast he moves on NFL routes as a rookie, after accounting for the official stopwatch. The study stays narrow: one position and one drill, as the competition brief recommends.

## The sample

The data cover the 2023-2025 draft classes. We started with 107 Combine wide receivers. 97 had an official 40 time, 94 had usable tracked sprint data, and 68 met every requirement for the comparison: both official times, tracked late speed, and at least five clean rookie routes. Those players supplied 13,574 routes.

| Draft class | Prospects | With 40 time | Tracked dash | Five+ routes | In study |
|---|---|---|---|---|---|
| 2023 | 39 | 35 | 33 | 29 | 24 |
| 2024 | 31 | 29 | 28 | 25 | 24 |
| 2025 | 37 | 33 | 33 | 22 | 20 |

*Table 1. Receivers remaining at each step, by draft class.*

## Measuring late speed at the Combine

For each 40-yard attempt we measured distance along the tracked path from the first recorded frame. We took the median sensor speed between 25 and 35 yards, then the median across a player's attempts. That window captures near-top-speed running near the end of the dash rather than the start.

Attempts were kept only when frames were 0.1 seconds apart, coordinates and speed were present, and no step implied an impossible jump. The same checks were applied to every class.

## Measuring route speed in the rookie season

We used each receiver's rookie regular season, so every class gets the same observation window. Routes came from the player tracking file with the player's alignment and motion recorded, and were limited to wide or slot alignments with no motion at the snap and no penalty wiping out the play.

Each route needed one clear snap timestamp and 26 clean frames from the snap through 2.5 seconds. We took the 95th-percentile speed on each route, which is less sensitive to a single reading than the maximum. Because a go route and a screen are not the same test, each route was compared with the average for its route type, and the player's value is the median of those comparisons.

![Figure 1. The shaded band is the late-dash window; the dashed line is the 95th-percentile speed on a rookie route.](figures/01_dash_and_route_speed.png)

*Figure 1. The shaded band is the late-dash window; the dashed line is the 95th-percentile speed on a rookie route.*

## Testing on a class the model has not seen

We fitted the models on two draft classes and tested on the third, repeating this for 2023, 2024, and 2025. Each player is therefore predicted by a model that never saw his class. We compared four models with the same players: the official 40 time alone, the 40 time plus tracked late speed, the 40 time plus the official 10-yard split, and both times plus tracked speed. A training median gives a reference for how much any stopwatch measure adds.

## Results

| Model | MAE | RMSE |
|---|---|---|
| Training median | 0.244 | 0.295 |
| 40 time | 0.232 | 0.287 |
| 40 time + tracked speed | 0.214 | 0.273 |
| 40 time + 10-yard split | 0.234 | 0.289 |
| Both times + tracked speed | 0.214 | 0.275 |

*Table 2. Pooled error across the three held-out classes. Lower is better.*

| Test class | Players | Routes | Training median MAE | Training median RMSE | 40 time MAE | 40 time RMSE | 40 time + tracked speed MAE | 40 time + tracked speed RMSE | 40 time + 10-yard split MAE | 40 time + 10-yard split RMSE | Both times + tracked speed MAE | Both times + tracked speed RMSE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2023 | 24 | 5172 | 0.245 | 0.295 | 0.239 | 0.303 | 0.217 | 0.287 | 0.245 | 0.307 | 0.220 | 0.288 |
| 2024 | 24 | 4817 | 0.262 | 0.319 | 0.237 | 0.290 | 0.222 | 0.280 | 0.237 | 0.291 | 0.219 | 0.284 |
| 2025 | 20 | 3585 | 0.221 | 0.263 | 0.217 | 0.261 | 0.200 | 0.247 | 0.219 | 0.261 | 0.200 | 0.246 |

*Table 3. Error within each held-out class.*

Adding tracked late speed to the 40 time lowered pooled mean absolute error from 0.232 to 0.214 yards per second, a 7.8% reduction. The paired bootstrap interval for the change was -0.032 to -0.004 yd/s. In absolute terms the gain is small, about 0.018 yards per second. Because the interval stays below zero, the direction of the improvement held across the held-out players.

![Figure 2. Held-out error by model. Bars are pooled mean absolute error; dots are the three class-level values.](figures/03_mae_by_model.png)

*Figure 2. Held-out error by model. Bars are pooled mean absolute error; dots are the three class-level values.*

## The stopwatch adds little on its own

The official 40 time beat the training-class median only narrowly (0.232 vs 0.244 yd/s mean absolute error). That is the reason the tracked measure matters: among receivers with similar 40 times, the stopwatch leaves real speed differences unresolved.

The same pattern appeared when the official 10-yard split was already in the model: tracked late speed still lowered error, with an interval of -0.035 to -0.005 yd/s.

## Who has speed the stopwatch misses

We fitted expected late-dash speed from the official 40 time in the training classes and looked at each held-out player's residual. A positive residual means the receiver was faster late in the dash than his 40 time predicts. Across the held-out players, that residual correlated 0.35 with the part of route speed the 40-time model missed.

For the 2025 class, the receivers furthest above their 40-time expectation on late speed were:

| Receiver | 40 time | Late speed (yd/s) | Above 40-time expectation |
|---|---|---|---|
| Isaiah Bond | 4.390 | 11.374 | 0.277 |
| Arian Smith | 4.360 | 11.305 | 0.133 |
| Jimmy Horn | 4.460 | 10.996 | 0.074 |

And the receivers furthest below:

| Receiver | 40 time | Late speed (yd/s) | Above 40-time expectation |
|---|---|---|---|
| Jalen Royals | 4.420 | 10.888 | -0.134 |
| Jayden Higgins | 4.470 | 10.694 | -0.203 |
| Konata Mumpfield | 4.590 | 10.372 | -0.225 |

*Table 4. Late-dash speed relative to the 40-time expectation, 2025 class.*

![Figure 3. Each dot is a held-out receiver. The horizontal axis is tracked late speed relative to its 40-time expectation; the vertical axis is observed route speed relative to the stopwatch prediction.](figures/02_heldout_residuals.png)

*Figure 3. Each dot is a held-out receiver. The horizontal axis is tracked late speed relative to its 40-time expectation; the vertical axis is observed route speed relative to the stopwatch prediction.*

## What a scout can do with this

For two prospects with similar 40 times, the late portion of the sprint trace separates them. A receiver who keeps adding speed through 25-35 yards shows a trait the stopwatch does not report, and that trait was associated with faster rookie route movement. The practical use is a tiebreaker next to film: flag receivers whose tracked profile is faster late than their 40 time suggests, and check whether the same speed appears on vertical routes.

## Limitations

- The study covers one position and one drill. The result should not be assumed to hold for linemen, defensive backs, or other drills.
- Route speed is a movement measure, not production. Targets, separation, and yards depend on role, coverage, and play design.
- The sample is small. We report class-by-class results and a bootstrap interval rather than a single headline number.
- The route comparison adjusts for route type but cannot control for coverage or game situation. Route-type averages were computed across the full study sample; computing them only within each training fold could move the estimates slightly.
- Tracking artifacts were screened with conservative thresholds; a different screen could move the estimates slightly.

## Reproducing the result

The companion analysis notebook (`model training/WR_40yard_analysis.ipynb`) runs the cleaning, tracking features, leave-one-class-out tests, bootstrap, and figures from the official competition CSVs. The team's file-level cleaning notebooks informed the key checks, the regular-season and alignment filters, and the tracking artifact screens.

[NFL Big Data Bowl 2027 competition](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/overview)