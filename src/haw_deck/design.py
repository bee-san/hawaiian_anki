"""Card design: palettes (light and dark), WCAG contrast checks, CSS, and templates.

The palettes are defined once here; the CSS is generated from them and the contrast
check reads the same values, so the published ratios match what ships.
"""

from __future__ import annotations

LIGHT = {
    "bg": "#f4ecdf",        # warm sand
    "surface": "#fffaf2",   # card paper
    "ink": "#2a241e",       # dark ink
    "muted": "#5c5246",     # secondary text
    "teal": "#0d6566",      # lagoon teal (labels, links)
    "lehua": "#a3303b",     # muted lehua red (target highlight)
    "rule": "#dccdb6",      # borders and rules
    "chip": "#e9f2f0",      # part-of-speech chip background
}

DARK = {
    "bg": "#121719",
    "surface": "#1b2225",
    "ink": "#ece5d8",
    "muted": "#b9b0a3",
    "teal": "#79cfc7",
    "lehua": "#f4949a",
    "rule": "#33403f",
    "chip": "#203230",
}

# (foreground, background, minimum ratio, what it is)
CONTRAST_PAIRS = [
    ("ink", "surface", 4.5, "body text on card"),
    ("ink", "bg", 4.5, "body text on page"),
    ("muted", "surface", 4.5, "secondary text"),
    ("teal", "surface", 4.5, "labels"),
    ("teal", "chip", 4.5, "part-of-speech chip"),
    ("lehua", "surface", 4.5, "highlighted target"),
]


def _luminance(hex_colour: str) -> float:
    h = hex_colour.lstrip("#")
    rgb = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(fg: str, bg: str) -> float:
    a, b = _luminance(fg), _luminance(bg)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def contrast_report() -> list[dict]:
    rows = []
    for mode, pal in (("light", LIGHT), ("dark", DARK)):
        for fg, bg, minimum, what in CONTRAST_PAIRS:
            ratio = contrast(pal[fg], pal[bg])
            rows.append(
                {"mode": mode, "pair": f"{fg} on {bg}", "what": what, "ratio": round(ratio, 2),
                 "minimum": minimum, "ok": ratio >= minimum}
            )
    return rows


def _vars(pal: dict) -> str:
    return " ".join(f"--{k}: {v};" for k, v in pal.items())


FONT_FACES = """
@font-face { font-family: "HawSerif"; src: url("_haw_serif_regular.woff2") format("woff2"); font-weight: 400; font-style: normal; font-display: swap; }
@font-face { font-family: "HawSerif"; src: url("_haw_serif_bold.woff2") format("woff2"); font-weight: 700; font-style: normal; font-display: swap; }
@font-face { font-family: "HawSerif"; src: url("_haw_serif_italic.woff2") format("woff2"); font-weight: 400; font-style: italic; font-display: swap; }
@font-face { font-family: "HawSans"; src: url("_haw_sans_regular.woff2") format("woff2"); font-weight: 400; font-style: normal; font-display: swap; }
@font-face { font-family: "HawSans"; src: url("_haw_sans_bold.woff2") format("woff2"); font-weight: 700; font-style: normal; font-display: swap; }
"""


