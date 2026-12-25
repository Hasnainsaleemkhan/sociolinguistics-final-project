"""Step 2: NLP sentiment. One TF-IDF + logistic regression model per language learns which wording goes with
low (1-2) and high (4-5) ratings. Every review is scored by a model that did NOT see it (5-fold cross-validation).
A 4-5 star review scored as 'low' is worded like a complaint."""
import sys; APP = sys.argv[1]   # citizen_portal or pak_identity
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline, make_union
from sklearn.metrics import classification_report

d = pd.read_csv(f"data/{APP}/reviews_with_language.csv")
d = d[d.language != "Uncertain"].reset_index(drop=True)
d["review_no"] = d.index + 1
for lang, g in d.groupby("language"):
    model = make_pipeline(
        make_union(TfidfVectorizer(ngram_range=(1, 2), min_df=3, sublinear_tf=True),
                   TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=5, max_features=60000, sublinear_tf=True)),
        LogisticRegression(class_weight="balanced", max_iter=1000))
    y = (g.rating == "1-2").astype(int)
    p = cross_val_predict(model, g.comment, y, cv=StratifiedKFold(5, shuffle=True, random_state=1), method="predict_proba", n_jobs=4)[:, 1]
    d.loc[g.index, "p_negative"] = p.round(3)
    print(lang, len(g)); print(classification_report(y, p > .5, target_names=["4-5 stars", "1-2 stars"], digits=2))
d["nlp_negative"] = d.p_negative > .5
print(d.groupby(["language", "rating"]).nlp_negative.agg(["mean", "size"]).round(3))
d.to_csv(f"data/{APP}/reviews_scored.csv", index=False)
