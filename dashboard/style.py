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
