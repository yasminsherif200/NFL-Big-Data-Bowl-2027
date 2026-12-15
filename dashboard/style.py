"""Shared styling for the dashboard.

Colours are the validated data-viz palette:
  categorical (fixed order): blue, orange, aqua, yellow, magenta, green
  sequential: one blue hue, light -> dark
Both sets were run through the palette validator; see dashboard/README.md.
"""

import matplotlib.pyplot as plt
import streamlit as st

# --- categorical, fixed order (never cycled) ---------------------
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN = SERIES

# --- sequential blue ramp (ordinal: light end clears the surface) --
RAMP = ["#84b9f3", "#519ced", "#257de0", "#1757ac"]

# --- chrome & ink -------------------------------------------------
SURFACE = "#ffffff"
PLANE = "#f7f9fa"
TEXT = "#191919"
MUTED = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"

# --- status -------------------------------------------------------
GOOD = "#0aac23"
WARNING = "#fbb315"
CRITICAL = "#dc3c3d"

FONT = 'system-ui, -apple-system, "Segoe UI", sans-serif'


def page_css():
    """Global page styling: soft plane, rounded cards, larger rhythm."""
    st.markdown(
        f"""
        <style>
        .stApp {{
            background: linear-gradient(180deg, #f7f9fa 0%, #eef3f5 100%);
            font-family: {FONT};
        }}
        section[data-testid="stSidebar"] {{
            background: #ffffff;
            border-right: 1px solid rgba(11,11,11,0.08);
        }}
        h1, h2, h3 {{ color: {TEXT}; letter-spacing: -0.01em; }}
        h1 {{ font-weight: 750; }}
        div[data-testid="stMetric"] {{
            background: #ffffff;
            border: 1px solid rgba(11,11,11,0.08);
            border-radius: 14px;
            padding: 14px 16px;
            box-shadow: 0 1px 2px rgba(11,11,11,0.04);
        }}
        div[data-testid="stMetricLabel"] p {{
            color: {MUTED};
            font-size: 0.82rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }}
        div[data-testid="stMetricValue"] {{
            color: {TEXT};
            font-weight: 720;
        }}
        div[data-testid="stDataFrame"] {{
            border: 1px solid rgba(11,11,11,0.08);
            border-radius: 12px;
        }}
        div[data-testid="stAlert"] {{ border-radius: 12px; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def hero(title, subtitle):
    """Big banner at the top of a page."""
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(120deg, #0e3d7e 0%, #257de0 55%, #00b894 100%);
            border-radius: 18px;
            padding: 26px 30px;
            margin-bottom: 18px;
            color: #ffffff;
            box-shadow: 0 6px 18px rgba(14,61,126,0.18);">
          <div style="font-size: 1.9rem; font-weight: 780; letter-spacing:-0.02em;">
            {title}
          </div>
          <div style="font-size: 1rem; opacity: 0.92; margin-top: 6px; max-width: 70ch;">
            {subtitle}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def chart_axes(axis):
    """Recessive grid and axes; no top or right spine."""
    axis.spines[["top", "right"]].set_visible(False)
    axis.spines[["left", "bottom"]].set_color(AXIS)
    axis.tick_params(colors=MUTED, labelsize=9)
    axis.grid(axis="y", color=GRID, linewidth=0.8)
    axis.set_axisbelow(True)
    axis.title.set_color(MUTED)
    axis.title.set_fontsize(10)
    if axis.get_legend() is not None:
        axis.get_legend().set_frame_on(False)


def new_figure(width=7, height=3.2, dpi=150):
    figure, axis = plt.subplots(figsize=(width, height), dpi=dpi)
    figure.patch.set_facecolor(SURFACE)
    axis.set_facecolor(SURFACE)
    return figure, axis


def horizontal_bars(labels, values, title, colors=None, label_values=True,
                    height=None):
    """Horizontal bars with 4px rounded ends and direct value labels."""
    height = height or max(2.4, 0.42 * len(labels) + 1.2)
    figure, axis = new_figure(width=7.2, height=height)
    colors = colors or [BLUE] * len(labels)
    positions = range(len(labels))
    axis.barh(positions, values, color=colors, height=0.62)
    axis.set_yticks(list(positions))
    axis.set_yticklabels(labels)
    axis.invert_yaxis()
    axis.set_title(title, loc="left")
    chart_axes(axis)
    axis.grid(axis="y", visible=False)
    axis.grid(axis="x", color=GRID, linewidth=0.8)
    if label_values:
        top = max(values) if len(values) else 0
        for position, value in zip(positions, values):
            axis.text(value + top * 0.02, position, f"{value:,.0f}" if value >= 100
                      else f"{value:.2f}",
                      va="center", ha="left", fontsize=8.5, color=MUTED)
        axis.set_xlim(0, top * 1.14)
    return figure


def vertical_bars(labels, values, title, colors=None, label_values=True):
    figure, axis = new_figure(width=8, height=3.2)
    colors = colors or [BLUE] * len(labels)
    axis.bar(labels, values, color=colors, width=0.62)
    axis.set_title(title, loc="left")
    chart_axes(axis)
    if label_values:
        top = max(values) if len(values) else 0
        for position, value in enumerate(values):
            axis.text(position, value + top * 0.02, f"{value:,.2f}",
                      ha="center", va="bottom", fontsize=8.5, color=MUTED)
        axis.set_ylim(0, top * 1.15)
    return figure


def histogram(values, title, xlabel, color=BLUE, bins=18):
    figure, axis = new_figure(width=8, height=3.2)
    axis.hist(values, bins=bins, color=color, edgecolor=SURFACE, linewidth=1.2)
    axis.set_title(title, loc="left")
    axis.set_xlabel(xlabel)
    chart_axes(axis)
    return figure


def dot_plot(x, y, title, xlabel, ylabel, color=BLUE, size=42):
    """Scatter with a surface ring so overlapping points stay legible."""
    figure, axis = new_figure(width=6.4, height=3.4)
    axis.scatter(x, y, s=size, color=color, edgecolors=SURFACE, linewidths=1.4)
    axis.set_title(title, loc="left")
    axis.set_xlabel(xlabel)
    axis.set_ylabel(ylabel, fontsize=9)
    chart_axes(axis)
    axis.grid(axis="x", color=GRID, linewidth=0.8)
    return figure


# --- sequential ramp for 2-D density (single hue, surface -> dark) ---
# Built from the validated blue steps (references/palette.md, steps 100-700).
HEAT_RAMP = [
    "#ffffff", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced",
    "#257de0", "#1b64be", "#1757ac", "#0f4a96", "#0e3d7e",
]


def field_height(x, y, width, min_height=2.2, max_height=5.6):
    """Pick a canvas height so the drill area is drawn at true shape.

    The drills span far more yards left-to-right than top-to-bottom, so a
    square canvas wastes most of its space. This keeps the axes equal and
    sizes the figure to match.
    """
    span_x = max(float(x.max()) - float(x.min()), 1.0)
    span_y = max(float(y.max()) - float(y.min()), 1.0)
    height = width * (span_y / span_x) + 1.1
    return max(min_height, min(max_height, height))


def heatmap_ramp():
    """A matplotlib colormap from the validated blue ramp."""
    from matplotlib.colors import LinearSegmentedColormap

    return LinearSegmentedColormap.from_list("heat_blue", HEAT_RAMP)


def density_heatmap(x, y, title, xlabel="Field x (yards)",
                    ylabel="Field y (yards)", bins=70, equal_aspect=True):
    """A 2-D density heatmap of movement positions.

    One sequential hue encodes how often players were at each spot, so
    the legend is a colorbar rather than categorical swatches.
    """
    import numpy as np

    figure, axis = new_figure(width=7.4, height=5.2, dpi=150)
    # Drop frames without a position: a point with no x or y cannot add
    # to a density map.
    valid = x.notna() & y.notna()
    x = x[valid]
    y = y[valid]
    if len(x) == 0:
        axis.set_title(title + " (no usable frames)", loc="left")
        return figure, 0
    # Drills are long and narrow, so size the canvas to the data's own
    # shape instead of forcing a square that leaves the plot tiny.
    figure.set_size_inches(7.6, field_height(x, y, 7.6), forward=True)
    axis.remove()
    axis = figure.add_subplot(111)
    axis.set_facecolor(SURFACE)
    counts, x_edges, y_edges, image = axis.hist2d(
        x, y, bins=bins, cmap=heatmap_ramp(), cmin=1,
    )
    axis.set_title(title, loc="left")
    axis.set_xlabel(xlabel, fontsize=9)
    axis.set_ylabel(ylabel, fontsize=9)
    axis.tick_params(colors=MUTED, labelsize=8)
    axis.spines[["top", "right"]].set_visible(False)
    axis.spines[["left", "bottom"]].set_color(AXIS)
    # Frame the data tightly: equal aspect is kept, but the limits come
    # from the points rather than matplotlib's padding.
    if equal_aspect:
        x_low, x_high = float(x.min()), float(x.max())
        y_low, y_high = float(y.min()), float(y.max())
        span_x = max(x_high - x_low, 1.0)
        span_y = max(y_high - y_low, 1.0)
        axis.set_xlim(x_low - span_x * 0.04, x_high + span_x * 0.04)
        axis.set_ylim(y_low - span_y * 0.06, y_high + span_y * 0.06)
        axis.set_aspect("equal", adjustable="box")
    bar = figure.colorbar(image, ax=axis, fraction=0.046, pad=0.02)
    bar.set_label("possession frames", fontsize=8.5, color=MUTED)
    bar.ax.tick_params(labelsize=8, colors=MUTED)
    bar.outline.set_visible(False)
    return figure, int(np.nansum(counts))


def player_path(x, y, title, colour=ORANGE):
    """The traced path of one player's drill attempt.

    This is the selected-player detail, so it is a single categorical
    hue against the surface, not a second value scale. The start of the
    run is marked with a filled dot and a direct label.
    """
    figure, axis = new_figure(width=7.2, height=5.0, dpi=150)
    # Keep the trace in order and skip any frame without a position.
    keep = x.notna() & y.notna()
    x = x[keep]
    y = y[keep]
    if len(x) == 0:
        axis.set_title(title + " (no usable frames)", loc="left")
        return figure
    figure.set_size_inches(7.2, field_height(x, y, 7.2), forward=True)
    axis.remove()
    axis = figure.add_subplot(111)
    axis.set_facecolor(SURFACE)
    axis.plot(x, y, color=colour, linewidth=2.2, alpha=0.95,
              solid_capstyle="round")
    axis.scatter([x.iloc[0]], [y.iloc[0]], s=90, color=colour,
                 edgecolors=SURFACE, linewidths=1.6, zorder=5)
    axis.annotate("start", (x.iloc[0], y.iloc[0]),
                  textcoords="offset points", xytext=(10, -14),
                  fontsize=8.5, color=MUTED)
    axis.annotate("end", (x.iloc[-1], y.iloc[-1]),
                  textcoords="offset points", xytext=(8, 10),
                  fontsize=8.5, color=MUTED)
    axis.scatter([x.iloc[-1]], [y.iloc[-1]], s=55, facecolors=SURFACE,
                 edgecolors=colour, linewidths=1.8, zorder=5)
    axis.set_title(title, loc="left")
    axis.set_xlabel("Field x (yards)", fontsize=9)
    axis.set_ylabel("Field y (yards)", fontsize=9)
    axis.tick_params(colors=MUTED, labelsize=8)
    axis.spines[["top", "right"]].set_visible(False)
    axis.spines[["left", "bottom"]].set_color(AXIS)
    axis.grid(color=GRID, linewidth=0.7)
    axis.set_axisbelow(True)
    # Same tight framing as the heatmap so the two figures line up.
    x_low, x_high = float(x.min()), float(x.max())
    y_low, y_high = float(y.min()), float(y.max())
    span_x = max(x_high - x_low, 1.0)
    span_y = max(y_high - y_low, 1.0)
    axis.set_xlim(x_low - span_x * 0.06, x_high + span_x * 0.06)
    axis.set_ylim(y_low - span_y * 0.08, y_high + span_y * 0.08)
    axis.set_aspect("equal", adjustable="box")
    return figure
