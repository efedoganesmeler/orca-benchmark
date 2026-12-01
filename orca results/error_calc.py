"""
Figures and tables for the ORCA geometry benchmark.

Reads results_avg.csv (run the script from the folder that contains it) and
writes figures (PDF + PNG) and tables (CSV) into a "figures" folder.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.ticker import ScalarFormatter

CSV_PATH = Path("results_avg.csv")
OUT_DIR = Path("figures")

EXP_R = {"H2": 0.741, "H2O": 0.958, "HF": 0.917, "N2": 1.098, "CO": 1.128}
EXP_ANGLE = 104.5

METHODS = ["HF", "B3LYP", "MP2"]
METHOD_LABELS = {"HF": "RHF", "B3LYP": "B3LYP", "MP2": "MP2"}
BASES = ["STO-3G", "def2-SVP", "def2-TZVP"]

COLORS = {"HF": "#0072B2", "B3LYP": "#D55E00", "MP2": "#009E73"}
MARKERS = {"STO-3G": "o", "def2-SVP": "s", "def2-TZVP": "^", "def2-QZVP": "D"}

MOL_LABELS = {"H2": r"H$_2$", "H2O": r"H$_2$O", "HF": "HF", "N2": r"N$_2$", "CO": "CO"}

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 9,
    "axes.labelsize": 9,
    "axes.titlesize": 9,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 8,
    "legend.title_fontsize": 8,
    "legend.frameon": False,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.linewidth": 0.8,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": "0.9",
    "grid.linewidth": 0.6,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "lines.linewidth": 1.4,
    "lines.markersize": 5.5,
    "mathtext.default": "regular",
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "figure.dpi": 150,
})


def load_data():
    df = pd.read_csv(CSV_PATH)
    df["method"] = pd.Categorical(df["method"], categories=METHODS, ordered=True)
    df["basis"] = pd.Categorical(df["basis"], categories=BASES, ordered=True)
    if df[["method", "basis"]].isna().any().any():
        raise ValueError("The CSV has a method or basis set that is not in METHODS / BASES.")
    df["err"] = df["r"] - df["molecule"].map(EXP_R)
    df["abs_err"] = df["err"].abs()
    df["angle_err"] = df["angle"] - EXP_ANGLE
    return df


def save(fig, name):
    OUT_DIR.mkdir(exist_ok=True)
    fig.savefig(OUT_DIR / f"{name}.pdf")
    fig.savefig(OUT_DIR / f"{name}.png", dpi=300)
    plt.close(fig)


def method_handles():
    return [Line2D([0], [0], color=COLORS[m], lw=1.6, label=METHOD_LABELS[m]) for m in METHODS]


def basis_handles():
    return [Line2D([0], [0], color="0.3", marker=MARKERS[b], ls="none", label=b) for b in BASES]


def draw_point(ax, x, y, method, basis, **kw):
    ax.plot(x, y, marker=MARKERS[basis], color=COLORS[method], ls="none",
            mec="white", mew=0.6, zorder=3, **kw)

def figure_signed_error(df):
    molecules = list(EXP_R)
    fig, axes = plt.subplots(2, 3, figsize=(7.0, 4.6), sharex=True, sharey=True, constrained_layout=True)
    axes = axes.ravel()
    x = np.arange(len(BASES))

    for i, (ax, mol) in enumerate(zip(axes, molecules)):
        ax.axhline(0, color="0.4", lw=0.9, zorder=1)
        for method in METHODS:
            sub = df[(df["molecule"] == mol) & (df["method"] == method)].sort_values("basis")
            xs = [BASES.index(b) for b in sub["basis"]]
            ax.plot(xs, sub["err"], color=COLORS[method], zorder=2)
            for xi, yi, b in zip(xs, sub["err"], sub["basis"]):
                draw_point(ax, xi, yi, method, b)
        ax.set_title(f"({'abcde'[i]}) {MOL_LABELS[mol]}", loc="left")
        ax.set_xticks(x)
        ax.set_xticklabels(BASES)
        ax.set_xlim(-0.4, len(BASES) - 0.6)

    for ax in axes[[0, 3]]:
        ax.set_ylabel(r"$r - r_{exp}$ (Å)")
    for ax in axes[[2, 3, 4]]:
        ax.set_xlabel("Basis set")
    axes[2].tick_params(labelbottom=True)
    
    #legend part
    leg_ax = axes[5]
    leg_ax.axis("off")
    first = leg_ax.legend(handles=method_handles(), title="Method", loc="upper left")
    leg_ax.add_artist(first)
    leg_ax.legend(handles=basis_handles(), title="Basis set", loc="lower left")

    save(fig, "fig1_signed_error")

def figure_cost_accuracy(df):
    g = (df.groupby(["method", "basis"], observed=True)
           .agg(mae=("abs_err", "mean"), runtime=("runtime", "mean"))
           .reset_index())

    fig, ax = plt.subplots(figsize=(3.3, 2.7), constrained_layout=True)
    for method in METHODS:
        sub = g[g["method"] == method].sort_values("basis")
        ax.plot(sub["runtime"], sub["mae"], color=COLORS[method], lw=0.9, alpha=0.7, zorder=1)
        for _, row in sub.iterrows():
            draw_point(ax, row["runtime"], row["mae"], method, row["basis"], ms=7)

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(2, 20)
    ax.set_ylim(0.004, 0.1)
    ax.set_xlabel("Mean runtime per job (s)")
    ax.set_ylabel("Mean absolute bond-length error (Å)")
    for axis, ticks in ((ax.xaxis, [2, 5, 10, 20]), (ax.yaxis, [0.005, 0.01, 0.02, 0.05])):
        axis.set_major_formatter(ScalarFormatter())
        axis.set_ticks(ticks)
        axis.set_minor_formatter(plt.NullFormatter())

    first = ax.legend(handles=method_handles(), title="Method", loc="upper right",
                      bbox_to_anchor=(1.0, 1.0))
    ax.add_artist(first)
    ax.legend(handles=basis_handles(), title="Basis set", loc="upper right",
              bbox_to_anchor=(1.0, 0.70))

    save(fig, "fig2_accuracy_vs_cost")


def make_tables(df):
    OUT_DIR.mkdir(exist_ok=True)

    mae = df.pivot_table(index="method", columns="basis", values="abs_err",
                         observed=True).round(3)
    mae = mae.rename(index=METHOD_LABELS)
    mae.to_csv(OUT_DIR / "table1_mean_abs_error.csv")
    print("Table 1: mean absolute bond-length error (Å), average over the molecules")
    print(mae.to_string(), "\n")

    water = (df[df["molecule"] == "H2O"]
             .sort_values(["method", "basis"])
             [["method", "basis", "r", "angle", "err", "angle_err"]]
             .astype({"method": str, "basis": str})
             .rename(columns={"r": "O-H (Å)", "angle": "H-O-H (deg)",
                              "err": "O-H error (Å)", "angle_err": "angle error (deg)"}))
    water["method"] = water["method"].replace(METHOD_LABELS)
    water.loc[len(water)] = ["Experiment", "", EXP_R["H2O"], EXP_ANGLE, np.nan, np.nan]
    water = water.round({"O-H (Å)": 3, "H-O-H (deg)": 2,
                         "O-H error (Å)": 3, "angle error (deg)": 2})
    water.to_csv(OUT_DIR / "table2_water.csv", index=False)
    print("Table 2: water")
    print(water.to_string(index=False))


def main():
    df = load_data()
    figure_signed_error(df)
    figure_cost_accuracy(df)
    make_tables(df)
    print(f"\nFigures and tables written to {OUT_DIR.resolve()}")

print(load_data())

if __name__ == "__main__":
    main()