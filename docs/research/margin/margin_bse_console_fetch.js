// <!-- pk: lane=margin; git=meridian-engine:docs/research/margin/margin_bse_console_fetch.js -->
// Margin lane v2: fetch BSE risk parameter files, beginning of day (mode B)
// and final (mode Z), for every weekday 24 Aug to 15 Dec 2026.
// Paste into Chrome DevTools > Console while on
// https://www.bseindia.com/markets/derivatives/derireports/riskparameternew
// For each date it asks BSE's own API which files exist (as the page does),
// then downloads exactly those from www.bseindia.com/bsedata/Risk_Automate/.
// Slow on purpose (3 s between requests; on 406 it waits 60 s, up to 3 tries),
// because the site's bot filter blocks fast requests.
// No login, no credentials. Reads no prices (Q1-R untouched).
// Saves the ZIPs to Downloads, then margin_bse_fetch_log.csv and
// margin_bse_api_listing.json.
(async () => {
  const API = "https://api.bseindia.com/BseIndiaAPI/api/LoadData/w";
  const FILES = "https://www.bseindia.com/bsedata/Risk_Automate/";
  const WANT = { B: "bod", Z: "final" };
  const start = new Date(Date.UTC(2026, 7, 24)), end = new Date(Date.UTC(2026, 11, 15));
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const save = (blob, name) => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 15000);
  };
  async function get(url, asJson) {
    for (let t = 1; t <= 3; t++) {
      try {
        const r = await fetch(url, { credentials: "include" });
        if (r.status === 406 || r.status === 403) {
          console.warn(`blocked (${r.status}), waiting 60 s, try ${t}/3`, url);
          await sleep(60000); continue;
        }
        if (!r.ok) return { status: r.status };
        return { status: r.status, body: asJson ? await r.json() : await r.blob() };
      } catch (e) { if (t === 3) return { status: -1, err: String(e) }; await sleep(10000); }
    }
    return { status: 406 };
  }
  const log = [], listing = {};
  for (let d = new Date(start); d <= end; d.setUTCDate(d.getUTCDate() + 1)) {
    const wd = d.getUTCDay(); if (wd === 0 || wd === 6) continue;
    const ymd = d.toISOString().slice(0, 10).replace(/-/g, "");
    const iso = `${ymd.slice(0,4)}-${ymd.slice(4,6)}-${ymd.slice(6)}`;
    const names = {};
    for (const flag of [0, 1]) {
      const r = await get(`${API}?date=${ymd}&flag=${flag}`, true);
      const rows = (r.body && r.body.Table) || [];
      listing[`${iso}/flag${flag}`] = { status: r.status, rows: rows.map(x => [x.File_Mode, x.FILE_TYPE, x.File_Path, x.InsDttm]) };
      for (const x of rows) if (WANT[x.File_Mode]) {
        const n = String(x.File_Path).split("/").pop();
        names[n] = WANT[x.File_Mode];
      }
      await sleep(3000);
    }
    if (!Object.keys(names).length) {
      log.push({ date: iso, kind: "-", file: "", status: "no files listed", bytes: 0 });
      console.log(iso, "no files listed"); continue;
    }
    for (const [n, kind] of Object.entries(names)) {
      const r = await get(FILES + n, false);
      let bytes = 0, status = String(r.status);
      if (r.body) {
        bytes = r.body.size;
        const h = new Uint8Array(await r.body.slice(0, 2).arrayBuffer());
        if (h[0] === 0x50 && h[1] === 0x4b) save(r.body, n); else status = "not a zip";
      }
      log.push({ date: iso, kind, file: n, status, bytes });
      console.log(iso, kind, n, status, bytes);
      await sleep(3000);
    }
  }
  console.table(log);
  const ok = log.filter(x => x.status === "200");
  console.log(`saved ${ok.length} files; dates with no files listed: ` +
    log.filter(x => x.status === "no files listed").map(x => x.date).join(", "));
  const csv = "date,kind,file,status,bytes\n" + log.map(x => [x.date, x.kind, x.file, x.status, x.bytes].join(",")).join("\n");
  save(new Blob([csv], { type: "text/csv" }), "margin_bse_fetch_log.csv");
  save(new Blob([JSON.stringify(listing, null, 1)], { type: "application/json" }), "margin_bse_api_listing.json");
})();
