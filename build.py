"""Build the ChBE 2250 Python course website.

Lessons are Jupytext Markdown notebooks in content/. Each lesson is executed,
rendered to a static HTML page (math as MathML, no JavaScript needed), and
exported as a clean, unexecuted .ipynb that students download.

    python build.py            # build everything into out/
    python build.py L07        # rebuild one lesson (plus index pages)
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

import jupytext
import markdown as md
import nbformat
from latex2mathml.converter import convert as tex2mml
from nbclient import NotebookClient
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer, get_lexer_by_name

from course import COURSE, LESSONS, PAGES, UNITS

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
OUT = ROOT / "out"
FMT = HtmlFormatter(nowrap=True)

SETUP = """\
%matplotlib inline
%config InlineBackend.figure_formats = ['svg']
import matplotlib as _mpl
_mpl.rcParams.update({'figure.figsize': (6.4, 3.8), 'axes.grid': True,
    'grid.alpha': 0.3, 'axes.spines.top': False, 'axes.spines.right': False,
    'font.size': 11, 'svg.fonttype': 'none'})
"""

# --------------------------------------------------------------------------
# Markdown with math
# --------------------------------------------------------------------------
MATH_RE = re.compile(r"\$\$(.+?)\$\$|(?<![\\\w])\$(?!\s)(.+?)(?<!\s)\$(?!\w)", re.S)


def mathml(tex, display):
    out = tex2mml(tex.strip(), display="block" if display else "inline")
    return out


def render_md(text):
    store = []

    def stash(m):
        disp = m.group(1) is not None
        tex = m.group(1) if disp else m.group(2)
        store.append(mathml(tex, disp))
        tag = "div" if disp else "span"
        return f"<{tag} class=\"m\">\x00{len(store)-1}\x00</{tag}>" if disp else f"\x00{len(store)-1}\x00"

    # do not touch math inside code spans / fences
    parts = re.split(r"(```.*?```|`[^`\n]+`)", text, flags=re.S)
    parts = [p if p.startswith("`") else MATH_RE.sub(stash, p) for p in parts]
    out = md.markdown("".join(parts), extensions=["tables", "fenced_code", "attr_list", "md_in_html"])
    out = re.sub(r"\x00(\d+)\x00", lambda m: store[int(m.group(1))], out)
    # callouts: blockquotes whose first word is bold Check/Note/Try/Pitfall
    out = re.sub(r"<blockquote>\s*<p><strong>(Check|Note|Try it|Pitfall|Protocol|Model|Method)([^<]*)</strong>",
                 lambda m: f'<blockquote class="call {m.group(1).split()[0].lower()}"><p><strong>{m.group(1)}{m.group(2)}</strong>',
                 out)
    return out


# --------------------------------------------------------------------------
# Notebook rendering
# --------------------------------------------------------------------------
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def render_outputs(outputs):
    h = []
    for o in outputs:
        t = o.get("output_type")
        if t == "stream":
            h.append(f'<pre class="out">{html.escape(o["text"].rstrip())}</pre>')
        elif t in ("execute_result", "display_data"):
            d = o["data"]
            if "image/svg+xml" in d:
                svg = d["image/svg+xml"]
                svg = svg if isinstance(svg, str) else "".join(svg)
                svg = re.sub(r"<\?xml.*?\?>|<!DOCTYPE.*?>", "", svg, flags=re.S)
                h.append(f'<figure class="plot">{svg}</figure>')
            elif "image/png" in d:
                h.append(f'<figure class="plot"><img alt="plot" src="data:image/png;base64,{d["image/png"]}"></figure>')
            elif "text/html" in d:
                h.append(f'<div class="out-html">{d["text/html"]}</div>')
            elif "text/plain" in d:
                h.append(f'<pre class="out">{html.escape(d["text/plain"].rstrip())}</pre>')
        elif t == "error":
            tb = ANSI.sub("", "\n".join(o["traceback"]))
            h.append(f'<pre class="out err">{html.escape(tb)}</pre>')
    return "\n".join(h)


def render_nb(nb):
    h = []
    for c in nb.cells:
        tags = c.metadata.get("tags", [])
        if "remove" in tags:
            continue
        if c.cell_type == "markdown":
            h.append(render_md(c.source))
        elif c.cell_type == "code":
            code = highlight(c.source, PythonLexer(), FMT)
            h.append(f'<div class="cell"><pre class="code">{code}</pre>{render_outputs(c.get("outputs", []))}</div>')
    return "\n".join(h)


def run_lesson(lesson):
    src = CONTENT / f"{lesson['id']}.md"
    nb = jupytext.read(src)
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    nb.metadata.pop("jupytext", None)
    for c in nb.cells:
        c.metadata.pop("lines_to_next_cell", None)
    # student copy: unexecuted
    (OUT / "notebooks").mkdir(parents=True, exist_ok=True)
    clean = nbformat.from_dict(json.loads(json.dumps(nb)))
    nbformat.write(clean, OUT / "notebooks" / f"{lesson['slug']}.ipynb")
    # executed copy for the web page
    run = nbformat.from_dict(json.loads(json.dumps(nb)))
    run.cells.insert(0, nbformat.v4.new_code_cell(SETUP, metadata={"tags": ["remove"]}))
    NotebookClient(run, timeout=180, kernel_name="python3",
                   resources={"metadata": {"path": str(CONTENT)}}).execute()
    return render_nb(run)


# --------------------------------------------------------------------------
# Page shell
# --------------------------------------------------------------------------
def rel(depth):
    return "../" * depth


def nav(active, depth):
    r = rel(depth)
    items = []
    for p in PAGES:
        if p.get("nav", True):
            cls = ' class="on"' if p["slug"] == active else ""
            items.append(f'<li><a{cls} href="{r}{p["slug"]}.html">{p["title"]}</a></li>')
    h = [f'<ul class="top">{"".join(items)}</ul>']
    for u in UNITS:
        cls = ' class="on"' if u["slug"] == active else ""
        h.append(f'<p class="unit"><a{cls} href="{r}{u["slug"]}.html">Unit {u["n"]}. {u["short"]}</a></p><ul>')
        for L in LESSONS:
            if L["unit"] == u["n"] and L.get("page", True):
                cls = ' class="on"' if L["slug"] == active else ""
                h.append(f'<li><a{cls} href="{r}lessons/{L["slug"]}.html"><span class="d">{L["date"]}</span> {L["title"]}</a></li>')
        h.append("</ul>")
    return "\n".join(h)


def shell(title, body, active, depth=0, lead=None):
    r = rel(depth)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · ChBE 2250</title>
<meta name="claude:search" content="Course notes for ChBE 2250, Modeling and Simulation in Chemical Engineering, Spring 2027: Python lessons built around chemical engineering models, each with a downloadable Jupyter notebook. Covers numerical error, quadrature, linear material balances, recycle iteration, root finding, equations of state, and the adiabatic CSTR.">
<link rel="stylesheet" href="{r}static/style.css">
</head><body>
<header class="bar"><a class="brand" href="{r}index.html">
<span><b>ChBE 2250</b><br>Modeling and Simulation in Chemical Engineering</span></a>
<a class="lab" href="{COURSE['lab_url']}">Jiang Lab</a></header>
<div class="wrap"><nav class="side">{nav(active, depth)}</nav>
<main>{lead or ''}{body}</main></div>
<footer><p>ChBE 2250, Spring 2027 · De-en Jiang · Vanderbilt University. Course notes written for this course; code under the MIT license, text CC BY 4.0.</p></footer>
</body></html>"""


