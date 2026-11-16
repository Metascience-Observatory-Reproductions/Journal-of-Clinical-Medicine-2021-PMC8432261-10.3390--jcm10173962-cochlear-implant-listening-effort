"""Print the HTML table of the README (published vs generated) from compare.csv and not_reproduced.csv."""
import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLS = [("table1", "Prosthesis Use(Month)", 0), ("table1", "Preop. Deafness Duration (Years)", 0),
        ("table2", "Pupil Dilatation (%)", 0), ("table2", "Volume under TIM Surface", 1)]
cells = {}
for fn, ok in (("compare.csv", True), ("not_reproduced.csv", False)):
    for r in csv.DictReader(open(HERE / fn)):
        g = float(r["generated"])
        dec = next(d for t, c, d in COLS if t == r["table"] and c == r["column"])
        s = 10.0 ** dec
        pg = math.floor(g * s + 1e-9) / s if r["rule"] == "floor" else round(g * s) / s
        cells[(r["table"], r["column"], int(r["subject"][1:]))] = (float(r["published"]), pg, ok)

def f(v, d):
    return f"{v:.{d}f}"

out = ["<table>", "  <thead>", "    <tr><th rowspan=\"2\">Subject</th>"
       "<th colspan=\"2\">Table 1<br>Prosthesis Use(Month)</th><th colspan=\"2\">Table 1<br>Preop. Deafness Duration (Years)</th>"
       "<th colspan=\"2\">Table 2<br>Pupil Dilatation (%)</th><th colspan=\"2\">Table 2<br>Volume under TIM Surface</th></tr>",
       "    <tr>" + "<th>published</th><th>generated</th>" * 4 + "</tr>", "  </thead>", "  <tbody>"]
for s in range(1, 25):
    row = [f'<td align="center">S{s}</td>']
    for t, c, d in COLS:
        c_ = cells.get((t, c, s))
        if c_ is None:
            row.append('<td align="right">' + f(float(next(r for r in csv.DictReader(open(HERE / (t + ".csv"))) if r["Subject"] == f"S{s}")[c]), d)
                       + '</td><td align="center">–</td>')
        else:
            p, g, ok = c_
            row.append(f'<td align="right">{f(p, d)}</td><td align="right">{f(g, d) if ok else "<b>" + f(g, d) + " ✗</b>"}</td>')
    out.append("    <tr>" + "".join(row) + "</tr>")
out += ["  </tbody>", "</table>"]
print("\n".join(out))
