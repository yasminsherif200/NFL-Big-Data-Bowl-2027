"""Shared styling for the dashboard.

Two themes: light and dark. Every colour used by a figure or a page comes
from the active theme's palette, so switching the toggle restyles the
whole app and all matplotlib charts together.

Colour logic
------------
* Categorical slots (identity) — a fixed order, never cycled. Chosen to
  stay distinguishable on both a white and a near-black surface.
* Sequential heat scale — yellow -> orange -> red (requested for the
  movement heatmaps), light to dark.
* Status colours — good / warning / critical, reserved for state.
"""

import matplotlib.pyplot as plt
import streamlit as st

# ------------------------------------------------------------------ light
LIGHT = {
    "name": "light",
    "plane_top": "#ffffff",
    "plane_bottom": "#e9f0ee",
    "surface": "#ffffff",
    "card": "#ffffff",
    "text": "#0d1b2a",
    "muted": "#5a6b7b",
    "grid": "#e2e9e6",
    "axis": "#c3d1c8",
    "border": "rgba(13,27,42,0.10)",
    "shadow": "rgba(13,27,42,0.06)",
    # NFL shield palette for the chrome (navy, red, field green, gold)
    "hero_from": "#013369",
    "hero_mid": "#0b3f8f",
    "hero_to": "#d50a0a",
    "hero_shadow": "rgba(1,51,105,0.30)",
    "sidebar": "#0b2240",
    "sidebar_text": "#f4f8ff",
    "sidebar_muted": "#9fb3d1",
    "accent": "#d50a0a",
    "gold": "#c9a227",
    "field_line": "rgba(1,51,105,0.045)",
    "table_head": "#013369",
    "table_head_text": "#ffffff",
    # categorical — fixed order, never cycled (NFL-flavoured, validated on white)
    "series": ["#1f55a8", "#d50a0a", "#c99700", "#2e7d32", "#6b3fa0", "#008b9c"],
    "series_muted": "#9db4d6",
    # sequential ramp (bars ordered by size)
    "ramp": ["#84b9f3", "#519ced", "#257de0", "#1757ac"],
    # status
    "good": "#0aac23",
    "warning": "#fbb315",
    "critical": "#dc3c3d",
    "soft_blue": "#eef4ff",
    "soft_green": "#ecfdf3",
    "soft_orange": "#fff7ed",
    "soft_red": "#fef2f2",
}

# ------------------------------------------------------------------ dark
DARK = {
    "name": "dark",
    "plane_top": "#061428",
    "plane_bottom": "#0a1b33",
    "surface": "#0f1f38",
    "card": "#0f1f38",
    "text": "#e8eef7",
    "muted": "#94a3b8",
    "grid": "#1d314d",
    "axis": "#35506f",
    "border": "rgba(232,238,247,0.12)",
    "shadow": "rgba(0,0,0,0.45)",
    "hero_from": "#013369",
    "hero_mid": "#0b3f8f",
    "hero_to": "#d50a0a",
    "hero_shadow": "rgba(0,0,0,0.45)",
    "sidebar": "#05101f",
    "sidebar_text": "#e8eef7",
    "sidebar_muted": "#8ea5c4",
    "accent": "#ff5a4a",
    "gold": "#e0b23a",
    "field_line": "rgba(120,170,255,0.05)",
    "table_head": "#17376b",
    "table_head_text": "#ffffff",
    # brighter steps so they clear the dark surface (NFL-flavoured,
    # validated on #0f1f38)
    "series": ["#4f8be0", "#e8524a", "#159aad", "#c08f00", "#8d6fe0", "#2f9e4f"],
    "series_muted": "#3f5a80",
    "ramp": ["#1757ac", "#257de0", "#519ced", "#84b9f3"],
    "good": "#0aac23",
    "warning": "#fbb315",
    "critical": "#dc3c3d",
    "soft_blue": "#16233d",
    "soft_green": "#122a1d",
    "soft_orange": "#2c1d0f",
    "soft_red": "#2c1518",
}

