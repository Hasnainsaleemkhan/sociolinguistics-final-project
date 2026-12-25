"""Step 1: decide the language of every review (English / Roman Urdu) with a character n-gram classifier.
Seeds are reviews whose common function words clearly belong to one language. Negative words
(not, nahi) and praise words are NOT used as seeds, to avoid favouring complaints or praise."""
import sys; APP = sys.argv[1]   # citizen_portal or pak_identity
import re, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_predict
from sklearn.pipeline import make_pipeline

RU = set("hai hain hy ka ki ke kar kr karo raha rahi rha rhi hota hoti hua mein mai se sy kuch koi kia kya aur yeh wala "
         "apni apna mera meri hum ap aap sab bhi tha thi gaya jata krta karta ko ho is ye par pe wo jo un in".split()) - {"is", "in", "un", "pe", "ho"}
EN = set("the is are was it this to of and for my i you have has when with in on that they we".split())

d = pd.read_csv(f"data/{APP}/reviews_anonymous.csv", dtype={"comment": str}).fillna("")
d["words"] = d.comment.str.split().str.len()
d["key"] = d.comment.str.lower().str.replace(r"\W+", "", regex=True)
latin = ~d.comment.str.contains("[\u0600-\u06ff\u0900-\u097f]")
print("all:", len(d))
d = d[latin & (d.words >= 5) & (d.stars != 3)].drop_duplicates("key").copy()
print("Latin script, 5+ words, not 3 stars, no duplicates:", len(d))
tok = d.comment.str.lower().str.findall("[a-z]+")
ru, en = tok.apply(lambda w: sum(x in RU for x in w)), tok.apply(lambda w: sum(x in EN for x in w))
seed = pd.Series(None, index=d.index, dtype=object)
seed[(ru >= 3) & (en <= 1)] = "Roman Urdu"
seed[(en >= 3) & (ru == 0)] = "English"
s = seed.dropna()
m = make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(1, 4), min_df=3, sublinear_tf=True),
                  LogisticRegression(C=10, class_weight="balanced", max_iter=1000))
m.fit(d.comment[s.index].str.lower(), s)
p = m.predict_proba(d.comment.str.lower())[:, list(m.classes_).index("Roman Urdu")]
d["p_roman_urdu"] = p.round(3)
d["language"] = pd.cut(p, [-1, .2, .8, 2], labels=["English", "Uncertain", "Roman Urdu"]).astype(str)
d["rating"] = d.stars.map({1: "1-2", 2: "1-2", 4: "4-5", 5: "4-5"})
print("seeds:", s.value_counts().to_dict()); print(pd.crosstab(d.language, d.rating))
d.drop(columns=["key", "language_guess"]).to_csv(f"data/{APP}/reviews_with_language.csv", index=False)
