# What late sprint speed adds to the 40-yard dash

Two wide receivers can run the same 40-yard time and build speed differently. On an NFL go route, the receiver runs upfield to threaten the defense deep. We asked whether speed late in a tracked Combine sprint helps predict how fast a rookie receiver moves on that route, even after accounting for the stopwatch time.

## Match the drill to the play

We studied the 2023-2025 draft classes. The sample contained 107 Combine wide receiver prospects, 97 with a recorded 40 time and 94 with usable dash tracking. We selected **go routes in each player's rookie regular season** to compare similar assignments and give the classes the same observation period. The career EDA showed why this matters. The median number of career games active was 40.5 for the 2023 class and 17 for the 2025 class.

**Combine measure.** We separated player and ball records, sorted frames within each sprint attempt, and measured distance along the tracked path from the first frame. We took the median sensor speed between 25 and 35 yards, then the median across each player's attempts. This captures sustained late-sprint speed near the end of the dash.

**NFL measure.** We kept go routes where receivers lined up wide or in the slot and were flagged as having no motion at the snap. We excluded penalty-nullified plays. We aligned each track to the snap and used 26 frames from that instant through 2.5 seconds after it. We checked for missing readings and implausible coordinate jumps. For each route we used the 95th-percentile speed, which is less sensitive to a single reading than the maximum. The outcome was the player's median across eligible routes.

![Speed recorded in one training receiver's Combine dash and rookie go route](figures/01_speed_windows.png)

*Figure 1. The shaded band marks the Combine distance window. The dashed horizontal line marks the NFL route's 95th-percentile speed.*

## Test on a later draft class

We required both official sprint times, usable tracked dash speed, and at least five eligible go routes. This left **64 receivers and 2,730 routes**. We fitted linear regressions using 46 receivers from the 2023 and 2024 classes, then evaluated them on **18 receivers and 690 routes** from the 2025 class. Each receiver contributed one outcome and counted equally in the test errors. All models used the same players.

## What we found

| Model | Test MAE (yd/s) | Test RMSE (yd/s) |
|---|---:|---:|
| Training median | 0.275 | 0.337 |
| 40 time | 0.276 | 0.341 |
| 40 time + tracked speed | 0.249 | 0.312 |
| 40 time + 10-yard split | 0.293 | 0.357 |
| Both times + tracked speed | 0.259 | 0.328 |

*Table 1. Mean absolute error (MAE) and root mean squared error (RMSE) on the 2025 draft class. Lower is better.*

Adding tracked late speed to the 40 time lowered average absolute error from **0.276 to 0.249 yd/s**, a **9.7% reduction**. The paired 95% bootstrap interval for the change was **-0.050 to -0.004 yd/s**. We resampled held-out receivers with the fitted models held fixed.

The comparison also favored tracking when both models already used the official 10-yard split. Error fell from 0.293 to 0.259 yd/s, with a paired interval of -0.060 to -0.009 yd/s. Requiring at least ten routes kept the direction of the primary result (0.235 to 0.207 yd/s across 15 test receivers).

The 40-time model performed about as well as a constant training median. Among training receivers with the same 40 time, an extra 1 yd/s of tracked late speed corresponded to 0.47 yd/s higher predicted go-route speed.

![Relationship between tracked late speed and stopwatch prediction errors for 18 held-out receivers](figures/02_heldout_speed_residuals.png)

*Figure 2. Each dot is a 2025 receiver. The horizontal axis shows tracked late speed relative to what the 40 time suggests. The vertical axis shows NFL go-route speed relative to the stopwatch prediction. The dashed adjustment was fitted in 2023-2024.*

## How scouts can use it

For prospects with similar 40 times, scouts can compare the late portion of the sprint trace and look for the same speed on vertical routes in film. The improvement was modest, and coverage, alignment, and play design can affect how much speed a receiver shows in games.

The evaluation covers one later draft class and players with enough tracked rookie go routes. The bootstrap captures uncertainty across those test players. More draft classes would help establish how stable the improvement is over time.

The companion notebook reproduces the cleaning, tracking features, figures, and held-out tests from the official competition CSVs. It credits the team's nine file-level EDA notebooks. [NFL Big Data Bowl 2027](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/overview)
