"""Step 5: compare the two apps."""
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.stats import fisher_exact
import statsmodels.formula.api as smf
APPS = {"citizen_portal": "Citizen Portal", "pak_identity": "Pak Identity"}; COL = {"English": "#2a78d6", "Roman Urdu": "#eb6834"}
LISTED = {"citizen_portal": 124000, "pak_identity": 520000}   # shown on Google Play, 25 December 2026
INK, MUTE, GRID = "#1f1f1e", "#6b6a66", "#e4e3df"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5, "text.color": INK, "axes.labelcolor": MUTE, "xtick.color": MUTE, "ytick.color": MUTE, "axes.edgecolor": GRID, "axes.axisbelow": True,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "ytick.major.size": 0, "xtick.major.size": 0})
T = pd.concat([pd.read_csv(f"results/{a}/negative_in_high_star.csv").assign(app=a) for a in APPS])
f, A = plt.subplots(1, 2, figsize=(9, 4.8), sharey=True)
for ax, a in zip(A, APPS):
    src = ["Fresh random sample, read", "All reviews, NLP model"]
    for i, l in enumerate(COL):
        g = T[(T.app == a) & (T.language == l)].set_index("source").loc[src]; x = np.arange(2) + (i - .5) * .36
        ax.bar(x, g.share, .33, color=COL[l], label=l); ax.errorbar(x, g.share, yerr=[g.share - g.low, g.high - g.share], fmt="none", ecolor=INK, elinewidth=1, capsize=3)
        for p, v, h in zip(x, g.share, g.high): ax.text(p, h + .008, f"{v:.0%}", ha="center", fontsize=9.5)
    n = T[T.app == a].groupby("source").n.apply(list); ax.set_xticks(range(2), [f"Read one by one\n(n = {n[src[0]][0]} and {n[src[0]][1]})", f"NLP model\n(n = {n[src[1]][0]:,} and {n[src[1]][1]:,})"])
    ax.set_title(APPS[a], loc="left", fontsize=11.5, color=INK); ax.grid(axis="y", color=GRID, lw=.8); ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
A[0].set_ylabel("4–5 star reviews worded as complaints"); A[1].legend(frameon=False, loc="upper right")
f.suptitle("The gap is large in Citizen Portal and smaller in Pak Identity", x=.02, ha="left", fontsize=13, fontweight="bold")
f.subplots_adjust(.09, .13, .98, .82, .06); f.savefig("graphs/both_apps_complaints.png", dpi=200, facecolor="white")
R = []
for a in APPS:
    raw = pd.read_csv(f"data/{a}/reviews_anonymous.csv"); s = pd.read_csv(f"data/{a}/reviews_scored.csv")
    R.append([APPS[a], LISTED[a], len(raw), len(s), (s.language == "English").sum(), (s.language == "Roman Urdu").sum(), len(s) / len(raw)])
R = pd.DataFrame(R, columns=["app", "listed", "downloaded", "analysed", "english", "roman_urdu", "share_of_download"]); R.to_csv("results/record_counts.csv", index=False); print(R.to_string()); print("Total downloaded", R.downloaded.sum(), "analysed", R.analysed.sum())
v = pd.concat([pd.read_csv(f"data/{a}/validation_sample.csv").assign(app=a) for a in APPS], ignore_index=True); v["neg"] = (v.negative_wording == "Yes").astype(int); v["ru"] = (v.language == "Roman Urdu").astype(int); v["cp"] = (v.app == "citizen_portal").astype(int)
for l, g in v.groupby("language"):
    t = pd.crosstab(g.app, g.neg); print(l, "Citizen Portal vs Pak Identity, read sample:", t[1].to_dict(), "Fisher p =", round(fisher_exact(t)[1], 4))
m = smf.logit("neg ~ ru * cp", v).fit(disp=0); print("Interaction language x app, read sample: p =", round(m.pvalues["ru:cp"], 3))
t = pd.crosstab(v.language, v.neg); print("Both apps together, read sample:", t[1].to_dict(), "of 200 each, Fisher p =", fisher_exact(t)[1])
for a, g in v.groupby("app"):
    t = pd.crosstab(g.language, g.any_criticism); print("Broad rule (any criticism),", APPS[a], t["Yes"].to_dict(), "Fisher p =", fisher_exact(t)[1])
    t = pd.crosstab(g.language, g.first_label); print("First labels, before revision,", APPS[a], t["Yes"].to_dict(), "Fisher p =", fisher_exact(t)[1])
