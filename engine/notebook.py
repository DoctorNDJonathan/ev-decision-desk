"""Builds the student's personalised Colab notebook from the code that ran in the app."""
import nbformat as nbf
from content import code_snippets as S


def build(d):
    md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
    name = d.get("name") or "Analyst"
    cells = [
        md(f"# EV Decision Desk — {name}'s decision trail\n\nEach section repeats one decision you made in the "
           "simulator. Run the cells in order; the numbers match what the app showed you. Under each heading, "
           "write **why** you made that choice — this is your own reasoning, in your own words."),
        code(S.setup()),
        md(f"## 1. Understand — I looked at: {', '.join(d['charts'])}\n\n**Why:** "), code(S.r1(d["charts"])),
        md(f"## 2. Prepare — I chose: `{d['missing']}`\n\n**Why:** "), code(S.r2(d["missing"])),
        md(f"## 3. Features — I kept {len(d['features'])} columns\n\n**Why:** "), code(S.r3(d["features"])),
        md(f"## 4. Model — I chose: `{d['model']}`\n\n**Why:** "), code(S.r4(d["model"], d.get("depth", 4))),
        md(f"## 5. Threshold — I chose {d['threshold']:.2f}\n\n**Why:** "), code(S.r5(d["threshold"])),
        md("## 6. Deploy — next month's leads\n\n**What would I do differently?** "),
        code(S.r6(d["threshold"], d["missing"])),
    ]
    nb = nbf.v4.new_notebook(cells=cells)
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3"}
    return nbf.writes(nb)
