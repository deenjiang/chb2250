# ChBE 2250: Modeling and Simulation in Chemical Engineering (Spring 2027)

Python course notes for ChBE 2250 at Vanderbilt University (instructor: De-en Jiang). Each class has a web page and a downloadable Jupyter notebook. The website is served by GitHub Pages from `docs/`.

## Layout

- `content/` — lesson sources as Jupytext Markdown notebooks (`L01.md` ... `L09.md`, `primer.md`) and plain pages (`index.md`, `start.md`, `reference.md`, `unit*.md`). `content/drafts/` holds unpublished drafts.
- `course.py` — units and the class schedule (from the syllabus). `"page": False` hides a class page.
- `build.py` — runs every lesson notebook, renders the pages (math as MathML, plots as inline SVG), and exports the student notebooks.
- `static/` — stylesheet.
- `docs/` — the built website (do not edit by hand).

## Rebuild

```
pip install numpy scipy matplotlib jupytext nbclient ipykernel markdown pygments latex2mathml
python build.py            # everything
python build.py L05        # one lesson (plus index pages)
rm -rf docs && cp -r out docs && touch docs/.nojekyll
```

Code is MIT licensed; text is CC BY 4.0.
