"""Draws results/chart.svg from the results of compare.py.

    python results/chart.py results/4-core.json
"""
import json
import statistics
import sys
from pathlib import Path

JOBS = {"solar_farm": "Solar farm wear", "bike_trips": "Bike trip regression",
        "webb_image": "Webb telescope images", "trip_groups": "Trip grouping (control)"}

INK, QUIET, STOCK, INTEL, PAPER = "#1f1f1e", "#5f5e5a", "#b4b2a9", "#2a78d6", "#ffffff"
source = Path(sys.argv[1])
data = json.loads(source.read_text())
cores = data["machine"]["cores_used"]


def middle(job, setup):
    return statistics.median(r["whole_run"] for r in data["runs"] if r["job"] == job and r["setup"] == setup)


left, width, row, top = 210, 400, 66, 92
height = top + row * len(JOBS) + 18
text = lambda x, y, s, size=13, fill=INK, weight=400: (
    f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}">{s}</text>')
# Bars start square at the axis and end rounded
bar = lambda y, w, fill: f'<path d="M{left},{y}h{w - 4:.1f}a4,4 0 0 1 4,4v10a4,4 0 0 1 -4,4h-{w - 4:.1f}z" fill="{fill}"/>'
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {height}" font-family="system-ui, sans-serif" role="img" '
       f'aria-label="Time for each job on stock and Intel NumPy">', f'<rect width="760" height="{height}" fill="{PAPER}"/>',
       text(20, 30, "Time for the whole job, compared with stock NumPy", 17, weight=600),
       f'<rect x="20" y="48" width="12" height="12" rx="2" fill="{STOCK}"/>', text(38, 59, "Stock NumPy", fill=QUIET),
       f'<rect x="136" y="48" width="12" height="12" rx="2" fill="{INTEL}"/>', text(154, 59, "Intel NumPy", fill=QUIET),
       text(252, 59, f"{cores} core{'s' if cores > 1 else ''}, middle run. Shorter is faster.", fill=QUIET)]
for i, (job, title) in enumerate(JOBS.items()):
    y, stock, intel = top + i * row, middle(job, "stock"), middle(job, "intel")
    out += [text(20, y + 24, title, weight=600), bar(y, width, STOCK), text(left + width + 8, y + 14, f"{stock:.1f} s")]
    w = width * intel / stock
    out += [bar(y + 20, w, INTEL), text(left + w + 8, y + 34, f"{intel:.1f} s, {stock / intel:.{1 if stock > intel else 2}f}x")]
out.append("</svg>")
(source.parent / "chart.svg").write_text("\n".join(out) + "\n")
