"""Download every Google Play review the store will serve for one app, in parallel, into one CSV.
Setup:  pip install google-play-scraper
Run:    python extract_reviews.py pk.gov.nadra.pakid pak_identity
"""
import csv, re, sys, time
from collections import Counter
from multiprocessing import Pool
from google_play_scraper import Sort, reviews

LANGS = ["en", "ur"]
PAGE = 2000

RU = set("hai hain hy nahi nahin nhi nai ka ki ke kar kr karo raha rahi rha rhi hota hoti hua mein mai "
         "se sy bohat bahut boht bht acha achi kuch koi kia kya aur yeh wala apni apna mera meri hum ap aap "
         "sab bhi tha thi gaya jata krta karta".split())
EN = set("the is are was it this to of and for my not very i you have has when but with in on".split())

def language(text):
    """Rough guess from common words. Check by hand before using it in a paper."""
    if re.search("[\u0600-\u06ff\u0900-\u097f]", text): return "Other script"
    w = re.findall("[a-z]+", text.lower())
    r, e = sum(x in RU for x in w), sum(x in EN for x in w)
    if r >= 2 and r >= e: return "Roman Urdu"
    if e >= 2 and r <= 1: return "English"
    return "Unclear"

def fetch(job):
    app, star, lang = job
    rows, token, tries = {}, None, 0
    while True:
        try:
            page, new = reviews(app, lang=lang, country="pk", sort=Sort.NEWEST, count=PAGE,
                                filter_score_with=star, continuation_token=token)
        except Exception as err:
            tries += 1
            if tries > 5: return job, rows, f"INCOMPLETE ({err!r:.80})"
            time.sleep(2 * tries); continue
        tries, token = 0, new
        for x in page:
            rows[x["reviewId"]] = (x["userName"], x["score"], str(x["at"])[:10], (x["content"] or "").strip())
        if token.token is None: return job, rows, "complete"
        time.sleep(0.2)

def safe(s):  # stop Excel treating text as a formula
    s = re.sub(r"\s+", " ", s or "")
    return "'" + s if s[:1] in "=+-@" else s

if __name__ == "__main__":
    app, name = sys.argv[1], sys.argv[2]
    everything, t0 = {}, time.time()
    jobs = [(app, s, l) for s in (5, 1, 4, 3, 2) for l in LANGS]
    with Pool(5) as pool:
        for job, rows, status in pool.imap_unordered(fetch, jobs):
            print(f"{job[1]} stars, {job[2]}: {len(rows):,} reviews, {status}", flush=True)
            everything.update(rows)
    data = sorted((r for r in everything.values() if r[3]), key=lambda r: r[2], reverse=True)
    with open(f"{name}_reviews.csv", "w", newline="", encoding="utf-8-sig") as f, \
         open(f"{name}_reviews_anonymous.csv", "w", newline="", encoding="utf-8-sig") as g:
        a, b = csv.writer(f), csv.writer(g)
        a.writerow(["name", "stars", "date", "language_guess", "comment"])
        b.writerow(["id", "stars", "date", "language_guess", "comment"])
        for i, (user, stars, date, text) in enumerate(data, 1):
            rest = [stars, date, language(text), safe(text)]
            a.writerow([safe(user), *rest]); b.writerow([f"R{i:06d}", *rest])
    print(f"Saved {len(data):,} reviews in {time.time()-t0:.0f}s; by stars:", sorted(Counter(r[1] for r in data).items()))
