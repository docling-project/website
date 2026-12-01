"""The hero carousel for the Granite Docling V2 launch (proposal D).

Four panels in the flow of the original hero demo, built from the same pages
as the 50-second tour. Each panel shows what lands in Docling (layout, reading
order, tables, pictures, one DoclingDocument) rather than the model's own
tokens or prompts. ``hero-demo.js`` drives it through the shared
``data-hero-demo`` / ``.hero-layer`` / ``.stage-dot`` contract.

Geometry is in the tour's 512 x 512 page space (x and y each normalised to
512), so the overlays line up with the page images at any size.
"""

from __future__ import annotations

from html import escape

from pyjsx import HTMLDontEscape

ASSETS = "/previews/granite-docling-v2/assets"
PAPER = (f"{ASSETS}/07a05353bc6c683118899dbf03b2c6f5.png", 1190, 1540)
EXAM = (f"{ASSETS}/08e286923c1c721e9961d807649faad5.png", 1271, 1951)
MANUAL = (f"{ASSETS}/c1c2c91e8ca47830a65ecac2e6c3985c.png", 1190, 1540)

TEXT, HEADING, FORMULA, PICTURE, CAPTION, FURNITURE = (
    "#198038", "#ba4e00", "#d02670", "#7c3aed", "#525252", "#8d8d8d",
)

# Panel 1: layout regions and reading order of the research-paper page.
PAPER_BOXES = [
    (117, 28, 394, 35, FURNITURE), (465, 28, 470, 35, FURNITURE),
    (42, 43, 244, 90, TEXT), (41, 91, 244, 211, TEXT), (41, 212, 244, 275, TEXT),
    (75, 282, 211, 289, HEADING), (41, 293, 244, 356, TEXT), (42, 357, 244, 372, TEXT),
    (61, 378, 244, 395, FORMULA), (42, 401, 182, 407, TEXT), (86, 413, 244, 429, FORMULA),
    (42, 434, 244, 465, TEXT), (278, 50, 465, 137, PICTURE), (267, 144, 470, 271, CAPTION),
    (267, 280, 470, 368, TEXT), (325, 371, 470, 391, FORMULA), (267, 393, 470, 424, TEXT),
    (313, 428, 470, 448, FORMULA), (267, 450, 470, 465, TEXT),
]
# The tour's path, converted from its 618 x 800 frame into page space.
_PATH_PX = [
    (308.4, 49.2), (564.3, 49.2), (172.6, 103.9), (172, 235.9), (172, 380.5),
    (172.6, 446.1), (172, 507), (172.6, 569.5), (184.1, 603.9), (135.2, 631.3),
    (199.2, 657.8), (172.6, 702.3), (448.4, 146.1), (444.8, 324.2), (444.8, 506.3),
    (479.8, 595.3), (444.8, 638.3), (472.6, 684.4), (444.8, 714.8),
]
PAPER_PATH = [(x * 512 / 618, y * 512 / 800) for x, y in _PATH_PX]

# Panel 3: the diagram on the Japanese manual page and the labels inside it.
MANUAL_PICTURE = (74, 33, 466, 222)
MANUAL_INNER_TEXT = [
    (87, 34, 178, 41), (225, 34, 337, 41), (368, 34, 452, 47), (153, 55, 173, 61),
    (305, 55, 325, 62), (144, 112, 184, 119), (297, 116, 338, 123), (441, 117, 460, 124),
    (148, 144, 208, 151), (332, 143, 393, 150), (237, 173, 314, 186),
]
MANUAL_CAPTION = (70, 229, 140, 236)

TABLE_ROWS = [
    ("1", "Gula", "7.500,00", "8.000,00", "11.000,00"),
    ("2", "Telur", "15.000,00", "18.500,00", "21.250,00"),
    ("3", "Terigu", "5.000,00", "6.500,00", "8.000,00"),
]


def _crop(image: tuple[str, int, int], box: tuple[float, float, float, float], alt: str, overlay: str) -> str:
    """A frame showing ``box`` of a page, with an SVG overlay in page space.

    The frame takes the crop's own aspect ratio, so the image never distorts
    and the 512-space overlay stays aligned.
    """
    src, width, height = image
    x0, y0, x1, y1 = box
    ratio = ((x1 - x0) * width) / ((y1 - y0) * height)
    inner = (
        f"left:{-x0 / (x1 - x0) * 100:.3f}%;top:{-y0 / (y1 - y0) * 100:.3f}%;"
        f"width:{512 / (x1 - x0) * 100:.3f}%;height:{512 / (y1 - y0) * 100:.3f}%"
    )
    return (
        f'<div class="gc-frame" style="aspect-ratio:{ratio:.4f}">'
        f'<div class="gc-frame-inner" style="{inner}">'
        f'<img src="{src}" alt="{escape(alt)}" loading="lazy" decoding="async" />'
        f'<svg viewBox="0 0 512 512" preserveAspectRatio="none" aria-hidden="true">{overlay}</svg>'
        f"</div></div>"
    )