def lesson_head(L, depth=1):
    u = next(u for u in UNITS if u["n"] == L["unit"])
    rows = "".join(f"<dt>{k}</dt><dd>{render_inline(L[k.lower()])}</dd>" for k in ("Model", "Method", "Check") if L.get(k.lower()))
    dl = f'<p class="nb"><a class="btn" href="{rel(depth)}notebooks/{L["slug"]}.ipynb" download>Download notebook (.ipynb)</a></p>' if L.get("nb", True) else ""
    return f"""<div class="hero"><p class="kicker">UNIT {u['n']} · {L['day']} {L['date']} · CLASS {L['n']}</p>
<h1>{html.escape(L['title'])}</h1><dl class="mmc">{rows}</dl>{dl}</div>"""


def render_inline(s):
    out = render_md(s)
    return re.sub(r"^<p>|</p>$", "", out.strip())


def prev_next(i):
    seq = [L for L in LESSONS if L.get("page", True)]
    j = seq.index(LESSONS[i])
    a = seq[j - 1] if j > 0 else None
    b = seq[j + 1] if j + 1 < len(seq) else None
    pa = f'<a href="{a["slug"]}.html">← {a["date"]} {html.escape(a["title"])}</a>' if a else "<span></span>"
    pb = f'<a href="{b["slug"]}.html">{b["date"]} {html.escape(b["title"])} →</a>' if b else "<span></span>"
    return f'<nav class="pn">{pa}{pb}</nav>'