def css() -> str:
    dark_selectors = ".nightMode .haw, .night_mode .haw, .haw.nightMode, .haw.night_mode"
    page_dark = ".card.nightMode, .card.night_mode, .nightMode .card, .night_mode .card, html.nightMode, html.night_mode"
    return (
        FONT_FACES
        + f"""
.card {{ margin: 0; padding: 0; background: {LIGHT['bg']}; color: {LIGHT['ink']}; }}
{page_dark} {{ background: {DARK['bg']}; color: {DARK['ink']}; }}
.haw {{ {_vars(LIGHT)}
  box-sizing: border-box; max-width: 34rem; margin: 0 auto; padding: 1.25rem 1rem 1.75rem;
  font-family: "HawSans", "Noto Sans", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  font-size: clamp(1rem, 0.95rem + 0.4vw, 1.125rem); line-height: 1.55; color: var(--ink);
  text-align: left; overflow-wrap: anywhere; word-break: normal; hyphens: manual; }}
{dark_selectors} {{ {_vars(DARK)} }}
.haw *, .haw *::before, .haw *::after {{ box-sizing: border-box; }}
.haw .sheet {{ background: var(--surface); border: 1px solid var(--rule); border-radius: 16px;
  padding: 1.25rem 1.1rem 1.1rem; box-shadow: 0 1px 2px rgba(0,0,0,0.06); }}
.haw .target {{ font-family: "HawSerif", "Noto Serif", Georgia, serif; font-weight: 700;
  font-size: clamp(2rem, 1.6rem + 3vw, 2.9rem); line-height: 1.15; letter-spacing: 0.005em;
  text-align: center; margin: 0.35rem 0 1rem; color: var(--ink); }}
.haw .example {{ font-family: "HawSerif", "Noto Serif", Georgia, serif; font-size: clamp(1.15rem, 1.05rem + 0.8vw, 1.4rem);
  line-height: 1.5; text-align: center; margin: 0 0 0.9rem; color: var(--ink); }}
.haw .hl {{ color: var(--lehua); font-weight: 700; }}
.haw .hl u {{ text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 0.18em; }}
.haw .prompt {{ text-align: center; color: var(--muted); font-size: 0.95em; margin-top: 1.1rem; }}
.haw hr#answer {{ border: 0; border-top: 1px solid var(--rule); margin: 1rem 0 1.1rem; }}
.haw .meaning {{ font-size: clamp(1.3rem, 1.15rem + 1vw, 1.6rem); font-weight: 700; line-height: 1.3;
  text-align: center; color: var(--ink); margin: 0 0 0.45rem; }}
.haw .pos {{ text-align: center; margin: 0 0 1rem; }}
.haw .chip {{ display: inline-block; background: var(--chip); color: var(--teal); border: 1px solid var(--rule);
  border-radius: 999px; padding: 0.1rem 0.7rem; font-size: 0.85em; }}
.haw .label {{ display: block; color: var(--teal); font-size: 0.78em; font-weight: 700; letter-spacing: 0.06em;
  text-transform: uppercase; margin: 0 0 0.2rem; }}
.haw .translation, .haw .notes {{ margin: 0 0 0.95rem; }}
.haw .translation .text {{ font-style: normal; }}
.haw .notes {{ color: var(--ink); }}
.haw i.hw {{ font-family: "HawSerif", "Noto Serif", Georgia, serif; font-style: italic; }}
.haw details.more {{ border-top: 1px solid var(--rule); padding-top: 0.6rem; color: var(--muted); font-size: 0.92em; }}
.haw details.more summary {{ cursor: pointer; color: var(--teal); font-weight: 700; padding: 0.35rem 0; min-height: 44px;
  display: flex; align-items: center; }}
.haw details.more ul {{ margin: 0.2rem 0 0.2rem 1.1rem; padding: 0; }}
.haw details.more li {{ margin: 0.15rem 0; }}
.haw .audio {{ display: flex; align-items: center; gap: 0.5rem; margin: 0.25rem 0; }}
.haw .audio-label {{ color: var(--teal); font-weight: 700; font-size: 0.85em; }}
.haw .credit {{ color: var(--muted); font-size: 0.8em; margin: 0.25rem 0 0.8rem; }}
.haw .replay-button svg {{ width: 36px; height: 36px; }}
@media (max-width: 360px) {{ .haw {{ padding: 0.9rem 0.6rem 1.25rem; }} .haw .sheet {{ padding: 1rem 0.8rem; }} }}
"""
    )


FRONT = """<div class="haw front"><div class="sheet">
<div class="target" lang="haw">{{Hawaiian}}</div>
<div class="example" lang="haw">{{Example}}</div>
<div class="prompt">What does this mean here?</div>
</div></div>"""

BACK = """<div class="haw back"><div class="sheet">
<div class="target" lang="haw">{{Hawaiian}}</div>
<div class="example" lang="haw">{{Example}}</div>
<hr id=answer>
<div class="meaning">{{Meaning}}</div>
<div class="pos"><span class="chip">{{PartOfSpeech}}</span></div>
<div class="translation"><span class="label">Example</span><span class="text">{{ExampleTranslation}}</span></div>
<div class="notes"><span class="label">Note</span>{{Notes}}</div>
{{#WordAudio}}<div class="audio"><span class="audio-label">Word · human recording</span>{{WordAudio}}</div>{{/WordAudio}}
{{#SentenceAudio}}<div class="audio"><span class="audio-label">Sentence · human recording</span>{{SentenceAudio}}</div>{{/SentenceAudio}}
{{#AudioCredit}}<div class="credit">{{AudioCredit}}</div>{{/AudioCredit}}
<details class="more"><summary>More</summary>{{Details}}</details>
</div></div>"""