def _rect(x0, y0, x1, y1, color, delay, fill=False, width=1.5) -> str:
    fill_attr = f'fill="{color}" fill-opacity="0.12"' if fill else 'fill="none"'
    return (
        f'<rect class="gc-in" style="--d:{delay:.2f}s" x="{x0}" y="{y0}" '
        f'width="{x1 - x0}" height="{y1 - y0}" {fill_attr} stroke="{color}" '
        f'stroke-width="{width}" vector-effect="non-scaling-stroke" rx="1" />'
    )


def _head(step: int, title: str) -> str:
    return (
        f'<div class="gc-head"><span class="gc-step">0{step} / 0{len(PANELS)}</span>'
        f'<span class="gc-title">{title}</span></div>'
    )


STATUE = f"{ASSETS}/6a51bd0fd0b8f7184143d978c07c4870.png"


def _panel_intro() -> str:
    """Opening card: the new model, with the tour's statue artwork."""
    return (
        _head(1, "New in Docling")
        + '<div class="gc-intro">'
        + f'<img class="gc-intro-art gc-rise" style="--d:0.05s" src="{STATUE}" width="1024" height="1024" '
        'alt="Three Docling ducks carving a granite statue of a duck that holds a DocLang scroll" />'
        + '<p class="gc-intro-title gc-in" style="--d:0.35s">Granite Docling V2</p>'
        + '<p class="gc-intro-tag gc-in" style="--d:0.55s">Lean on compute, rich in structure.</p>'
        + '<ul class="gc-intro-chips gc-in" style="--d:0.75s"><li>2B</li><li>500M</li><li>Open weights</li></ul>'
        + '<p class="gc-arrow gc-in" style="--d:1.2s">What it brings to your Docling pipeline →</p>'
        + "</div>"
    )


# Panel 2: the tour's schematic page (372 x 596 px) and the regions on it.
_W, _H = 372, 596


def _pct(left, top, width, height) -> str:
    return (
        f"left:{left / _W * 100:.2f}%;top:{top / _H * 100:.2f}%;"
        f"width:{width / _W * 100:.2f}%;height:{height / _H * 100:.2f}%"
    )


DOCLANG_REGIONS = [
    ("heading", HEADING, (24, 34, 230, 40), 0.3),
    ("text", TEXT, (24, 100, 324, 122), 0.7),
    ("table", "#0072c3", (24, 250, 324, 148), 1.2),
    ("picture", PICTURE, (24, 428, 180, 110), 1.6),
    ("caption", CAPTION, (24, 548, 180, 30), 1.9),
    ("text", TEXT, (214, 428, 134, 106), 2.2),
]

DOCLANG_LINES = [
    ('<span class="t-c">&lt;doclang&gt;</span>', 0, 0.1),
    ('<span class="t-h">&lt;heading level="1"&gt;</span>2 Experimental Setup<span class="t-h">&lt;/heading&gt;</span>', 1, 0.35),
    ('<span class="t-t">&lt;text&gt;</span>Slices were kept in 1.25 mM '
     '<span class="t-f">&lt;formula&gt;</span>NaH_{2}PO_{4}<span class="t-f">&lt;/formula&gt;</span> at 37 °C …'
     '<span class="t-t">&lt;/text&gt;</span>', 1, 0.75),
    ('<span class="t-b">&lt;table&gt;</span><span class="t-c">Condition · Rate · n …</span><span class="t-b">&lt;/table&gt;</span>', 1, 1.25),
    ('<span class="t-p">&lt;picture&gt;</span>', 1, 1.65),
    ('<span class="t-g">&lt;caption&gt;</span>Figure 3: Recording setup.<span class="t-g">&lt;/caption&gt;</span>', 2, 1.95),
    ('<span class="t-p">&lt;/picture&gt;</span>', 1, 2.05),
    ('<span class="t-t">&lt;text&gt;</span> … <span class="t-t">&lt;/text&gt;</span>', 1, 2.25),
    ('<span class="t-c">&lt;/doclang&gt;</span>', 0, 2.4),
]

FOUNDERS = [
    ("7469dddc7dbe887c5ca5c12bdbf9bde4.svg", "IBM", ""),
    ("b33616b36c5a03e770f71f3fee401d84.svg", "", "NVIDIA"),
    ("04c8a4edc0a365a84d4bee0e951fd105.svg", "", "Red Hat"),
    ("edb83a5fe8897cb31cab6c554a067768.svg", "ABBYY", ""),
    ("9a4a2fb73a3a43be5a4eb43c2d71a93d.svg", "HumanSignal", ""),
    ("6a9482a3142c4765b7b6c60324360ad7.svg", "", "LF AI &amp; Data"),
]


