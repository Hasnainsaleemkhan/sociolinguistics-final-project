# Reviews of two Pakistani government apps: data, code, graphs

| | Citizen Portal | Pak Identity | Total |
|---|---|---|---|
| Listed on Google Play | about 124,000 | about 520,000 | about 644,000 |
| Downloaded (with text) | 62,885 | 60,164 | 123,049 |
| Analysed | 28,632 | 21,235 | 49,867 (41%) |

Downloaded on 25 December 2026: every text review Google Play would serve.

- `graphs/`: bar charts for each app, plus `both_apps_complaints.png`
- `code/`: Python code for each step, plus the JavaScript console version of the download
- `data/`: reviews without reviewer names, model scores, and the samples that were read
- `results/`: every number used in the paper

## Run it
    pip install -r requirements.txt
    python run_all.py

This takes about one minute and does not repeat the download. To collect new data:

    python code/0_extract_reviews.py com.govpk.citizensportal citizen_portal
    python code/0_extract_reviews.py pk.gov.nadra.pakid pak_identity

Reviewer names were removed, and phone numbers and emails were masked.
