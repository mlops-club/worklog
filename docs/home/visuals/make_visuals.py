"""Render docs/home/sources-mn.png: tools on the left feed worklog, which answers What, Why, Who and Cost.

Style follows the MLOps World talk deck: white background, white cards with soft shadows, gray wires.
Requires rsvg-convert on PATH. Run from anywhere:

    uv run --with fonttools python docs/home/visuals/make_visuals.py

icons/ holds each tool's mark, already trimmed to its visible edges and padded to a square,
so every icon is drawn at exactly the same size. fonts/ holds Space Mono Bold (SIL OFL, see OFL.txt).
"""
import base64
import html
import pathlib
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
ICONS = HERE / "icons"
FONT_FILE = HERE / "fonts" / "SpaceMono-Bold.ttf"
OUT = HERE.parent / "sources-mn.png"

INK, MUTED, WIRE, LIGHT = "#0f172a", "#64748b", "#94a3b8", "#cbd5e1"
OTHER_TOOL = "#475569"
FONT = "Helvetica Neue, Helvetica, Arial, sans-serif"

# (category, [(tool, is_in_my_stack), ...]); my stack is set in bold.
GROUPS = [
    ("Agent harness", [("Claude Code", True), ("Codex", False), ("OpenCode", False), ("Pi", False)]),
    ("Dictation", [("Spokenly", True), ("Wispr Flow", False)]),
    ("Agent multiplexer", [("Paradev", True), ("Conductor", False), ("T3 Code", False), ("Rex", False),
                           ("Paseo", False), ("herdr", False)]),
    ("Issues & code", [("GitHub", True), ("ClickUp", False), ("Linear", False), ("Beads", False)]),
    ("Chat / Email", [("Slack", True), ("Teams", False), ("Discord", False), ("Gmail", False)]),
    ("Docs", [("Google Docs", True), ("Google Sheets", False), ("Notion", False)]),
    ("Meeting notes", [("Zoom AI notes", True), ("Google Meet", False), ("Granola", False)]),
]
QUESTIONS = ["What", "Why", "Who", "Cost"]
LEAVES = {
    "What": ["Intents & Prompts", "GitHub issue", "Pull request", "Meeting action item"],
    "Why": ["Stakeholder request", "Customer need", "Signed-off decision", "Incident or bug"],
    "Who": ["Requester", "Decision maker", "Customer", "Me or an agent"],
    "Cost": ["Human attention", "Context switching", "LLM tokens", "Compute", "Wall-clock time"],
}


def text(x, y, s, size=22, weight=400, fill=INK, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}">{html.escape(s)}</text>')


def card(x, y, w, h, r=8):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="#ffffff" filter="url(#sh)"/>'


def tool_icon(name, x, y, s):
    uri = "data:image/png;base64," + base64.b64encode((ICONS / f"{name}.png").read_bytes()).decode()
    return f'<image href="{uri}" x="{x}" y="{y}" width="{s}" height="{s}"/>'