# Warm heat scale: yellow -> orange -> red, shared by both themes. The
# light ramp ends in a dark red; the dark ramp stops at a brighter red so
# the top of the scale still clears the dark chart surface.
HEAT_RAMP_LIGHT = [
    "#fff3b0", "#ffe066", "#ffc233", "#ff9f1c",
    "#ff7a1a", "#f4511e", "#e03131", "#b91c1c", "#8f1414",
]
HEAT_RAMP_DARK = [
    "#fff3b0", "#ffe066", "#ffc233", "#ff9f1c",
    "#ff7a1a", "#ff5722", "#ff4d4d", "#f03e3e", "#e03131",
]
HEAT_RAMP = HEAT_RAMP_LIGHT

FONT = 'system-ui, -apple-system, "Segoe UI", sans-serif'

THEME_KEY = "theme_mode"


# ------------------------------------------------------------------ state
def init_theme():
    """Create the theme state on first run and return the active palette."""
    if THEME_KEY not in st.session_state:
        # Follow the browser's preference on first load if available.
        preferred = "light"
        try:
            if st.context.theme.type == "dark":
                preferred = "dark"
        except Exception:
            pass
        st.session_state[THEME_KEY] = preferred
    return theme()


def theme():
    return DARK if st.session_state.get(THEME_KEY, "light") == "dark" else LIGHT


def ramp_colors(count):
    """One hue, darker = more, for an ordered set of `count` bars.

    Interpolates across the active theme's ramp so the largest value gets
    the darkest step and the smallest the lightest.
    """
    t = theme()
    ramp = t["ramp"]
    if count <= 1:
        return [ramp[-1]] * count

    def channel(colour, offset):
        return int(colour[offset:offset + 2], 16)

    out = []
    for index in range(count):
        position = index / (count - 1) * (len(ramp) - 1)
        low = int(position)
        high = min(low + 1, len(ramp) - 1)
        fraction = position - low
        mixed = "#%02x%02x%02x" % tuple(
            round(channel(ramp[low], o) * (1 - fraction)
                  + channel(ramp[high], o) * fraction)
            for o in (1, 3, 5)
        )
        out.append(mixed)
    return out


def theme_toggle():
    """A labelled toggle in the sidebar that switches light <-> dark."""
    dark = st.session_state.get(THEME_KEY, "light") == "dark"
    label = "🌙  Dark mode" if dark else "☀️  Light mode"
    st.sidebar.toggle(
        label,
        value=dark,
        key="theme_toggle",
        on_change=_apply_toggle,
    )


def _apply_toggle():
    st.session_state[THEME_KEY] = (
        "dark" if st.session_state.get("theme_toggle") else "light"
    )


