"""Step 4: all graphs, drawn from the CSV files in results/ and data/."""
import os, sys, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
BLUE, ORANGE, INK, MUTE, GRID = "#2a78d6", "#eb6834", "#1f1f1e", "#6b6a66", "#e4e3df"
COL = {"English": BLUE, "Roman Urdu": ORANGE}; L = list(COL)
APP = sys.argv[1]; NAME = {"citizen_portal": "Citizen Portal", "pak_identity": "Pak Identity"}[APP]; CP = APP == "citizen_portal"; os.makedirs(f"graphs/{APP}", exist_ok=True)
TOTAL = len(pd.read_csv(f"data/{APP}/reviews_scored.csv", usecols=["stars"]))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5, "text.color": INK, "axes.labelcolor": MUTE, "xtick.color": MUTE, "ytick.color": MUTE,
    "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.axisbelow": True, "ytick.major.size": 0, "xtick.major.size": 0})
def finish(f, name, title):
    f.suptitle(f"{NAME}: {title}", x=.02, ha="left", fontsize=12, fontweight="bold")
    f.savefig(f"graphs/{APP}/{name}.png", dpi=200, facecolor="white"); plt.close(f)
def pair(ax, labels, vals, lo=None, hi=None, fmt="{:.0%}"):
    x = np.arange(len(labels))
    for i, l in enumerate(L):
        p = x + (i - .5) * .36; v = np.array(vals[l]); ax.bar(p, v, .33, color=COL[l], label=l)
        top = v
        if lo: ax.errorbar(p, v, yerr=[v - np.array(lo[l]), np.array(hi[l]) - v], fmt="none", ecolor=INK, elinewidth=1, capsize=3); top = np.array(hi[l])
        for a, b, t in zip(p, v, top): ax.text(a, t + ax.pad, fmt.format(b), ha="center", va="bottom", fontsize=9.5, color=INK)
    ax.set_xticks(x, labels); ax.grid(axis="y", color=GRID, lw=.8); ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))

s = pd.read_csv(f"results/{APP}/stars_by_language.csv", index_col=0); sh = s.div(s.sum(axis=1), axis=0)
f, ax = plt.subplots(figsize=(8, 4.6)); ax.pad = .008; pair(ax, ["1 star", "2 stars", "4 stars", "5 stars"], {l: sh.loc[l].values for l in L}); ax.legend(frameon=False, loc="upper center"); ax.set_ylabel("Share of reviews in that language")
f.subplots_adjust(.1, .15, .98, .88); finish(f, "1_star_ratings", "star ratings by language")

n = pd.read_csv(f"results/{APP}/negative_in_high_star.csv"); src = list(n.source.unique()); g = lambda k: {l: n[n.language == l].set_index("source").loc[src, k].values for l in L}
f, ax = plt.subplots(figsize=(8, 4.8)); ax.pad = .01; N = n.groupby("source").n.apply(list)
pair(ax, [f"{a}\n(n = {N[a][0]:,} and {N[a][1]:,})" for a in src], g("share"), g("low"), g("high")); ax.legend(frameon=False, loc="upper right"); ax.set_ylabel("Share worded as a complaint"); ax.set_ylim(0, n.high.max() * 1.3)
f.subplots_adjust(.1, .19, .98, .88); finish(f, "2_complaints_with_high_stars", "complaints under 4–5 stars")

if CP:   # Pak Identity has too few reviews before 2022 for a timeline
    from statsmodels.stats.proportion import proportion_confint as ci
    y = pd.read_csv(f"results/{APP}/by_period.csv"); y = y[y.rating == "4-5"]; P = list(y.period.unique()); G = {l: y[y.language == l].set_index("period").loc[P] for l in L}
    B = {l: ci((G[l].n * G[l].nlp_negative).round(), G[l].n, method="wilson") for l in L}
    f, ax = plt.subplots(figsize=(8, 4.6)); ax.pad = .006; pair(ax, P, {l: G[l].nlp_negative.values for l in L}, {l: np.array(B[l][0]) for l in L}, {l: np.array(B[l][1]) for l in L}); ax.legend(frameon=False, loc="upper left"); ax.set_ylabel("4–5 star reviews worded as complaints"); ax.set_ylim(0, .55)
    f.subplots_adjust(.1, .15, .98, .88); finish(f, "3_change_over_time", "estimated complaints under 4–5 stars over time")

