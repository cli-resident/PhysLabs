#!/usr/bin/env python3
"""Black-and-white scientific plot for lab reports (print-ready).

Usage:
    python plot_bw.py spec.json

spec.json format:
{
  "output": "plot.png",              # required, output PNG path
  "xlabel": "U, V",                  # axis label with units
  "ylabel": "I, A",
  "title": "",                       # optional, omitted by default (no extra text)
  "figsize": [6.4, 4.8],             # optional, inches
  "series": [
    {
      "x": [1, 2, 3],
      "y": [2.1, 3.9, 6.2],
      "xerr": [0.1, 0.1, 0.1],       # optional
      "yerr": [0.2, 0.2, 0.2],       # optional -> error bars
      "label": "Эксперимент",         # optional -> legend entry
      "line": "none",                # "none" (markers only) | "solid" | "dashed" | "dotted" | "dashdot"
      "fit": "linear"                # optional: "linear" adds least-squares fit line + equation in legend
    }
  ]
}

Style: black only; series distinguished by marker shape and line style,
not color. Light grid, legend when labels present, no decorative text.
"""

import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

MARKERS = ["o", "s", "^", "D", "v", "P", "X"]
LINESTYLES = {"none": "", "solid": "-", "dashed": "--", "dotted": ":", "dashdot": "-."}



def projections(ax, x, y, right=False):
    # Draw to the visible axes even when the lower limit is nonzero or logarithmic.
    left, right_edge = ax.get_xlim()
    bottom = ax.get_ylim()[0]
    style = dict(colors='0.45', linewidths=0.55, linestyles=(0, (2, 2)), zorder=1.7)
    ax.hlines(y, x, right_edge if right else left, **style)
    ax.vlines(x, bottom, y, **style)


def main(spec_path: str) -> None:
    with open(spec_path, "r", encoding="utf-8") as f:
        spec = json.load(f)

    figsize = tuple(spec.get("figsize", (6.4, 4.8)))
    fig, ax = plt.subplots(figsize=figsize)

    for i, s in enumerate(spec["series"]):
        x = np.asarray(s["x"], dtype=float)
        y = np.asarray(s["y"], dtype=float)
        marker = s.get("marker", MARKERS[i % len(MARKERS)])
        ls = LINESTYLES[s.get("line", "none")]
        label = s.get("label")

        ax.errorbar(
            x, y,
            xerr=s.get("xerr"), yerr=s.get("yerr"),
            fmt=marker + ls, color="black", ecolor="black",
            elinewidth=0.8, capsize=3, markersize=5,
            markerfacecolor="none" if ls == "" else "black",
            linewidth=1.0, label=label,
        )

        if s.get("fit") == "linear":
            k, b = np.polyfit(x, y, 1)
            xs = np.linspace(x.min(), x.max(), 200)
            fit_label = f"y = {k:.4g}x + {b:.4g}" if label is None else f"{label}: y = {k:.4g}x + {b:.4g}"
            ax.plot(xs, k * xs + b, color="black", linestyle="--", linewidth=1.0, label=fit_label)

    if spec.get("xlabel"):
        ax.set_xlabel(spec["xlabel"])
    if spec.get("ylabel"):
        ax.set_ylabel(spec["ylabel"])
    if spec.get("title"):
        ax.set_title(spec["title"])

    # Every plotted measurement must have its coordinate value on the axes.
    all_x = np.unique(np.concatenate([np.asarray(s["x"], dtype=float) for s in spec["series"]]))
    all_y = np.unique(np.concatenate([np.asarray(s["y"], dtype=float) for s in spec["series"]]))
    def coordinate_label(v, axis):
        value_format = spec.get(axis + "format", ".6g")
        return format(v, value_format).replace(".", ",")
    ax.set_xticks(all_x, [coordinate_label(v, "x") for v in all_x])
    ax.set_yticks(all_y, [coordinate_label(v, "y") for v in all_y])
    if len(all_x) > 10:
        ax.tick_params(axis="x", labelrotation=90, labelsize=8)

    ax.set_autoscale_on(False)
    for series in spec["series"]:
        projections(ax, series["x"], series["y"])
    ax.grid(True, color="0.91", linewidth=0.4)
    ax.set_axisbelow(True)

    handles, labels = ax.get_legend_handles_labels()
    if any(labels):
        ax.legend(frameon=True, edgecolor="black", framealpha=1.0)

    fig.tight_layout()
    fig.savefig(spec["output"], dpi=300, facecolor="white")
    print(f"saved: {spec['output']}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