# ------------------------------------------------------------------ css
def page_css():
    """Global page styling for the active theme."""
    t = theme()
    dark = t["name"] == "dark"

    # Native Streamlit widgets (selectbox, inputs, radio, toggle, header)
    # take their colours from Streamlit's own theme, which is fixed to light
    # in config.toml. In dark mode we override those surfaces here so the
    # whole page matches. Light mode needs none of this.
    widget_css = ""
    if dark:
        widget_css = f"""
        [data-testid="stHeader"], [data-testid="stToolbar"] {{
            background: {t['plane_top']} !important;
        }}
        [data-testid="stHeader"] * {{ color: {t['text']} !important; }}
        /* Selectbox and combobox */
        [data-testid="stSelectbox"] [role="group"] {{
            background: {t['card']} !important;
            border-color: {t['axis']} !important;
        }}
        [data-testid="stSelectbox"] input,
        [data-testid="stSelectbox"] button {{
            background: transparent !important;
            color: {t['text']} !important;
        }}
        /* Number input */
        [data-testid="stNumberInputContainer"] {{
            background: {t['card']} !important;
            border-color: {t['axis']} !important;
        }}
        [data-testid="stNumberInputField"] {{
            background: transparent !important;
            color: {t['text']} !important;
        }}
        [data-testid="stNumberInputStepDown"],
        [data-testid="stNumberInputStepUp"] {{
            background: {t['card']} !important;
            color: {t['text']} !important;
        }}
        /* Radio group */
        [data-testid="stRadio"] label,
        [data-testid="stRadio"] p {{ color: {t['text']} !important; }}
        /* Toggle / checkbox */
        [data-testid="stCheckbox"] label,
        [data-testid="stCheckbox"] p {{ color: {t['text']} !important; }}
        /* Widget labels */
        [data-testid="stWidgetLabel"] p {{ color: {t['text']} !important; }}
        /* Expanders and alerts keep readable surfaces */
        [data-testid="stExpander"] {{
            background: {t['card']} !important;
            border-color: {t['border']} !important;
        }}
        [data-testid="stExpander"] * {{ color: {t['text']} !important; }}
        /* Native alerts (st.info, st.warning, st.success) */
        [data-testid="stAlert"],
        [data-testid="stAlertContainer"] {{
            background: {t['card']} !important;
            border-color: {t['border']} !important;
        }}
        [data-testid="stAlert"] *,
        [data-testid="stAlertContainer"] *,
        [data-testid="stAlert"] p {{ color: {t['text']} !important; }}
        /* Fullscreen / element-toolbar button on charts and tables.
           Streamlit draws these icons dark; make them light and give the
           hover chip a visible surface on the dark page. */
        [data-testid="stElementToolbar"] {{
            background: {t['card']} !important;
            border: 1px solid {t['border']} !important;
            border-radius: 8px !important;
        }}
        [data-testid="stElementToolbar"] button,
        [data-testid="stElementToolbarButton"],
        [data-testid="stElementToolbarButton"] *,
        [data-testid="stElementToolbar"] svg,
        [data-testid="stElementToolbar"] span,
        [data-testid="stFullScreenFrame"] button,
        [data-testid="stFullScreenFrame"] svg {{
            color: {t['text']} !important;
            fill: {t['text']} !important;
        }}
        [data-testid="stElementToolbar"] button:hover,
        [data-testid="stElementToolbarButton"]:hover {{
            background: {t['soft_blue']} !important;
        }}
        """
        # Popovers / dropdown menus render in a portal at the body level.
        widget_css += f"""
        [role="listbox"], [role="option"], .react-aria-Popover,
        .react-aria-ListBox {{
            background: {t['card']} !important;
            color: {t['text']} !important;
            border-color: {t['border']} !important;
        }}
        [role="option"]:hover, [role="option"][data-focused] {{
            background: {t['soft_blue']} !important;
        }}
        """

    st.markdown(
        f"""
        <style>
        .stApp {{
            background:
                repeating-linear-gradient(90deg, {t['field_line']} 0 2px,
                                          transparent 2px 150px),
                linear-gradient(180deg, {t['plane_top']} 0%, {t['plane_bottom']} 100%);
            font-family: {FONT};
            color: {t['text']};
        }}
        section[data-testid="stSidebar"] {{
            background: {t['sidebar']};
            border-right: 3px solid {t['accent']};
        }}
        section[data-testid="stSidebar"] * {{ color: {t['sidebar_text']} !important; }}
        section[data-testid="stSidebar"] .nfl-gold {{ color: #ffd166 !important; }}
        section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{
            color: {t['sidebar_muted']} !important;
        }}
        h1, h2, h3 {{ color: {t['text']}; letter-spacing: -0.01em; }}
        h1 {{ font-weight: 750; }}
        h3 {{
            border-left: 5px solid {t['accent']};
            padding-left: 12px;
        }}
        p, span, label {{ color: {t['text']}; }}
        div[data-testid="stMetric"] {{
            background: {t['card']};
            border: 1px solid {t['border']};
            border-left: 5px solid {t['accent']};
            border-radius: 14px;
            padding: 14px 16px;
            box-shadow: 0 1px 2px {t['shadow']};
        }}
        div[data-testid="stMetricLabel"] p {{
            color: {t['muted']};
            font-size: 0.82rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }}
        div[data-testid="stMetricValue"] {{ color: {t['text']}; font-weight: 720; }}
        div[data-testid="stDataFrame"] {{
            border: 1px solid {t['border']};
            border-radius: 12px;
        }}
        div[data-testid="stAlert"] {{ border-radius: 12px; }}
        .stCaption, div[data-testid="stCaptionContainer"] p {{ color: {t['muted']}; }}
        {widget_css}
        </style>
        """,
        unsafe_allow_html=True,
    )