# --------------------------------------------------------------------------
def build(only=None):
    OUT.mkdir(exist_ok=True)
    (OUT / "lessons").mkdir(exist_ok=True)
    shutil.copytree(ROOT / "static", OUT / "static", dirs_exist_ok=True)
    (OUT / "static" / "code.css").write_text(FMT.get_style_defs(".code"))
    for i, L in enumerate(LESSONS):
        if not L.get("page", True) or (only and L["id"] not in only):
            continue
        print("lesson", L["id"], flush=True)
        body = run_lesson(L) if (CONTENT / f"{L['id']}.md").exists() else "<p><em>Coming soon.</em></p>"
        page = shell(L["title"], body + prev_next(i), L["slug"], 1, lesson_head(L))
        (OUT / "lessons" / f"{L['slug']}.html").write_text(page)
    for p in PAGES:
        if not (CONTENT / f"{p['src']}.md").exists() or (only and p["src"] not in only and p["slug"] != "index"):
            continue
        print("page", p["slug"], flush=True)
        if p.get("kind") == "notebook":
            body = run_lesson({"id": p["src"], "slug": p["slug"]})
            body = f'<p class="nb"><a class="btn" href="notebooks/{p["slug"]}.ipynb" download>Download notebook (.ipynb)</a></p>' + body
        else:
            body = render_md((CONTENT / f"{p['src']}.md").read_text())
            body = body.replace("{{SCHEDULE}}", schedule_table()).replace("{{UNITS}}", unit_cards())
        lead = f'<div class="hero"><p class="kicker">{p["kicker"]}</p><h1>{html.escape(p["h1"])}</h1></div>'
        (OUT / f"{p['slug']}.html").write_text(shell(p["title"], body, p["slug"], 0, lead))
    for u in UNITS:
        print("unit", u["n"], flush=True)
        src = CONTENT / f"unit{u['n']}.md"
        body = render_md(src.read_text()) if src.exists() else ""
        body += schedule_table(u["n"])
        lead = f'<div class="hero"><p class="kicker">UNIT {u["n"]} · {u["dates"]} · {u["software"]}</p><h1>{html.escape(u["title"])}</h1></div>'
        (OUT / f"{u['slug']}.html").write_text(shell(u["title"], body, u["slug"], 0, lead))


def schedule_table(unit=None):
    rows = []
    for L in LESSONS:
        if unit and L["unit"] != unit:
            continue
        t = html.escape(L["title"])
        if L.get("page", True):
            t = f'<a href="lessons/{L["slug"]}.html">{t}</a>'
        mmc = " ".join(f"<b>{k}:</b> {render_inline(L[k.lower()])}" for k in ("Model", "Method", "Check") if L.get(k.lower()))
        rows.append(f"<tr><td class='d'>{L['day']}&nbsp;{L['date']}</td><td>{t}<div class='mmc-s'>{mmc}</div></td></tr>")
        for ev in COURSE["events"]:
            if ev["after"] == L["id"] and (not unit or ev.get("unit") == unit):
                rows.append(f"<tr class='ev'><td class='d'>{ev['date']}</td><td><b>{ev['text']}</b></td></tr>")
    return f'<table class="sched"><thead><tr><th>Date</th><th>Class</th></tr></thead><tbody>{"".join(rows)}</tbody></table>'


def unit_cards():
    h = []
    for u in UNITS:
        h.append(f'<a class="card" href="{u["slug"]}.html"><span class="kicker">UNIT {u["n"]} · {u["dates"]}</span>'
                 f'<b>{html.escape(u["title"])}</b><span>{html.escape(u["blurb"])}</span></a>')
    return f'<div class="cards">{"".join(h)}</div>'


if __name__ == "__main__":
    build(set(sys.argv[1:]) or None)