def word_path(fontfile, word, size, tracking=0.0):
    """Outline a word with fontTools. Returns (svg path, width, x-height), baseline at y=0."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont
    f = TTFont(fontfile)
    glyphs, cmap = f.getGlyphSet(), f.getBestCmap()
    k = size / f["head"].unitsPerEm
    x, parts = 0.0, []
    for ch in word:
        g = glyphs[cmap[ord(ch)]]
        pen = SVGPathPen(glyphs)
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, 0)))
        parts.append(pen.getCommands())
        x += g.width * k + tracking * size
    return " ".join(parts), x - tracking * size, f["OS/2"].sxHeight * k


def diagram():
    wires, nodes = [], []
    cy = 540

    # worklog core
    mx, mw, mh = 760, 300, 140
    my = cy - mh / 2

    # left: tool categories, two tools per row, each card only as tall as its rows
    gx, gw, gap, rowh, head = 48, 420, 12, 34, 50
    heights = [head + ((len(tools) + 1) // 2) * rowh + 6 for _, tools in GROUPS]
    col_top, col_bottom = 84, 1056
    y = col_top + (col_bottom - col_top - sum(heights) - gap * (len(GROUPS) - 1)) / 2
    for (name, tools), gh in zip(GROUPS, heights):
        nodes.append(card(gx, y, gw, gh))
        nodes.append(text(gx + 22, y + 32, name, 21, 700, MUTED))
        for j, (tool, mine) in enumerate(tools):
            tx = gx + 22 + (j % 2) * 200
            ty = y + 44 + (j // 2) * rowh
            nodes.append(tool_icon(tool, tx, ty, 26))
            nodes.append(text(tx + 36, ty + 20, tool, 20, 700 if mine else 400, INK if mine else OTHER_TOOL))
        sy = y + gh / 2
        wires.append(f'<path d="M{gx + gw},{sy} C{gx + gw + 120},{sy} {mx - 120},{cy} {mx},{cy}" '
                     f'fill="none" stroke="url(#gin)" stroke-width="3"/>')
        y += gh + gap

    # column headings
    nodes.append(text(gx + gw / 2, 56, "Data about your work", 26, 700, INK, "middle"))
    nodes.append(text((1250 + 1800) / 2, 56, "Questions about your work", 26, 700, INK, "middle"))

    # right: questions and their leaves
    qx, qw, qh = 1250, 210, 70
    leaf_x, lgap, ggap = 1560, 44, 62
    blocks = [(len(LEAVES[q]) - 1) * lgap for q in QUESTIONS]
    top = cy - (sum(blocks) + ggap * (len(QUESTIONS) - 1)) / 2
    for i, q in enumerate(QUESTIONS):
        if i:
            top += blocks[i - 1] + ggap
        qc = top + blocks[i] / 2
        wires.append(f'<path d="M{mx + mw},{cy} C{mx + mw + 90},{cy} {qx - 90},{qc} {qx},{qc}" '
                     f'fill="none" stroke="url(#gout)" stroke-width="3"/>')
        for k, leaf in enumerate(LEAVES[q]):
            ly = top + k * lgap
            wires.append(f'<path d="M{qx + qw},{qc} C{qx + qw + 55},{qc} {leaf_x - 55},{ly} {leaf_x},{ly}" '
                         f'fill="none" stroke="{LIGHT}" stroke-width="2.5"/>')
            nodes.append(f'<circle cx="{leaf_x}" cy="{ly}" r="5" fill="{WIRE}"/>')
            nodes.append(text(leaf_x + 16, ly + 8, leaf, 24))
        nodes.append(card(qx, qc - qh / 2, qw, qh))
        nodes.append(text(qx + qw / 2, qc + 11, q, 30, 700, INK, "middle"))

    # the core: gradient card, soft glow, "worklog" in Space Mono with a block cursor
    nodes += [
        f'<rect x="{mx - 16}" y="{my - 16}" width="{mw + 32}" height="{mh + 32}" rx="26" fill="#6366f1" '
        f'opacity="0.3" filter="url(#glow)"/>',
        f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" rx="16" fill="url(#core)"/>',
        f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" rx="16" fill="none" stroke="#a5b4fc" '
        f'stroke-opacity="0.6" stroke-width="1.5"/>',
    ]
    size, gap_c, cur_w = 48, 0.12, 0.55
    d, wd, xh = word_path(FONT_FILE, "worklog", size, -0.02)
    x0 = mx + mw / 2 - (wd + size * (gap_c + cur_w)) / 2
    base = cy + xh / 2 + size * 0.04
    nodes.append(f'<path transform="translate({x0},{base})" d="{d}" fill="url(#txt)"/>')
    nodes.append(f'<rect x="{x0 + wd + size * gap_c}" y="{base - xh * 1.25}" width="{size * cur_w}" '
                 f'height="{xh * 1.45}" fill="#34d399"/>')

    defs = (
        '<defs>'
        '<filter id="sh" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="3" '
        'stdDeviation="6" flood-color="#0f172a" flood-opacity="0.12"/></filter>'
        '<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="18"/></filter>'
        '<linearGradient id="core" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1e3a8a"/>'
        '<stop offset="1" stop-color="#4f46e5"/></linearGradient>'
        '<linearGradient id="txt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/>'
        '<stop offset="1" stop-color="#c7d2fe"/></linearGradient>'
        f'<linearGradient id="gin" gradientUnits="userSpaceOnUse" x1="{gx + gw}" y1="0" x2="{mx}" y2="0">'
        f'<stop offset="0" stop-color="{LIGHT}"/><stop offset="1" stop-color="#818cf8"/></linearGradient>'
        f'<linearGradient id="gout" gradientUnits="userSpaceOnUse" x1="{mx + mw}" y1="0" x2="{qx}" y2="0">'
        f'<stop offset="0" stop-color="#818cf8"/><stop offset="1" stop-color="{LIGHT}"/></linearGradient>'
        '</defs>'
    )
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">'
            f'{defs}<rect width="1920" height="1080" fill="#ffffff"/>{"".join(wires + nodes)}</svg>')


if __name__ == "__main__":
    svg = diagram().encode()
    png = subprocess.run(["rsvg-convert", "-z", "2"], input=svg, capture_output=True, check=True).stdout
    OUT.write_bytes(png)
    print(f"wrote {OUT}")
