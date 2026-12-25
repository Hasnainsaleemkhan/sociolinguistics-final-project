(async () => {
  const app = new URLSearchParams(location.search).get("id");
  const PAGE = 2000, all = new Map();
  const wait = ms => new Promise(r => setTimeout(r, ms));

  async function getPage(star, token) {
    const inner = JSON.stringify([null, [2, 2, [PAGE, null, token], null, [null, star]], [app, 7]]);
    const body = new URLSearchParams({ "f.req": JSON.stringify([[["oCPfdb", inner, null, "generic"]]]) });
    const res = await fetch("/_/PlayStoreUi/data/batchexecute?hl=en&gl=pk", { method: "POST", body, credentials: "omit" });
    if (!res.ok) throw new Error("HTTP " + res.status);
    const line = (await res.text()).split("\n").find(l => l.includes('"oCPfdb"'));
    const frame = JSON.parse(line)[0];
    if (!frame[2]) {
      if (token && frame[5] && frame[5][0] === 3) return [[], null];
      throw new Error("empty answer");
    }
    const data = JSON.parse(frame[2]);
    if (!data || !data[0]) return [[], null];
    const next = data[1] && data[1][data[1].length - 1];
    return [data[0], typeof next === "string" && next ? next : null];
  }

  async function getStar(star) {
    let token = null, tries = 0, n = 0;
    while (true) {
      try {
        const [rows, next] = await getPage(star, token);
        for (const r of rows) all.set(r[0], [r[1][0], r[2], new Date(r[5][0] * 1000).toISOString().slice(0, 10), r[4] || ""]);
        n += rows.length; tries = 0; token = next;
        console.log(`${star} stars: ${n} reviews`);
        if (!token) return console.log(`${star} stars: finished`);
        await wait(200);
      } catch (e) {
        if (++tries > 5) return console.warn(`${star} stars: INCOMPLETE, stopped at ${n} (${e.message})`);
        await wait(2000 * tries);
      }
    }
  }

  await Promise.all([1, 2, 3, 4, 5].map(getStar));   // all star levels in parallel
  if (!all.size) return console.error("No reviews received, so no file was saved.");

  const cell = v => {
    let s = String(v).replace(/\s+/g, " ").trim();
    if (/^[=+\-@]/.test(s)) s = "'" + s;
    return '"' + s.replace(/"/g, '""') + '"';
  };
  const rows = [...all.values()].filter(r => r[3].trim());
  const csv = "\ufeff" + [["name", "stars", "date", "comment"], ...rows].map(r => r.map(cell).join(",")).join("\r\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
  a.download = app + "_reviews.csv";
  document.body.append(a); a.click(); a.remove();

  const count = {}; rows.forEach(r => count[r[1]] = (count[r[1]] || 0) + 1);
  console.table(Object.entries(count).map(([stars, reviews]) => ({ stars, reviews, percent: (100 * reviews / rows.length).toFixed(1) })));
  console.log(`DONE: ${rows.length} reviews saved in one file`);
})();
