# Dashboard: NFL Big Data Bowl 2027

Seven pages built from the analysis notebooks:

1. **Overview** — dataset sizes, the question, the headline result.
2. **Data quality** — Combine test coverage, career exposure by class,
   the audit checks that mattered.
3. **Combine profile** — draft status, 40-time distribution by position,
   colleges, the drill library.
4. **Drill heatmap** — pick a position group and drill, see a density
   heatmap of every player's positions, then pick one player and trace
   his actual path.
5. **In-game movement** — route frequency, coverage types, alignments,
   receiver separation and cushion.
6. **Model results** — held-out error by model and by class, the features
   behind the prediction, scatter plots of the two dash measures.
7. **Try the model** — enter dash values, get a predicted route speed and
   a translation to a chosen route.

## Run it

From the project root:

    pip install -r dashboard/requirements.txt
    python dashboard/prepare_data.py      # once, or after data changes
    streamlit run dashboard/app.py

`prepare_data.py` builds the small tables in `dashboard/data` from the
competition CSVs. It must run at least once; the dashboard cannot read
the multi-gigabyte tracking files directly.

## How it is put together

    dashboard/
      app.py             the six pages
      prepare_data.py    builds dashboard/data from data/ and models/
      data/              small CSVs, a few MB in total
      requirements.txt

    models/              .pkl models used by the "Try the model" page
    data/                raw competition files (never read by the app)

The dashboard reads only `dashboard/data/*.csv` and `models/*.pkl`, so a
page loads in well under a second.

## Regenerating after a model change

1. Run `model training/train_route_speed_model.ipynb` to rebuild the
   `.pkl` files and the study tables in `models/`.
2. Run `python dashboard/prepare_data.py` to refresh the dashboard
   tables from those files.

## Styling and colour

All figures use one shared style module, `dashboard/style.py`.

The page chrome is NFL-themed: NFL navy `#013369`, NFL red `#d50a0a`,
gold `#c9a227`, and field-green line markings on the page background.
The sidebar is navy with a red edge, the hero banner carries yard lines,
headings and metric cards use red accents, and tables have a navy header.

The sidebar has a **Light mode / Dark mode** toggle. Both themes have
their own surface, text and border tokens, and the matplotlib figures are
drawn with the active theme's colours.

- **Categorical colours** (fixed order, never cycled): blue `#257de0`,
  orange `#f47230`, aqua `#00b894`, yellow `#f2a600`, magenta `#ee7fac`,
  green `#008a17` (light) and `#338ced`, `#e76624`, `#00a888`,
  `#d28e05`, `#e24d8b`, `#0aac23` (dark).
- **Sequential ramp**: one blue hue, `#84b9f3` to `#1757ac`.
- **Status colours**: good `#0aac23`, warning `#fbb315`, critical `#dc3c3d`.
- **Heatmaps**: warm yellow → orange → red sequential scale.

The categorical sets and the blue ramp were checked with a palette
validator for lightness, chroma, colour-blind separation, and contrast.
Bar charts carry direct value labels, so colour never has to carry
meaning alone.