def _panel_doclang() -> str:
    lines = "".join(f'<div class="gc-ln" style="{_pct(36, top, w, 6)}"></div>' for top, w in
                    [(116, 300), (132, 300), (180, 300), (196, 300), (212, 165),
                     (444, 114), (460, 114), (476, 114), (492, 114), (508, 80)])
    sketch = (
        f'<div class="gc-sk-bar" style="{_pct(36, 49, 150, 10)}"></div>'
        + lines
        + f'<div class="gc-sk-formula" style="{_pct(150, 146, 92, 26)}"><span>NaH<sub>2</sub>PO<sub>4</sub></span></div>'
        + f'<div class="gc-sk-table" style="{_pct(34, 260, 304, 128)}">' + "<i></i>" * 9 + "</div>"
        + f'<div class="gc-sk-pic" style="{_pct(34, 438, 160, 90)}"><svg viewBox="0 0 160 90" aria-hidden="true">'
        '<polygon points="10,82 58,34 86,62 110,40 152,82" fill="#c6c6c6"/><circle cx="124" cy="22" r="9" fill="#a8a8a8"/></svg></div>'
        + f'<div class="gc-ln" style="{_pct(36, 560, 130, 6)}"></div>'
    )
    regions = "".join(
        f'<div class="gc-region gc-in" style="{_pct(*box)};--c:{color};--d:{delay:.2f}s"><span>{label}</span></div>'
        for label, color, box, delay in DOCLANG_REGIONS
    )
    code = "".join(
        f'<span class="gc-dl gc-in" style="--i:{indent};--d:{delay:.2f}s">{text}</span>'
        for text, indent, delay in DOCLANG_LINES
    )
    founders = "".join(
        f'<li><img src="{ASSETS}/{src}" alt="{alt}" />{label}</li>' for src, alt, label in FOUNDERS
    )
    return (
        _head(2, "Meet DocLang.")
        + '<p class="gc-lede">One open markup for the whole page. '
        '<strong class="gc-model">Granite Docling V2</strong> writes it; '
        "Docling reads it straight into a DoclingDocument.</p>"
        + '<div class="gc-dl-row">'
        + f'<div class="gc-sketch">{sketch}{regions}</div>'
        + f'<div class="gc-code gc-code--doclang"><div class="gc-code-head">DocLang</div><pre>{code}</pre></div>'
        + "</div>"
        + '<div class="gc-founders gc-in" style="--d:2.6s"><span>Open standard · doclang.ai · founded by</span>'
        + f"<ul>{founders}</ul></div>"
    )


def _panel_reading_order() -> str:
    boxes = "".join(
        _rect(x0, y0, x1, y1, color, 0.15 + i * 0.03) for i, (x0, y0, x1, y1, color) in enumerate(PAPER_BOXES)
    )
    points = " ".join(f"{x:.1f},{y:.1f}" for x, y in PAPER_PATH)
    path = (
        f'<polyline class="gc-draw" style="--d:0.9s" points="{points}" pathLength="100" '
        f'fill="none" stroke="#ff8a00" stroke-width="2.5" stroke-linejoin="round" '
        f'stroke-linecap="round" vector-effect="non-scaling-stroke" />'
    )
    badges = "".join(
        f'<circle class="gc-in" style="--d:{0.9 + i * 0.09:.2f}s" cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#161616" />'
        for i, (x, y) in enumerate(PAPER_PATH[::3])
    )
    frame = _crop(
        PAPER, (0, 0, 512, 512),
        "Two-column research paper page with its detected layout regions and reading order",
        boxes + path + badges,
    )
    legend = "".join(
        f'<li><i style="background:{color}"></i>{label}</li>'
        for label, color in [("Text", TEXT), ("Heading", HEADING), ("Formula", FORMULA), ("Picture", PICTURE), ("Caption", CAPTION)]
    )
    return (
        _head(3, "Layout and reading order, in one pass")
        + f'<div class="gc-page">{frame}</div>'
        + f'<ul class="gc-legend gc-in" style="--d:0.6s">{legend}</ul>'
    )


