"""Step 3: check the model against hand labels, then calculate every number used in the paper."""
import sys; APP = sys.argv[1]   # citizen_portal or pak_identity
import os, re, numpy as np, pandas as pd, statsmodels.formula.api as smf
from scipy.stats import fisher_exact
from statsmodels.stats.proportion import proportion_confint as ci
d = pd.read_csv(f"data/{APP}/reviews_scored.csv"); v = pd.read_csv(f"data/{APP}/validation_sample.csv"); coded = f"data/{APP}/coded_200.csv"; c = pd.read_csv(coded) if os.path.exists(coded) else None   # only Citizen Portal has this sample
total = len(pd.read_csv(f"data/{APP}/reviews_anonymous.csv"))
L = ["English", "Roman Urdu"]; v["neg"] = v.negative_wording == "Yes"
if c is not None: c["neg"] = c.sentiment < 0
print("Reviews analysed:", len(d), f"= {len(d)/total:.1%} of {total:,}")
v = v.merge(d[["comment", "nlp_negative"]], on="comment", validate="one_to_one"); assert len(v) == 200
rows = []
def add(source, lang, k, n): lo, hi = ci(k, n, method="wilson"); rows.append([source, lang, k, n, k/n, lo, hi])
print("\nMODEL CHECK on the fresh random 4-5 star sample")
for l in L:
    g = v[v.language == l]; tp = (g.neg & g.nlp_negative).sum()
    print(f"{l}: agreement {(g.neg == g.nlp_negative).mean():.0%}, finds {tp}/{g.neg.sum()} complaints, false alarms {(~g.neg & g.nlp_negative).sum()}/{(~g.neg).sum()}")
    if c is not None: h = c[(c.language == l) & (c.rating == "4-5")]; add("First sample, read", l, h.neg.sum(), len(h))
    add("Fresh random sample, read", l, g.neg.sum(), len(g))
    a = d[(d.language == l) & (d.rating == "4-5")]; add("All reviews, NLP model", l, a.nlp_negative.sum(), len(a))
t = pd.DataFrame(rows, columns=["source", "language", "negative", "n", "share", "low", "high"]); t.to_csv(f"results/{APP}/negative_in_high_star.csv", index=False); print("\n", t.round(3))
for s, g in t.groupby("source"): print(s, "Fisher p =", fisher_exact([[x.negative, x.n - x.negative] for x in g.itertuples()])[1])
h = d[d.rating == "4-5"].copy(); h["ru"] = (h.language == "Roman Urdu").astype(int); h["neg"] = h.nlp_negative.astype(int); h["lw"] = np.log(h.words); h["year"] = h.date.str[:4]
m = smf.logit("neg ~ ru + lw + C(year)", h).fit(disp=0); o = np.exp(m.conf_int().loc["ru"])
print(f"\nOdds ratio Roman Urdu vs English, same length and year: {np.exp(m.params['ru']):.2f} (95% CI {o[0]:.2f}-{o[1]:.2f}), p = {m.pvalues['ru']:.2g}")
INT = r"\b(?:very|vry|v|worst|totally|extremely|really|realy|absolutely|highly|completely|always|never|ever|best|b[aou]?h[aou]?[aou]?t|bohoo?t|b[aou]h[aou]t+|buhut|bilkul|bilkull|tareen|treen|hamesha|kabhi|kabi|sab se|sab sy|sb se|sb sy|intehai|zyada|ziada|zada|ziyada|itn[aie])\b|!!|(?:a{4,}|e{4,}|i{4,}|o{4,}|u{4,}|y{4,}|r{4,}|s{4,}|t{4,}|n{4,})"   # checked against the 200 hand labels: 92-98% agreement
W = {"Intensifiers": INT,
     "Request words": r"please|pl[sz]+|pleas|kindly|request|m[ei]h[ae]?r?bani|guzarish|darkhwast",
     "Thanks": r"thanks?|thanku|thankful|thnx|thx|shuk[ra]i?r?i?ya|shukria|shukar",
     "Political leader or party": r"imran|ik|pmik|pti|khan|niazi|nawaz|shahbaz|pmln",
     "Religious expressions": r"allah|insha ?a?llah|mashallah|masha|alhamdul+il+ah|jazakallah|jazak|ameen|god"}
F = []
for k, r in W.items():
    d[k] = d.comment.str.contains(r if k == "Intensifiers" else rf"\b(?:{r})\b", case=False, regex=True)
    for (l, b), g in d.groupby(["language", "rating"]):
        lo, hi = ci(g[k].sum(), len(g), method="wilson"); F.append([k, l, b, g[k].mean(), lo, hi, len(g)])
F = pd.DataFrame(F, columns=["feature", "language", "rating", "share", "low", "high", "n"]); F.to_csv(f"results/{APP}/features.csv", index=False)
print("\n", F.pivot_table(index="feature", columns=["language", "rating"], values="share").round(3))
d["lw"] = np.log(d.words); d["ru"] = (d.language == "Roman Urdu").astype(int)
for k in W:
    for b in ["1-2", "4-5"]:
        g = d[d.rating == b].assign(y=lambda x: x[k].astype(int)); m = smf.logit("y ~ ru + lw", g).fit(disp=0); print(f"{k} {b}: OR {np.exp(m.params['ru']):.2f}, p {m.pvalues['ru']:.1g}")
d["year"] = d.date.str[:4].astype(int); d["period"] = pd.cut(d.year, [2017, 2018, 2019, 2020, 2021, 2026], labels=["2018", "2019", "2020", "2021", "2022-26"])
y = d.groupby(["period", "language", "rating"], observed=True).agg(n=("words", "size"), nlp_negative=("nlp_negative", "mean")).reset_index(); y.to_csv(f"results/{APP}/by_period.csv", index=False)
print("\n", y[y.rating == "4-5"].round(3)); print(d.groupby(["period", "language"], observed=True).stars.apply(lambda s: (s > 3).mean()).unstack().round(2))
S = []   # most distinctive words: weighted log-odds with an informative prior (Monroe et al. 2008)
stop = set("the is a an and to of in it this i you for my on are was app aap hai ha he hy h ka ki ke k ko se sy me mein main b bhi or aur ye is by just even when that so with at we be kr nhi nai not no ho kia bh as have has can any they but".split())
for l in L:
    g = d[d.language == l]; T = g.comment.str.lower().str.findall(r"[a-z]{2,}").apply(lambda w: set(w) - stop)
    A, B = [T[g.rating == b].explode().value_counts() for b in ("1-2", "4-5")]; Z = pd.concat([A, B], axis=1).fillna(0); Z.columns = ["a", "b"]; Z = Z[Z.sum(axis=1) >= 20]
    p = Z.sum(axis=1); p = p / p.sum() * 500; a, b = Z.a + p, Z.b + p; A0, B0 = Z.a.sum() + 500, Z.b.sum() + 500
    z = (np.log(a / (A0 - a)) - np.log(b / (B0 - b))) / np.sqrt(1 / a + 1 / b)
    S += [[l, "1-2", w, x] for w, x in z.nlargest(12).items()] + [[l, "4-5", w, -x] for w, x in z.nsmallest(12).items()]
S = pd.DataFrame(S, columns=["language", "rating", "word", "z"]); S.to_csv(f"results/{APP}/distinctive_words.csv", index=False)
print(S.groupby(["language", "rating"]).word.apply(", ".join).to_string())
d.groupby(["language", "stars"]).size().unstack().to_csv(f"results/{APP}/stars_by_language.csv")
print(d.groupby(["language", "stars"]).size().unstack(), d.groupby(["language","rating"]).words.median())
