# charts.py
# The Matplotlib figures for the Bayes' Theorem Explorer.
# Each function returns a figure. app.py shows it on the page.

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

import bayes

# One color for each of the four outcomes.
COLORS = {
    "TP": "#c0392b",
    "FN": "#e67e22",
    "FP": "#f1c40f",
    "TN": "#b8d8c0",
}

LABELS = {
    "TP": "True positive (contaminated, test +)",
    "FN": "False negative (contaminated, test -)",
    "FP": "False positive (clean, test +)",
    "TN": "True negative (clean, test -)",
}

ORDER = ["TP", "FN", "FP", "TN"]


def percent(value):
    # Show a probability as a percentage with a sensible number of digits.
    if value is None:
        return "undefined"
    if value != 0 and value < 0.001:
        return "{:.3f}%".format(value * 100)
    return "{:.2f}%".format(value * 100)


def icon_grid(counts, columns=50):
    # Draw one small square for every sample in the batch.
    # Samples are grouped by outcome, so each color forms one block.
    xs = {}
    ys = {}
    for name in ORDER:
        xs[name] = []
        ys[name] = []
    position = 0
    for name in ORDER:
        for i in range(counts[name]):
            xs[name].append(position % columns)
            ys[name].append(position // columns)
            position = position + 1
    rows = (position + columns - 1) // columns

    fig, ax = plt.subplots(figsize=(10, 5.2))
    handles = []
    for name in ORDER:
        ax.scatter(xs[name], ys[name], marker="s", s=62,
                   color=COLORS[name], edgecolors="none")
        text = LABELS[name] + ": " + str(counts[name])
        handles.append(Patch(color=COLORS[name], label=text))
    ax.set_xlim(-1, columns)
    ax.set_ylim(rows, -1)
    ax.axis("off")
    ax.legend(handles=handles, loc="upper center",
              bbox_to_anchor=(0.5, -0.02), ncol=2, frameon=False)
    fig.tight_layout()
    return fig


def tree_box(ax, x, y, text, color="#ffffff"):
    ax.text(x, y, text, ha="center", va="center", fontsize=10,
            bbox=dict(boxstyle="round,pad=0.4", facecolor=color,
                      edgecolor="#555555"))


def tree_branch(ax, x1, y1, x2, y2, text):
    ax.plot([x1, x2], [y1, y2], color="#555555", linewidth=1.2, zorder=0)
    middle_x = (x1 + x2) / 2
    middle_y = (y1 + y2) / 2
    ax.text(middle_x, middle_y, text, ha="center", va="center",
            fontsize=9, color="#222222",
            bbox=dict(facecolor="#ffffff", edgecolor="none", pad=1.5))


def probability_tree(prevalence, sensitivity, specificity):
    # A two-level tree. The first split is contaminated or clean.
    # The second split is the test result.
    # Multiplying along a path gives the probability at the end of it.
    joint = bayes.joint_probabilities(prevalence, sensitivity, specificity)
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    root_x = 0.08
    mid_x = 0.38
    leaf_x = 0.68
    end_x = 0.90

    tree_branch(ax, root_x, 0.5, mid_x, 0.75,
                "P(C) = " + percent(prevalence))
    tree_branch(ax, root_x, 0.5, mid_x, 0.25,
                "P(not C) = " + percent(1 - prevalence))
    tree_branch(ax, mid_x, 0.75, leaf_x, 0.90,
                "P(+ | C) = " + percent(sensitivity))
    tree_branch(ax, mid_x, 0.75, leaf_x, 0.62,
                "P(- | C) = " + percent(1 - sensitivity))
    tree_branch(ax, mid_x, 0.25, leaf_x, 0.38,
                "P(+ | not C) = " + percent(1 - specificity))
    tree_branch(ax, mid_x, 0.25, leaf_x, 0.10,
                "P(- | not C) = " + percent(specificity))

    tree_box(ax, root_x, 0.5, "Sample")
    tree_box(ax, mid_x, 0.75, "Contaminated")
    tree_box(ax, mid_x, 0.25, "Clean")
    tree_box(ax, leaf_x, 0.90, "Test +", COLORS["TP"])
    tree_box(ax, leaf_x, 0.62, "Test -", COLORS["FN"])
    tree_box(ax, leaf_x, 0.38, "Test +", COLORS["FP"])
    tree_box(ax, leaf_x, 0.10, "Test -", COLORS["TN"])

    heights = {"TP": 0.90, "FN": 0.62, "FP": 0.38, "TN": 0.10}
    for name in ORDER:
        ax.text(end_x, heights[name], name + " = " + percent(joint[name]),
                ha="center", va="center", fontsize=10)

    p_positive = joint["TP"] + joint["FP"]
    ax.text(0.5, -0.02,
            "P(+) = TP + FP = " + percent(joint["TP"]) + " + "
            + percent(joint["FP"]) + " = " + percent(p_positive),
            ha="center", va="top", fontsize=11)
    fig.tight_layout()
    return fig


def prevalence_chart(prevalence, sensitivity, specificity,
                     other_sensitivity=None, other_specificity=None):
    # P(C | +) for every prevalence, with a dot at the current setting.
    # A second line is added when a second test method is given.
    fig, ax = plt.subplots(figsize=(10, 4.8))
    xs, ys = bayes.posterior_curve(sensitivity, specificity)
    xs_percent = []
    ys_percent = []
    for i in range(len(xs)):
        xs_percent.append(xs[i] * 100)
        ys_percent.append(ys[i] * 100)
    ax.plot(xs_percent, ys_percent, color="#2c3e50", linewidth=2,
            label="Method A")

    if other_sensitivity is not None:
        xs2, ys2 = bayes.posterior_curve(other_sensitivity, other_specificity)
        xs2_percent = []
        ys2_percent = []
        for i in range(len(xs2)):
            xs2_percent.append(xs2[i] * 100)
            ys2_percent.append(ys2[i] * 100)
        ax.plot(xs2_percent, ys2_percent, color="#2980b9", linewidth=2,
                linestyle="--", label="Method B")

    current = bayes.posterior_positive(prevalence, sensitivity, specificity)
    if current is not None:
        ax.scatter([prevalence * 100], [current * 100], color="#c0392b",
                   s=70, zorder=3, label="Current setting")

    ax.set_xscale("log")
    ax.set_xlim(0.1, 100)
    ticks = [0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100]
    tick_labels = []
    for tick in ticks:
        tick_labels.append(str(tick))
    ax.set_xticks(ticks)
    ax.set_xticklabels(tick_labels)
    ax.set_ylim(0, 102)
    ax.set_xlabel("Prevalence P(C), percent (log scale)")
    ax.set_ylabel("P(C | +), percent")
    ax.grid(True, color="#dddddd", linewidth=0.8)
    ax.legend(loc="lower right", frameon=False)
    fig.tight_layout()
    return fig
