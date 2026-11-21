"""Print the README's published-vs-generated HTML table from compare.csv (first and last 5 patients)."""
import csv
from pathlib import Path

rows = list(csv.DictReader(open(Path(__file__).resolve().parent / "compare.csv", newline="")))
cols = ("SI", "JI", "SE", "SP")
out = ["<table>", "<tr><th rowspan=\"2\">Patient number</th>"
       + "".join(f"<th colspan=\"2\">{c}</th>" for c in cols) + "</tr>",
       "<tr>" + "<th>published</th><th>generated</th>" * 4 + "</tr>"]
for r in rows[:5] + rows[-5:]:
    cells = "".join(f"<td>{r[c + '_published']}</td><td>{float(r[c + '_generated']):.4f}</td>" for c in cols)
    out.append(f"<tr><td>{r['Patient number']}</td>{cells}</tr>")
out.append("</table>")
print("\n".join(out))
