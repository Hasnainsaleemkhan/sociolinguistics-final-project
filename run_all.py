"""Runs everything for both apps. Start it from this folder: python run_all.py"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}
def run(step, *args):
    r = subprocess.run([sys.executable, "-W", "ignore", f"code/{step}.py", *args], capture_output=True, text=True, encoding="utf-8", env=ENV)
    if r.returncode: raise SystemExit(f"{step} {args}\n{r.stderr}")
    return r.stdout
def app(a):
    out = {s: run(s, a) for s in ["1_language_id", "2_sentiment_model", "3_results", "4_graphs"]}
    open(f"results/{a}/all_results.txt", "w", encoding="utf-8").write(out["3_results"])
    open(f"results/{a}/model_accuracy.txt", "w", encoding="utf-8").write(out["1_language_id"] + out["2_sentiment_model"])
    print(a, "done", flush=True)
with ThreadPoolExecutor(2) as p: list(p.map(app, ["citizen_portal", "pak_identity"]))
t = run("5_compare_apps"); open("results/both_apps.txt", "w", encoding="utf-8").write(t); print(t)
