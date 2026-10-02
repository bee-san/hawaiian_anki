"""Render every card in a headless browser, measure overflow, take screenshots, and
write the searchable offline preview.

Input is the HTML that Anki's own backend rendered (build/rendered.json, written by
`haw-deck check-anki`), so previews show exactly what Anki produces. The page wrapper
mimics Anki's card container: <body class="card"> plus the night-mode classes that
desktop Anki (`nightMode night_mode`), AnkiDroid (`night_mode`) and AnkiMobile
(`nightMode`) add.
"""

from __future__ import annotations

import base64
import html
import json
import re
from pathlib import Path

from . import fonts

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build"
SHOTS = ROOT / "docs" / "screenshots"

WIDTHS = {"320": 320, "390": 390, "desktop": 1024}
MODES = {"light": "", "dark": "nightMode night_mode"}
# Cards chosen for screenshots: a short word, the longest headwords/examples, a split
# construction, a long story-stage example, and a culture note.
SHOWCASE = ["aloha", "ke-nei", "kulanakauhale", "aina-hoopulapula", "aupuni-kuikawa", "akula", "kuleana"]


def _font_css() -> str:
    """Inline the bundled fonts as data URLs so the standalone preview works offline."""
    out = []
    for path in fonts.font_files():
        data = base64.b64encode(path.read_bytes()).decode()
        out.append((path.name, f"data:font/woff2;base64,{data}"))
    return "\n".join(f'/* {name} */' for name, _ in out), dict(out)


def _with_inline_fonts(card_html: str, urls: dict[str, str]) -> str:
    for name, data_url in urls.items():
        card_html = card_html.replace(f'url("{name}")', f'url("{data_url}")')
    return card_html


def page(card_html: str, mode: str, urls: dict[str, str]) -> str:
    cls = MODES[mode]
    return (
        "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        "<style>html,body{margin:0;padding:0}</style></head>"
        f"<body class=\"card {cls}\">{_with_inline_fonts(card_html, urls)}</body></html>"
    )


MEASURE_JS = """() => {
  const doc = document.documentElement;
  const vw = doc.clientWidth;
  let worst = 0, culprit = '';
  for (const el of document.querySelectorAll('.haw *')) {
    const r = el.getBoundingClientRect();
    if (r.width === 0) continue;
    const over = Math.max(r.right - vw, -r.left);
    if (over > worst) { worst = over; culprit = el.tagName + '.' + el.className + ': ' + (el.textContent || '').slice(0, 40); }
  }
  const fontsOk = [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family);
  return {scrollWidth: doc.scrollWidth, clientWidth: vw, worst: worst, culprit: culprit, fonts: fontsOk};
}"""


def check_overflow(rendered: list[dict], widths=(320,), modes=("light", "dark")) -> dict:
    from playwright.sync_api import sync_playwright

    _, urls = _font_css()
    problems = []
    checked = 0
    fonts_seen = set()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for width in widths:
            ctx = browser.new_context(viewport={"width": width, "height": 800}, device_scale_factor=1)
            pg = ctx.new_page()
            for mode in modes:
                for card in rendered:
                    for side in ("question", "answer"):
                        pg.set_content(page(card[side], mode, urls), wait_until="load")
                        if side == "answer":
                            pg.evaluate("() => document.querySelectorAll('details').forEach(d => d.open = true)")
                        pg.evaluate("() => document.fonts.ready")
                        m = pg.evaluate(MEASURE_JS)
                        fonts_seen.update(m["fonts"])
                        checked += 1
                        if m["scrollWidth"] > m["clientWidth"] or m["worst"] > 0.5:
                            problems.append({"key": card["key"], "side": side, "mode": mode, "width": width, **m})
            ctx.close()
        browser.close()
    return {"renders_checked": checked, "widths": list(widths), "modes": list(modes),
            "overflow_problems": problems, "fonts_loaded": sorted(fonts_seen)}