F = pd.read_csv(f"results/{APP}/features.csv"); K = list(F.feature.unique())
f, A = plt.subplots(1, 2, figsize=(9.5, 5), sharey=True, sharex=True)
for ax, b, t in zip(A, ["1-2", "4-5"], ["1–2 stars", "4–5 stars"]):
    for i, l in enumerate(L):
        v = F[(F.rating == b) & (F.language == l)].set_index("feature").loc[K, "share"].values; p = np.arange(len(K)) + (i - .5) * .36; ax.barh(p, v, .33, color=COL[l], label=l)
        for a, c in zip(p, v): ax.text(c + .006, a, f"{c:.1%}", va="center", fontsize=9, color=INK)
    ax.set_title(t, loc="left", fontsize=11, color=INK); ax.set_yticks(range(len(K)), K); ax.set_xlim(0, F.share.max() + .06); ax.set_xticks(np.arange(0, F.share.max(), .1)); ax.grid(axis="x", color=GRID, lw=.8); ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
A[0].invert_yaxis(); A[0].legend(frameon=False, loc="lower right")
f.subplots_adjust(.22, .13, .98, .85, .06); finish(f, "4_language_features", "types of expression by rating")

S = pd.read_csv(f"results/{APP}/distinctive_words.csv"); f, A = plt.subplots(2, 2, figsize=(9, 7.6))
for r, l in enumerate(L):
    for c, b in enumerate(["1-2", "4-5"]):
        ax = A[r, c]; w = S[(S.language == l) & (S.rating == b)].head(10)[::-1]; ax.barh(w.word, w.z, .7, color=COL[l]); ax.set_title(f"{l}, {b.replace('-', '–')} stars", loc="left", fontsize=11, color=INK); ax.grid(axis="x", color=GRID, lw=.8)
        if r: ax.set_xlabel("Distinctiveness (z-score)")
f.subplots_adjust(.13, .12, .98, .89, .3, .25); finish(f, "5_distinctive_words", "words that most separate low and high ratings")

if not CP: sys.exit()   # only Citizen Portal has the 200 coded reviews
c = pd.read_csv(f"data/{APP}/coded_200.csv"); T = ["Direct", "Polite/hedged", "Sarcastic", "Unclear"]; C = [BLUE, "#1baf7a", "#eda100", "#b9b8b2"]
f, ax = plt.subplots(figsize=(8.5, 4)); q = [(l, b) for l in L for b in ("1-2", "4-5")]
for i, (l, b) in enumerate(q):
    left = 0; v = c[(c.language == l) & (c.rating == b)]["style"].value_counts(normalize=True).reindex(T).fillna(0)
    for t, k in zip(T, C):
        ax.barh(i, v[t], .62, left=left, color=k, edgecolor="white", lw=2, label=t if i == 0 else None)
        if v[t] >= .08: ax.text(left + v[t] / 2, i, f"{v[t]:.0%}", ha="center", va="center", fontsize=9.5, color="white" if t == "Direct" else INK)
        left += v[t]
ax.set_yticks(range(4), [f"{l}, {b.replace('-', '–')} stars" for l, b in q]); ax.invert_yaxis(); ax.set_xlim(0, 1); ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1)); ax.legend(frameon=False, ncol=4, loc="lower left", bbox_to_anchor=(0, 1))
f.subplots_adjust(.24, .16, .97, .79); finish(f, "6_style", "style of the coded reviews")