def _panel_table() -> str:
    frame = _crop(
        EXAM, (28, 28, 348, 80),
        "Price table from an Indonesian exam, with a header cell spanning three year columns",
        _rect(58, 38, 336, 77, "#0072c3", 0.2, width=2.5),
    )
    body = "".join(
        "<tr>" + "".join(f"<td>{escape(cell)}</td>" for cell in row) + "</tr>" for row in TABLE_ROWS
    )
    table = (
        '<table class="gc-table gc-in" style="--d:0.7s">'
        '<thead><tr><th rowspan="2">No</th><th rowspan="2">Jenis barang</th>'
        '<th colspan="3" class="gc-span">Harga Barang (rupiah per satuan)</th></tr>'
        "<tr><th>2013</th><th>2014</th><th>2015</th></tr></thead>"
        f"<tbody>{body}</tbody></table>"
    )
    return (
        _head(4, "Tables keep their merged cells")
        + f'<div class="gc-stack">{frame}'
        + '<p class="gc-arrow gc-in" style="--d:0.5s">↓ Written as OTSL, rebuilt in Docling</p>'
        + table
        + '<div class="gc-code gc-in" style="--d:1.1s"><div class="gc-code-head">doc.export_to_html()</div>'
        '<pre><span class="gc-line"><span class="t-c">&lt;tr&gt;</span>&lt;th <span class="t-k">rowspan</span>=<span class="t-s">"2"</span>&gt;No&lt;/th&gt;</span>'
        '<span class="gc-line">    &lt;th <span class="t-k">rowspan</span>=<span class="t-s">"2"</span>&gt;Jenis barang&lt;/th&gt;</span>'
        '<span class="gc-line">    &lt;th <span class="t-k">colspan</span>=<span class="t-s">"3"</span>&gt;Harga Barang …&lt;/th&gt;<span class="t-c">&lt;/tr&gt;</span></span></pre></div>'
        + '<p class="gc-note gc-in" style="--d:1.4s"><strong>OTSL</strong>, the DocLang table format, '
        "describes every merged cell compactly, so the spans survive into HTML, Markdown or a DataFrame.</p></div>"
    )


def _panel_picture() -> str:
    x0, y0, x1, y1 = MANUAL_PICTURE
    overlay = _rect(x0, y0, x1, y1, PICTURE, 0.2, width=2.5)
    overlay += "".join(
        _rect(*box, TEXT, 0.5 + i * 0.05, fill=True, width=1) for i, box in enumerate(MANUAL_INNER_TEXT)
    )
    overlay += _rect(*MANUAL_CAPTION, CAPTION, 1.1, fill=True, width=1)
    frame = _crop(
        MANUAL, (62, 30, 478, 240),
        "Network diagram from a Japanese IBM manual, with the picture, the labels inside it and its caption detected",
        overlay,
    )
    facts = (
        '<dl class="gc-facts">'
        '<div class="gc-in" style="--d:0.4s"><dt>Class</dt><dd><span class="gc-chip">electrical diagram</span></dd></div>'
        '<div class="gc-in" style="--d:0.8s"><dt>Text inside</dt><dd>TN Server Configuration, Host, … 13 more</dd></div>'
        '<div class="gc-in" style="--d:1.1s"><dt>Caption</dt><dd lang="ja">図 11. TN サーバー</dd></div>'
        '<div class="gc-in" style="--d:1.5s"><dt>Description</dt><dd>A central server with a host and a TN3270 '
        "client, linked to an SNA node running TN Server over a TCP/IP network.</dd></div>"
        "</dl>"
    )
    return _head(5, "Pictures, inside and out.") + f'<div class="gc-stack">{frame}{facts}</div>'


PANELS = [
    ("intro", "Granite Docling V2, new in Docling", _panel_intro),
    ("doclang", "Meet DocLang", _panel_doclang),
    ("order", "Layout and reading order", _panel_reading_order),
    ("tables", "Tables keep their merged cells", _panel_table),
    ("pictures", "Pictures, inside and out.", _panel_picture),
]


CURRENT = ' aria-current="true"'


def granite_carousel(full_tour_url: str) -> HTMLDontEscape:
    layers = "".join(
        f'<div class="hero-layer gc-layer" data-stage="{name}" data-active="{"true" if i == 0 else "false"}">{build()}</div>'
        for i, (name, _, build) in enumerate(PANELS)
    )
    dots = "".join(
        f'<li class="stage-dot" data-stage-index="{i}"{CURRENT if i == 0 else ""}>'
        f'<span class="visually-hidden">{escape(title)}</span></li>'
        for i, (_, title, _) in enumerate(PANELS)
    )
    return HTMLDontEscape(
        '<div class="hero-visual gc" id="granite-tour" data-hero-demo data-stage-ms="5000" data-settle="first" '
        f'data-stage-count="{len(PANELS)}">'
        f'<div class="gc-sheet">{layers}</div>'
        '<div class="hero-controls">'
        f'<ol class="stage-dots" aria-label="Granite Docling V2 in Docling">{dots}</ol>'
        '<span class="gc-meta"><span class="gc-meta-label">Granite Docling V2 in Docling · </span>'
        f'<a href="{full_tour_url}" data-granite-open>watch the full 50s tour</a></span>'
        '<button type="button" class="stage-pause" data-hero-pause aria-label="Pause the Granite Docling V2 carousel">'
        "<span data-pause-label>Pause</span></button>"
        "</div></div>"
    )