def screenshots(rendered: list[dict], keys=SHOWCASE) -> list[Path]:
    from playwright.sync_api import sync_playwright

    _, urls = _font_css()
    by_key = {c["key"]: c for c in rendered}
    SHOTS.mkdir(parents=True, exist_ok=True)
    written = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for wname, width in WIDTHS.items():
            ctx = browser.new_context(viewport={"width": width, "height": 900}, device_scale_factor=1)
            pg = ctx.new_page()
            for mode in MODES:
                for key in keys:
                    card = by_key[key]
                    for side in ("question", "answer"):
                        pg.set_content(page(card[side], mode, urls), wait_until="load")
                        if side == "answer":
                            pg.evaluate("() => document.querySelectorAll('details').forEach(d => d.open = true)")
                        pg.evaluate("() => document.fonts.ready")
                        out = SHOTS / f"{key}-{'front' if side == 'question' else 'back'}-{mode}-{wname}.png"
                        pg.screenshot(path=str(out), full_page=True)
                        written.append(out)
            ctx.close()
        browser.close()
    return written


def _strip_style(card_html: str) -> str:
    return re.sub(r"<style>.*?</style>", "", card_html, flags=re.S)


def offline_preview(rendered: list[dict], dest: Path) -> Path:
    """One searchable HTML file with every card's front and back."""
    _, urls = _font_css()
    style = re.search(r"<style>(.*?)</style>", rendered[0]["question"], flags=re.S).group(1)
    style = _with_inline_fonts(style, urls)
    rows = []
    for c in rendered:
        q = _strip_style(c["question"])
        a = _strip_style(c["answer"])
        search = html.escape(re.sub(r"<[^>]+>", " ", a).lower(), quote=True)
        rows.append(
            f'<section class="pv" data-s="{search}"><h2>#{c["position"]} · {html.escape(c["key"])}</h2>'
            f'<div class="pair"><div class="side"><div class="cap">Front</div>{q}</div>'
            f'<div class="side"><div class="cap">Back</div>{a}</div></div></section>'
        )
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hawaiian From Zero · 1.5K — offline preview</title>
<style>{style}
body {{ margin: 0; font-family: system-ui, sans-serif; }}
header.top {{ position: sticky; top: 0; z-index: 2; padding: .6rem 1rem; background: #fffaf2; border-bottom: 1px solid #dccdb6;
  display: flex; flex-wrap: wrap; gap: .5rem 1rem; align-items: center; box-sizing: border-box; }}
header.top #q {{ font-size: 1rem; padding: .4rem .6rem; width: min(30rem, 100%); box-sizing: border-box; }}
header.top label {{ white-space: nowrap; }}
section.pv {{ border-bottom: 1px solid #dccdb6; padding: .5rem 0 1rem; }}
section.pv h2 {{ font-size: .85rem; color: #5c5246; margin: .4rem 1rem; }}
.pair {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: .5rem; }}
.cap {{ font-size: .75rem; color: #5c5246; margin: 0 1rem; }}
</style></head>
<body class="card">
<header class="top"><input id="q" type="search" placeholder="Search Hawaiian or English…" aria-label="Search cards">
<label><input id="dark" type="checkbox"> Dark mode</label> <span id="n"></span></header>
<main>{''.join(rows)}</main>
<script>
const q = document.getElementById('q'), n = document.getElementById('n');
const secs = [...document.querySelectorAll('section.pv')];
function run() {{ const t = q.value.toLowerCase().trim(); let k = 0;
  for (const s of secs) {{ const show = !t || s.dataset.s.includes(t); s.style.display = show ? '' : 'none'; if (show) k++; }}
  n.textContent = k + ' of ' + secs.length + ' cards'; }}
q.addEventListener('input', run); run();
document.getElementById('dark').addEventListener('change', e => {{
  document.body.classList.toggle('nightMode', e.target.checked); document.body.classList.toggle('night_mode', e.target.checked); }});
</script></body></html>"""
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(doc, encoding="utf-8")
    return dest


def load_rendered() -> list[dict]:
    return json.loads((BUILD / "rendered.json").read_text(encoding="utf-8"))
