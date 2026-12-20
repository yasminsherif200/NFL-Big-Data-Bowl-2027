"""Build the 10-15 minute presentation deck for the NFL Big Data Bowl project.

    python make_presentation.py

Writes Presentation_NFL_Big_Data_Bowl_2027.pptx (16:9, 12 slides) with
speaker notes on every slide. Content comes from the repository only.
"""

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# ------------------------------------------------------------------ palette
INK = RGBColor(0x0B, 0x2A, 0x6B)
INK_SOFT = RGBColor(0x17, 0x3C, 0x8A)
CYAN = RGBColor(0x00, 0xA3, 0xBF)
PURPLE = RGBColor(0x6B, 0x46, 0xC1)
ORANGE = RGBColor(0xE8, 0x76, 0x1C)
GREEN = RGBColor(0x15, 0x80, 0x3D)
MUTED = RGBColor(0x5C, 0x6C, 0x82)
LIGHT = RGBColor(0x9A, 0xA6, 0xB6)
BG = RGBColor(0xF7, 0xF9, 0xFC)
CARD = RGBColor(0xFF, 0xFF, 0xFF)
LINE = RGBColor(0xDC, 0xE6, 0xF0)
SOFT_BLUE = RGBColor(0xE8, 0xEF, 0xF9)
SOFT_ORANGE = RGBColor(0xFF, 0xF4, 0xE8)
SOFT_GREEN = RGBColor(0xEC, 0xF6, 0xEE)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "Segoe UI"
W, H = 13.333, 7.5

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


# ------------------------------------------------------------------ helpers
def new_slide(bg=BG):
    slide = prs.slides.add_slide(BLANK)
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = bg
    return slide


