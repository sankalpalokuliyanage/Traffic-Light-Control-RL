"""Render benchmark results as a dependency-free SVG."""
import csv
from statistics import mean
from main import OUT


def render():
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 600">',
             '<rect width="940" height="600" rx="22" fill="#101e30"/>']
    mint, gold = "#6ae6c0", "#ffbb68"

    def label(x, y, text, size=18, color="#edf5ff"):
        parts.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                     f'font-family="Arial,sans-serif">{text}</text>')

    label(36, 46, "Traffic control  /  100 test episodes per policy", 29)
    label(36, 80, "Seconds waited    •    Shorter bars are better", 18)
    with (OUT/"summary.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["scenario"] == "All"]
    for x, metric, title, color in [(205, "wait", "Per arrival", mint),
                                     (560, "max_wait", "Longest wait per episode", gold)]:
        label(x, 126, title, 21, color)
        scale = 246 / max(float(r[metric]) for r in rows)
        for i, row in enumerate(rows):
            y = 165 + 39*i
            if metric == "wait":
                label(36, y, row["name"])
            value = float(row[metric])
            width = scale * value
            parts.append(f'<rect x="{x}" y="{y-15}" width="{width}" height="16" rx="5" fill="{color}"/>')
            label(x+width+10, y, f"{value:.2f}")
    with (OUT/"wait.csv").open() as f:
        waits = [float(r["wait"]) for r in csv.DictReader(f)]
    points = [mean(waits[i:i+50]) for i in range(0, len(waits), 50)]
    label(36, 425, "Q-wait training    /    seconds per arrival, blocks of 50 episodes", 19)
    path = " ".join(f"{50+830*i/(len(points)-1)},{550-v*100/max(points)}"
                    for i,v in enumerate(points))
    parts.append(f'<polyline points="{path}" stroke="{mint}" stroke-width="3" fill="none"/>')
    label(36, 578, f"First 50   {points[0]:.2f}s")
    label(720, 578, f"Last 50   {points[-1]:.2f}s")
    (OUT/"comparison.svg").write_text("\n".join(parts+["</svg>"]), encoding="utf8")


if __name__ == "__main__":
    render()