def show_table(frame, max_rows=40):
    """Render a small DataFrame as a themed HTML table.

    st.dataframe draws on a canvas whose colours come from Streamlit's
    theme, so it stays light in dark mode. A plain HTML table follows
    the active theme instead.
    """
    t = theme()
    rows = frame.head(max_rows)
    head = "".join(f"<th>{col}</th>" for col in rows.columns)
    body = []
    for _, row in rows.iterrows():
        cells = "".join(f"<td>{value}</td>" for value in row.tolist())
        body.append(f"<tr>{cells}</tr>")
    st.markdown(
        f"""
        <div style="overflow-x:auto;border:1px solid {t['border']};
                    border-radius:12px;background:{t['card']};">
        <table style="width:100%;border-collapse:collapse;font-size:0.88rem;">
          <thead>
            <tr style="background:{t['table_head']};">{head}</tr>
          </thead>
          <tbody>{''.join(body)}</tbody>
        </table>
        </div>
        <style>
        table th {{ text-align:left;padding:9px 14px;color:{t['table_head_text']};
                    font-weight:700;border-bottom:1px solid {t['border']}; }}
        table td {{ padding:8px 14px;color:{t['text']};
                    border-bottom:1px solid {t['border']}; }}
        table tr:last-child td {{ border-bottom:none; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def hero(title, subtitle):
    """Big NFL-banner at the top of a page."""
    t = theme()
    st.markdown(
        f"""
        <div style="
            position: relative;
            overflow: hidden;
            background:
                repeating-linear-gradient(90deg, rgba(255,255,255,0.07) 0 2px,
                                          transparent 2px 92px),
                linear-gradient(120deg, {t['hero_from']} 0%,
                                {t['hero_mid']} 55%, {t['hero_to']} 100%);
            border-radius: 18px;
            padding: 26px 30px;
            margin-bottom: 18px;
            color: #ffffff;
            border-bottom: 5px solid {t['gold']};
            box-shadow: 0 8px 22px {t['hero_shadow']};">
          <div style="font-size: 0.78rem; font-weight: 800; letter-spacing: 0.18em;
                      color: #ffd166; text-transform: uppercase;">
            🏈 NFL Big Data Bowl 2027
          </div>
          <div style="font-size: 1.95rem; font-weight: 800; letter-spacing:-0.02em;
                      color:#ffffff; margin-top: 6px;">
            {title}
          </div>
          <div style="font-size: 1rem; opacity: 0.95; margin-top: 6px;
                      max-width: 70ch; color:#eaf2ff;">
            {subtitle}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------------ charts
def chart_axes(axis):
    """Recessive grid and axes; no top or right spine."""
    t = theme()
    axis.spines[["top", "right"]].set_visible(False)
    axis.spines[["left", "bottom"]].set_color(t["axis"])
    axis.tick_params(colors=t["muted"], labelsize=9)
    axis.grid(axis="y", color=t["grid"], linewidth=0.8)
    axis.set_axisbelow(True)
    axis.title.set_color(t["muted"])
    axis.title.set_fontsize(10)
    if axis.get_legend() is not None:
        axis.get_legend().set_frame_on(False)


def new_figure(width=7, height=3.2, dpi=150):
    t = theme()
    figure, axis = plt.subplots(figsize=(width, height), dpi=dpi)
    figure.patch.set_facecolor(t["surface"])
    axis.set_facecolor(t["surface"])
    return figure, axis


def horizontal_bars(labels, values, title, colors=None, label_values=True,
                    height=None):
    """Horizontal bars with direct value labels."""
    t = theme()
    height = height or max(2.4, 0.42 * len(labels) + 1.2)
    figure, axis = new_figure(width=7.2, height=height)
    colors = colors or [t["series"][0]] * len(labels)
    positions = range(len(labels))
    axis.barh(positions, values, color=colors, height=0.62)
    axis.set_yticks(list(positions))
    axis.set_yticklabels(labels)
    axis.invert_yaxis()
    axis.set_title(title, loc="left", color=t["muted"])
    chart_axes(axis)
    axis.grid(axis="y", visible=False)
    axis.grid(axis="x", color=t["grid"], linewidth=0.8)
    if label_values:
        top = max(values) if len(values) else 0
        for position, value in zip(positions, values):
            axis.text(value + top * 0.02, position, f"{value:,.0f}" if value >= 100
                      else f"{value:.2f}",
                      va="center", ha="left", fontsize=8.5, color=t["muted"])
        axis.set_xlim(0, top * 1.14)
    return figure


def vertical_bars(labels, values, title, colors=None, label_values=True):
    t = theme()
    figure, axis = new_figure(width=8, height=3.2)
    colors = colors or [t["series"][0]] * len(labels)
    axis.bar(labels, values, color=colors, width=0.62)
    axis.set_title(title, loc="left", color=t["muted"])
    chart_axes(axis)
    if label_values:
        top = max(values) if len(values) else 0
        for position, value in enumerate(values):
            axis.text(position, value + top * 0.02, f"{value:,.2f}",
                      ha="center", va="bottom", fontsize=8.5, color=t["muted"])
        axis.set_ylim(0, top * 1.15)
    return figure


def histogram(values, title, xlabel, color=None, bins=18):
    t = theme()
    color = color or t["series"][0]
    figure, axis = new_figure(width=8, height=3.2)
    axis.hist(values, bins=bins, color=color, edgecolor=t["surface"], linewidth=1.2)
    axis.set_title(title, loc="left", color=t["muted"])
    axis.set_xlabel(xlabel, color=t["muted"])
    chart_axes(axis)
    return figure


def dot_plot(x, y, title, xlabel, ylabel, color=None, size=42):
    """Scatter with a surface ring so overlapping points stay legible."""
    t = theme()
    color = color or t["series"][0]
    figure, axis = new_figure(width=6.4, height=3.4)
    axis.scatter(x, y, s=size, color=color, edgecolors=t["surface"], linewidths=1.4)
    axis.set_title(title, loc="left", color=t["muted"])
    axis.set_xlabel(xlabel, color=t["muted"])
    axis.set_ylabel(ylabel, fontsize=9, color=t["muted"])
    chart_axes(axis)
    axis.grid(axis="x", color=t["grid"], linewidth=0.8)
    return figure


def field_height(x, y, width, min_height=2.2, max_height=5.6):
    """Pick a canvas height so the drill area is drawn at true shape."""
    span_x = max(float(x.max()) - float(x.min()), 1.0)
    span_y = max(float(y.max()) - float(y.min()), 1.0)
    height = width * (span_y / span_x) + 1.1
    return max(min_height, min(max_height, height))


def heatmap_ramp():
    """Yellow -> orange -> red sequential colormap for density maps."""
    from matplotlib.colors import LinearSegmentedColormap

    t = theme()
    ramp = HEAT_RAMP_DARK if t["name"] == "dark" else HEAT_RAMP_LIGHT
    return LinearSegmentedColormap.from_list("heat_warm", ramp)


def density_heatmap(x, y, title, xlabel="Field x (yards)",
                    ylabel="Field y (yards)", bins=70, equal_aspect=True):
    """A 2-D density heatmap of movement positions on a warm scale."""
    import numpy as np

    t = theme()
    figure, axis = new_figure(width=7.4, height=5.2, dpi=150)
    valid = x.notna() & y.notna()
    x = x[valid]
    y = y[valid]
    if len(x) == 0:
        axis.set_title(title + " (no usable frames)", loc="left",
                       color=t["muted"])
        return figure, 0
    figure.set_size_inches(7.6, field_height(x, y, 7.6), forward=True)
    axis.remove()
    axis = figure.add_subplot(111)
    axis.set_facecolor(t["surface"])
    counts, x_edges, y_edges, image = axis.hist2d(
        x, y, bins=bins, cmap=heatmap_ramp(), cmin=1,
    )
    axis.set_title(title, loc="left", color=t["muted"])
    axis.set_xlabel(xlabel, fontsize=9, color=t["muted"])
    axis.set_ylabel(ylabel, fontsize=9, color=t["muted"])
    axis.tick_params(colors=t["muted"], labelsize=8)
    axis.spines[["top", "right"]].set_visible(False)
    axis.spines[["left", "bottom"]].set_color(t["axis"])
    if equal_aspect:
        x_low, x_high = float(x.min()), float(x.max())
        y_low, y_high = float(y.min()), float(y.max())
        span_x = max(x_high - x_low, 1.0)
        span_y = max(y_high - y_low, 1.0)
        axis.set_xlim(x_low - span_x * 0.04, x_high + span_x * 0.04)
        axis.set_ylim(y_low - span_y * 0.06, y_high + span_y * 0.06)
        axis.set_aspect("equal", adjustable="box")
    bar = figure.colorbar(image, ax=axis, fraction=0.046, pad=0.02)
    bar.set_label("possession frames", fontsize=8.5, color=t["muted"])
    bar.ax.tick_params(labelsize=8, colors=t["muted"])
    bar.outline.set_visible(False)
    return figure, int(np.nansum(counts))


def player_path(x, y, title, colour=None):
    """The traced path of one player's drill attempt."""
    t = theme()
    colour = colour or t["series"][1]
    figure, axis = new_figure(width=7.2, height=5.0, dpi=150)
    keep = x.notna() & y.notna()
    x = x[keep]
    y = y[keep]
    if len(x) == 0:
        axis.set_title(title + " (no usable frames)", loc="left",
                       color=t["muted"])
        return figure
    figure.set_size_inches(7.2, field_height(x, y, 7.2), forward=True)
    axis.remove()
    axis = figure.add_subplot(111)
    axis.set_facecolor(t["surface"])
    axis.plot(x, y, color=colour, linewidth=2.2, alpha=0.95,
              solid_capstyle="round")
    axis.scatter([x.iloc[0]], [y.iloc[0]], s=90, color=colour,
                 edgecolors=t["surface"], linewidths=1.6, zorder=5)
    axis.annotate("start", (x.iloc[0], y.iloc[0]),
                  textcoords="offset points", xytext=(10, -14),
                  fontsize=8.5, color=t["muted"])
    axis.annotate("end", (x.iloc[-1], y.iloc[-1]),
                  textcoords="offset points", xytext=(8, 10),
                  fontsize=8.5, color=t["muted"])
    axis.scatter([x.iloc[-1]], [y.iloc[-1]], s=55, facecolors=t["surface"],
                 edgecolors=colour, linewidths=1.8, zorder=5)
    axis.set_title(title, loc="left", color=t["muted"])
    axis.set_xlabel("Field x (yards)", fontsize=9, color=t["muted"])
    axis.set_ylabel("Field y (yards)", fontsize=9, color=t["muted"])
    axis.tick_params(colors=t["muted"], labelsize=8)
    axis.spines[["top", "right"]].set_visible(False)
    axis.spines[["left", "bottom"]].set_color(t["axis"])
    axis.grid(color=t["grid"], linewidth=0.7)
    axis.set_axisbelow(True)
    x_low, x_high = float(x.min()), float(x.max())
    y_low, y_high = float(y.min()), float(y.max())
    span_x = max(x_high - x_low, 1.0)
    span_y = max(y_high - y_low, 1.0)
    axis.set_xlim(x_low - span_x * 0.06, x_high + span_x * 0.06)
    axis.set_ylim(y_low - span_y * 0.08, y_high + span_y * 0.08)
    axis.set_aspect("equal", adjustable="box")
    return figure