def text_box(slide, x, y, w, h, text, size=18, color=INK, bold=False,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False,
             font=FONT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.word_wrap = True
    frame.margin_left = 0
    frame.margin_right = 0
    frame.margin_top = 0
    frame.margin_bottom = 0
    frame.vertical_anchor = anchor
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    run = paragraph.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = font
    return box


def bullets(slide, x, y, w, h, items, size=17, color=INK, bullet_color=None,
            space=8, bold_lead=False):
    """items: list of strings, or (lead, rest) tuples for bold lead-in."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.word_wrap = True
    frame.margin_left = 0
    frame.margin_right = 0
    frame.margin_top = 0
    frame.margin_bottom = 0

    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.space_after = Pt(space)
        dot = paragraph.add_run()
        dot.text = "•  "
        dot.font.size = Pt(size)
        dot.font.color.rgb = bullet_color or CYAN
        dot.font.name = FONT
        dot.font.bold = True

        if isinstance(item, tuple):
            lead, rest = item
            run = paragraph.add_run()
            run.text = lead + " "
            run.font.size = Pt(size)
            run.font.bold = True
            run.font.color.rgb = color
            run.font.name = FONT
            run2 = paragraph.add_run()
            run2.text = rest
            run2.font.size = Pt(size)
            run2.font.color.rgb = color
            run2.font.name = FONT
        else:
            run = paragraph.add_run()
            run.text = item
            run.font.size = Pt(size)
            run.font.color.rgb = color
            run.font.name = FONT
    return box


def card(slide, x, y, w, h, fill=CARD, line=LINE, radius=0.06):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.adjustments[0] = radius
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(1)
    shape.shadow.inherit = False
    return shape


def bar(slide, x, y, w, h, color):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def header(slide, kicker, title, accent=CYAN, size=32):
    bar(slide, 0.6, 0.55, 0.55, 0.07, accent)
    text_box(slide, 0.6, 0.72, 11.8, 0.35, kicker.upper(), 12, accent, bold=True)
    text_box(slide, 0.6, 1.04, 12.0, 0.9, title, size, INK, bold=True)


def footer(slide, number, total=12):
    bar(slide, 0.6, 6.95, 12.13, 0.012, LINE)
    text_box(slide, 0.6, 7.04, 9.0, 0.3,
             "NFL Big Data Bowl 2027  ·  DEPI  ·  Track: Microsoft Machine Learning Engineer",
             9, LIGHT)
    text_box(slide, 11.9, 7.04, 0.83, 0.3, f"{number} / {total}", 9, LIGHT,
             align=PP_ALIGN.RIGHT)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def stat(slide, x, y, w, value, label, color=INK, value_size=40, label_size=12):
    card(slide, x, y, w, 1.12)
    text_box(slide, x + 0.22, y + 0.14, w - 0.44, 0.6, value, value_size, color,
             bold=True)
    text_box(slide, x + 0.22, y + 0.72, w - 0.44, 0.3, label, label_size, MUTED)


# ==================================================================
# Slide 1 — Title
# ==================================================================
slide = new_slide(INK)
# decorative top band
bar(slide, 0, 0, W, 0.12, CYAN)

text_box(slide, 0.9, 1.15, 10.5, 0.4, "NFL BIG DATA BOWL 2027", 15, CYAN,
         bold=True)

# Two deliberate lines so the title never collides with anything below it.
title_box = slide.shapes.add_textbox(Inches(0.9), Inches(1.7),
                                     Inches(11.6), Inches(1.6))
title_frame = title_box.text_frame
title_frame.word_wrap = True
title_frame.margin_left = 0
title_frame.margin_right = 0
title_frame.margin_top = 0
title_frame.margin_bottom = 0
for index, line in enumerate(["Reading Route Speed", "from the 40-Yard Dash"]):
    paragraph = title_frame.paragraphs[0] if index == 0 else title_frame.add_paragraph()
    run = paragraph.add_run()
    run.text = line
    run.font.size = Pt(46)
    run.font.bold = True
    run.font.color.rgb = WHITE
    run.font.name = FONT

bar(slide, 0.9, 3.55, 1.1, 0.06, CYAN)
text_box(slide, 0.9, 3.78, 10.8, 0.6,
         "Turning Combine tracking into a scouting edge", 24,
         RGBColor(0xC9, 0xDB, 0xF5))
text_box(slide, 0.9, 5.6, 11.5, 0.4,
         "DEPI  ·  Track: Microsoft Machine Learning Engineer  ·  2023–2025 draft classes",
         13, RGBColor(0x9F, 0xB8, 0xDE))
text_box(slide, 0.9, 6.2, 11.5, 0.4,
         "From one stopwatch number to the full shape of a sprint — and what it says about Sundays.",
         13, RGBColor(0x9F, 0xB8, 0xDE), italic=True)
notes(slide,
      "Good morning. Our project is about a simple question: does the way a "
      "receiver builds speed in the 40-yard dash tell us anything about how "
      "fast he moves in an NFL game? We'll spend most of the time on why "
      "this matters to a team and what a scout can do with it, and keep the "
      "modelling part short. About 12 minutes.")

# ==================================================================
# Slide 2 — The problem
# ==================================================================
slide = new_slide()
header(slide, "The problem", "The stopwatch records one number. Movement tells the story.", size=27)

card(slide, 0.6, 2.15, 5.95, 3.9)
text_box(slide, 0.95, 2.45, 5.3, 0.4, "What the stopwatch sees", 15, MUTED, bold=True)
text_box(slide, 0.95, 2.95, 5.3, 1.1, "4.40 s", 60, INK, bold=True)
text_box(slide, 0.95, 4.15, 5.2, 0.5, "One result per sprint. Same for everyone.", 16, MUTED)

card(slide, 6.78, 2.15, 5.95, 3.9)
text_box(slide, 7.13, 2.45, 5.3, 0.4, "What the tracking sees", 15, MUTED, bold=True)
bullets(slide, 7.13, 3.0, 5.3, 2.8, [
    ("Acceleration:", "how quickly speed arrives"),
    ("Late speed:", "how fast the receiver is at 25–35 yards"),
    ("Top speed:", "the ceiling of the sprint"),
    ("Shape:", "two 4.40s can be built differently"),
], size=17, space=12, bullet_color=CYAN)

text_box(slide, 0.6, 6.25, 12.1, 0.5,
         "Scouts have to decide whether speed translates to the field — often from a single number.",
         16, INK_SOFT, italic=True)
footer(slide, 2)
notes(slide,
      "Every spring the Combine measures hundreds of prospects the same way. "
      "The 40-yard dash gives one number per player. But two receivers can run "
      "the same 4.40 and get there completely differently: one explodes off "
      "the line and fades, the other keeps building speed. The stopwatch "
      "can't tell them apart. That gap is the problem we set out to measure.")

# ==================================================================
# Slide 3 — Why it matters
# ==================================================================
slide = new_slide()
header(slide, "Why it matters", "Small edges in player evaluation are worth a lot.")

value_cards = [
    (0.6, "High-stakes decisions",
     "Draft picks are scarce and expensive. Better information improves every pick.",
     INK),
    (4.72, "One fair test",
     "The Combine is the one moment every prospect is measured the same way.",
     CYAN),
    (8.84, "Data already exists",
     "Sensors already record the full sprint. The question is whether it adds signal.",
     PURPLE),
]
for x, title, body, colour in value_cards:
    card(slide, x, 2.2, 3.89, 2.5)
    bar(slide, x, 2.2, 3.89, 0.09, colour)
    text_box(slide, x + 0.28, 2.55, 3.35, 0.6, title, 19, INK, bold=True)
    text_box(slide, x + 0.28, 3.25, 3.35, 1.2, body, 14, MUTED)

card(slide, 0.6, 5.0, 12.13, 1.25, fill=SOFT_BLUE, line=None)
text_box(slide, 0.95, 5.2, 11.4, 0.9,
         "Value: sharper tie-breaks between similar prospects, evidence-based scouting, "
         "and no new hardware — just the data already captured.", 17, INK_SOFT)
footer(slide, 3)
notes(slide,
      "Why should a team care? Player evaluation is one of the highest-leverage "
      "decisions a front office makes. The Combine exists precisely to compare "
      "prospects fairly. And the tracking data is already being collected — "
      "so the only question is whether it contains signal worth using. If it "
      "does, it sharpens the tie-breaks scouts already make.")

# ==================================================================
# Slide 4 — The question
# ==================================================================
slide = new_slide()
header(slide, "Our question", "Deliberately narrow: one position, one drill, one outcome.", size=27)

chips = [
    (0.6, "Position", "Wide receiver", INK),
    (4.72, "Drill", "40-yard dash", CYAN),
    (8.84, "Outcome", "Rookie route speed", PURPLE),
]
for x, label, value, colour in chips:
    card(slide, x, 2.3, 3.89, 1.7)
    bar(slide, x, 2.3, 0.09, 1.7, colour)
    text_box(slide, x + 0.35, 2.55, 3.2, 0.35, label.upper(), 11, colour, bold=True)
    text_box(slide, x + 0.35, 2.98, 3.2, 0.6, value, 24, INK, bold=True)

text_box(slide, 0.6, 4.4, 12.1, 0.4, "Why so narrow?", 18, INK, bold=True)
bullets(slide, 0.6, 4.9, 12.0, 1.6, [
    "The competition brief rewards depth over breadth — one small aspect done well.",
    "With 68 receivers, focus keeps the claim honest and the evidence defensible.",
    "A narrow result is easier for a scout to trust and act on.",
], size=16, space=10, bullet_color=CYAN)
footer(slide, 4)
notes(slide,
      "We deliberately kept the scope tiny. One position — wide receiver. One "
      "drill — the 40-yard dash. One outcome — route speed in the rookie "
      "season. That's the brief: one small aspect done well. It also keeps the "
      "sample honest. With a few dozen players, a narrow claim is the only one "
      "we can defend.")

# ==================================================================
# Slide 5 — The data
# ==================================================================
slide = new_slide()
header(slide, "The data", "From 107 Combine receivers to 68 study players.")

funnel = [
    ("107", "Combine wide receivers (2023–2025)", 7.6, INK),
    ("97", "with an official 40-yard time", 6.8, INK_SOFT),
    ("94", "with usable tracked dash data", 6.1, CYAN),
    ("68", "study receivers (also ≥5 rookie routes)", 5.3, GREEN),
]
y = 2.25
for value, label, width, colour in funnel:
    bar(slide, 0.6, y, width, 0.72, colour)
    text_box(slide, 0.85, y + 0.12, 1.2, 0.5, value, 26, WHITE, bold=True)
    text_box(slide, 2.05, y + 0.2, 5.4, 0.4, label, 14, WHITE)
    y += 0.9

card(slide, 8.55, 2.25, 4.18, 3.33)
text_box(slide, 8.85, 2.5, 3.6, 0.35, "AT A GLANCE", 11, MUTED, bold=True)
bullets(slide, 8.85, 2.95, 3.6, 2.5, [
    ("13,574", "rookie routes"),
    ("22.6M", "game-tracking frames"),
    ("9", "audit notebooks"),
    ("3", "draft classes"),
], size=17, space=12, bullet_color=CYAN)

text_box(slide, 0.6, 6.1, 12.1, 0.5,
         "Every receiver gets one observation window: his rookie regular season.",
         15, INK_SOFT, italic=True)
footer(slide, 5)
notes(slide,
      "Here is the funnel. 107 receivers took part in the Combine drills across "
      "the 2023 to 2025 classes. 97 had an official 40 time. 94 had usable "
      "tracked dash data. And 68 also had at least five clean routes in their "
      "rookie NFL season. Those 68 players produced 13,574 routes. One design "
      "choice matters: every player is measured on his rookie season only, so "
      "each class gets the same window.")

# ==================================================================
# Slide 6 — From dash to route speed (technical, small)
# ==================================================================
slide = new_slide()
header(slide, "How it works", "From the shape of a sprint to speed on the field.")

card(slide, 0.6, 2.1, 5.95, 4.1)
bar(slide, 0.6, 2.1, 5.95, 0.09, CYAN)
text_box(slide, 0.95, 2.4, 5.3, 0.4, "DASH FEATURES — tracked 40", 12, CYAN, bold=True)
bullets(slide, 0.95, 2.95, 5.3, 3.0, [
    ("Late dash speed —", "median speed between 25 and 35 yards"),
    ("Max speed —", "top speed in the sprint"),
    ("Speed at 10 yards —", "how fast the start is"),
    ("Late acceleration —", "speed at 35 minus speed at 25"),
    ("Time to 90% of top speed —", "how quickly speed arrives"),
    ("Official 40 time + 10-yard split", ""),
], size=14, space=8, bullet_color=CYAN)

card(slide, 6.78, 2.1, 5.95, 4.1)
bar(slide, 6.78, 2.1, 5.95, 0.09, PURPLE)
text_box(slide, 7.13, 2.4, 5.3, 0.4, "TARGET — rookie route speed", 12, PURPLE, bold=True)
bullets(slide, 7.13, 2.95, 5.3, 3.0, [
    ("95th-percentile speed", "0–2.5 s after the snap"),
    ("Route-type adjusted —", "compared with other receivers on the same route"),
    ("Median across routes", "for each player"),
    ("Rookie season only —", "same window for every draft class"),
], size=15, space=11, bullet_color=PURPLE)
footer(slide, 6)
notes(slide,
      "Two sides. On the left, the dash: we measure six things from the tracked "
      "sprint, including late speed between 25 and 35 yards. On the right, the "
      "target: the player's route speed in his rookie season — the 95th "
      "percentile in the first two and a half seconds after the snap, compared "
      "with other receivers running the same route type. Both sides come from "
      "the same raw tracking data.")

# ==================================================================
# Slide 7 — Model (technical, small)
# ==================================================================
slide = new_slide()
header(slide, "The model", "Simple by design — and validated on unseen classes.")

model_cards = [
    (0.6, "40 time only", "The stopwatch baseline", MUTED),
    (4.72, "40 time + late speed", "The two-feature model", GREEN),
    (8.84, "All dash features", "Does more help?", ORANGE),
]
for x, title, sub, colour in model_cards:
    card(slide, x, 2.2, 3.89, 1.55)
    bar(slide, x, 2.2, 3.89, 0.09, colour)
    text_box(slide, x + 0.28, 2.5, 3.35, 0.45, title, 19, INK, bold=True)
    text_box(slide, x + 0.28, 3.05, 3.35, 0.4, sub, 14, MUTED)

card(slide, 0.6, 4.1, 12.13, 2.3, fill=SOFT_BLUE, line=None)
text_box(slide, 0.95, 4.3, 11.4, 0.35, "VALIDATION", 11, INK_SOFT, bold=True)
bullets(slide, 0.95, 4.75, 11.3, 1.5, [
    ("Leave-one-class-out —", "train on two draft classes, test on the third; every player is predicted once."),
    ("Bootstrap —", "confidence interval for the change in error."),
    ("Also tested —", "random forest and gradient boosting; neither beat the two-feature model."),
], size=14, space=8, bullet_color=INK_SOFT)
footer(slide, 7)
notes(slide,
      "The model is deliberately simple: three linear regressions. One uses "
      "only the 40 time. One adds tracked late speed. One uses all six dash "
      "features. To avoid fooling ourselves we used leave-one-class-out "
      "validation: train on two draft classes, test on the third, rotate. We "
      "also tried random forests and gradient boosting — they did not help at "
      "this sample size, which is itself a useful finding.")

# ==================================================================
# Slide 8 — Results
# ==================================================================
slide = new_slide()
header(slide, "Results", "Late-sprint speed adds real — if modest — signal.")

stat(slide, 0.6, 2.15, 2.75, "0.214", "held-out error (was 0.232)", INK, 40, 11)
stat(slide, 3.5, 2.15, 2.75, "−7.8%", "lower error than 40 time alone", GREEN, 40, 11)
stat(slide, 0.6, 3.45, 5.65, "−0.032 to −0.004", "95% bootstrap interval for the change", INK_SOFT, 26, 11)

card(slide, 0.6, 4.75, 5.65, 1.85)
text_box(slide, 0.9, 4.95, 5.05, 0.35, "ROBUST TO THE 10-YARD SPLIT", 11, MUTED, bold=True)
text_box(slide, 0.9, 5.35, 5.05, 0.9,
         "Adding tracked speed on top of both official times still lowered error: 0.234 → 0.214.",
         15, INK)

slide.shapes.add_picture("kaggle submissions/figures/03_mae_by_model.png",
                         Inches(6.55), Inches(2.15), width=Inches(6.18))
footer(slide, 8)
notes(slide,
      "The headline: held-out error falls from 0.232 to 0.214 yards per second "
      "— about 7.8 percent lower. The bootstrap interval stays below zero, so "
      "the direction holds across the held-out players. And the same pattern "
      "appears even when the official 10-yard split is already in the model. "
      "The chart on the right shows each model's error, with the three "
      "class-level values as dots.")

# ==================================================================
# Slide 9 — What a scout can do with it
# ==================================================================
slide = new_slide()
header(slide, "The value in practice", "What a scout can do with it.")

card(slide, 0.6, 2.1, 6.0, 4.5)
text_box(slide, 0.95, 2.35, 5.3, 0.35, "A TIE-BREAKER FOR SIMILAR 40s", 12, CYAN, bold=True)
bullets(slide, 0.95, 2.85, 5.3, 3.2, [
    ("Late-speed residual —", "actual late-dash speed minus what the 40 time predicts."),
    ("Above expectation —", "keeps adding speed through 25–35 yards; worth a closer look on film."),
    ("Below expectation —", "the stopwatch flatters him late; check the tape."),
    ("Use next to film —", "not instead of it."),
], size=15, space=12, bullet_color=CYAN)

card(slide, 6.85, 2.1, 5.88, 4.5)
text_box(slide, 7.15, 2.35, 5.3, 0.35, "2025 CLASS — FURTHEST FROM EXPECTATION", 12, MUTED, bold=True)
rows = [
    ("Isaiah Bond", "4.39 s", "+0.28", GREEN),
    ("Arian Smith", "4.36 s", "+0.13", GREEN),
    ("Jimmy Horn", "4.46 s", "+0.07", GREEN),
    ("Jalen Royals", "4.42 s", "−0.13", ORANGE),
    ("Jayden Higgins", "4.47 s", "−0.20", ORANGE),
    ("Konata Mumpfield", "4.59 s", "−0.22", ORANGE),
]
ry = 2.85
for name, forty, residual, colour in rows:
    text_box(slide, 7.15, ry, 2.4, 0.35, name, 14, INK, bold=True)
    text_box(slide, 9.55, ry, 1.2, 0.35, forty, 14, MUTED)
    text_box(slide, 11.05, ry, 1.2, 0.35, residual, 14, colour, bold=True,
             align=PP_ALIGN.RIGHT)
    bar(slide, 7.15, ry + 0.42, 5.2, 0.008, LINE)
    ry += 0.55
footer(slide, 9)
notes(slide,
      "What does a scout actually do with this? For two receivers with similar "
      "40 times, look at the late portion of the sprint trace. We compute a "
      "late-speed residual: how much faster or slower the player was late in "
      "the dash than his 40 time would predict. On the right are the 2025 "
      "receivers furthest from expectation. Isaiah Bond added about a quarter "
      "of a yard per second more than his 4.39 suggests; Konata Mumpfield was "
      "below his. It's a tie-breaker next to film, not a replacement.")

# ==================================================================
# Slide 10 — What we tested and rejected
# ==================================================================
slide = new_slide()
header(slide, "Honest limits", "What we tested and rejected.")

card(slide, 0.6, 2.1, 5.95, 3.3)
bar(slide, 0.6, 2.1, 5.95, 0.09, ORANGE)
text_box(slide, 0.95, 2.4, 5.3, 0.4, "SEPARATION AT PASS FORWARD", 12, ORANGE, bold=True)
text_box(slide, 0.95, 2.95, 5.3, 2.2,
         "Every model did worse than a constant baseline. No dash feature "
         "correlated meaningfully with separation (|r| ≤ 0.11).\n\n"
         "Separation is about coverage, route and timing — not straight-line speed.",
         15, INK)

card(slide, 6.78, 2.1, 5.95, 3.3)
bar(slide, 6.78, 2.1, 5.95, 0.09, MUTED)
text_box(slide, 7.13, 2.4, 5.3, 0.4, "MORE COMPLEXITY DID NOT HELP", 12, MUTED, bold=True)
text_box(slide, 7.13, 2.95, 5.3, 2.2,
         "Random forest and gradient boosting did not beat the simple "
         "two-feature model. All dash features scored 0.222 vs 0.214.\n\n"
         "At 68 receivers, extra flexibility mostly fits noise.",
         15, INK)

text_box(slide, 0.6, 5.7, 12.1, 0.5,
         "The signal is narrow. Simple wins — and we say so.", 18, INK_SOFT,
         bold=True, italic=True)
footer(slide, 10)
notes(slide,
      "Two things we tried that did not work, and we report them. First, "
      "predicting separation at pass forward: every model was worse than "
      "predicting the average, and no dash feature correlated with it. Second, "
      "more complex models — random forests and gradient boosting — did not "
      "beat the simple two-feature regression. The signal is narrow, and "
      "simple wins. Saying that clearly is part of being useful.")

# ==================================================================
# Slide 11 — Deliverables
# ==================================================================
slide = new_slide()
header(slide, "What we delivered", "Everything is reproducible and ready to use.")

deliverables = [
    (0.6, 2.15, "3 trained models", "Linear regressions saved as .pkl with metadata", INK),
    (4.72, 2.15, "7-page dashboard", "Drill and game heatmaps, results, live predictor", CYAN),
    (8.84, 2.15, "Prediction demo", "Enter dash values, get route speed", PURPLE),
    (0.6, 4.25, "Kaggle writeup", "Markdown report + self-contained notebook", GREEN),
    (4.72, 4.25, "Project guide", "PDF walkthrough of every file and step", ORANGE),
    (8.84, 4.25, "Data model", "ERD covering all seven tables and columns", INK_SOFT),
]
for x, y, title, body, colour in deliverables:
    card(slide, x, y, 3.89, 1.85)
    bar(slide, x, y, 0.09, 1.85, colour)
    text_box(slide, x + 0.35, y + 0.3, 3.3, 0.45, title, 18, INK, bold=True)
    text_box(slide, x + 0.35, y + 0.85, 3.3, 0.8, body, 13, MUTED)
footer(slide, 11)
notes(slide,
      "What we leave behind: three trained models with metadata; a seven-page "
      "Streamlit dashboard with drill and game heatmaps and a live predictor; "
      "a single-player demo; the Kaggle writeup in Markdown and as a "
      "notebook; the ERD; and a project guide that explains every file. "
      "Everything is reproducible from the raw competition CSVs.")

# ==================================================================
# Slide 12 — Takeaway
# ==================================================================
slide = new_slide(INK)
bar(slide, 0, 0, W, 0.12, CYAN)
text_box(slide, 0.9, 1.2, 11.5, 0.4, "TAKEAWAY", 13, CYAN, bold=True)
text_box(slide, 0.9, 1.7, 11.6, 1.2,
         "The 40-yard dash is not one number.", 40, WHITE, bold=True)
text_box(slide, 0.9, 3.0, 10.8, 1.0,
         "Late-sprint tracking adds small but real information about how fast a "
         "receiver moves in his rookie season.", 22, RGBColor(0xC9, 0xDB, 0xF5))

text_box(slide, 0.9, 4.55, 11.5, 0.35, "NEXT", 12, CYAN, bold=True)
bullets(slide, 0.9, 4.95, 11.5, 1.4, [
    "More draft classes to test stability across seasons",
    "Extend to other positions and drills — defensive backs, linemen",
    "Add coverage and game context; connect to production outcomes",
], size=16, color=WHITE, bullet_color=CYAN, space=6)

text_box(slide, 0.9, 6.55, 11.6, 0.5,
         "Use the stopwatch — then look at how the speed was built.",
         18, WHITE, bold=True, italic=True)
notes(slide,
      "To close: the 40-yard dash is not one number. How a receiver builds "
      "speed late in the sprint adds a small but real amount of information "
      "about how fast he moves on the field as a rookie. Next, we'd test more "
      "draft classes, extend the same idea to other positions and drills, and "
      "connect movement to production. Use the stopwatch — then look at how "
      "the speed was built. Thank you.")

prs.save("Presentation_NFL_Big_Data_Bowl_2027.pptx")
print("Wrote Presentation_NFL_Big_Data_Bowl_2027.pptx with", len(prs.slides), "slides")
