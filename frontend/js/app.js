// CrewForge app page: start a run, read the streamed progress, render results, keep local history.
(() => {
  const API = window.CREWFORGE_API || "";
  const STEPS = ["Research Agent", "Content Strategist", "Content Writer", "Editor & Fact-Checker", "SEO Agent"];
  const TABS = [["article", "Final article"], ["research", "Research"], ["outline", "Outline"], ["seo", "SEO"]];
  const KEY = "crewforge.history";
  const $ = (s) => document.querySelector(s);
  const el = { form: $("#form"), topic: $("#topic"), run: $("#run"), err: $("#err"), pipe: $("#pipe"), bar: $("#bar"),
    term: $("#term"), tabs: $("#tabs"), doc: $("#doc"), hist: $("#hist"), histEmpty: $("#histEmpty") };
  let run = null, tab = "article", seen = [];

    // ---- small safe markdown renderer (input is HTML-escaped first) ----
  const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  const inline = (s) => esc(s)
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/\*(.+?)\*/g, "<em>$1</em>")
    .replace(/`(.+?)`/g, "<code>$1</code>")
    .replace(/\[([^\]]+)\]\((https?:\/\/[^\s)"']+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
  const cells = (row) => row.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map((c) => c.trim());
  const isSep = (row) => /^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$/.test(row);
  function md(src) {
    const out = []; let list = null;
    const close = () => { if (list) { out.push(`</${list}>`); list = null; } };
    const lines = src.split("\n");
    for (let i = 0; i < lines.length; i++) {
      const line = lines[i]; let m;
      if (line.trim().startsWith("|") && i + 1 < lines.length && isSep(lines[i + 1])) {
        close();
        const head = cells(line), body = []; i += 2;
        while (i < lines.length && lines[i].trim().startsWith("|")) { body.push(cells(lines[i])); i++; }
        i--;
        out.push('<div class="tbl"><table><thead><tr>' + head.map((c) => `<th>${inline(c)}</th>`).join("") + "</tr></thead><tbody>"
          + body.map((r) => "<tr>" + r.map((c) => `<td>${inline(c)}</td>`).join("") + "</tr>").join("") + "</tbody></table></div>");
      } else if (/^\s*([-*_])(\s*\1){2,}\s*$/.test(line)) { close(); out.push("<hr>"); }
      else if ((m = line.match(/^(#{1,6})\s+(.*)/))) { close(); const n = Math.min(m[1].length + 1, 6); out.push(`<h${n}>${inline(m[2])}</h${n}>`); }
      else if ((m = line.match(/^\s*>\s?(.*)/))) { close(); out.push(`<blockquote>${inline(m[1])}</blockquote>`); }
      else if ((m = line.match(/^\s*[-*\u2022]\s+(.*)/))) { if (list !== "ul") { close(); out.push("<ul>"); list = "ul"; } out.push(`<li>${inline(m[1])}</li>`); }
      else if ((m = line.match(/^\s*\d+\.\s+(.*)/))) { if (list !== "ol") { close(); out.push("<ol>"); list = "ol"; } out.push(`<li>${inline(m[1])}</li>`); }
      else if (!line.trim()) close();
      else { close(); out.push(`<p>${inline(line)}</p>`); }
    }
    close(); return out.join("");
  }

  // ---- history ----
  const loadHist = () => { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch { return []; } };
  const saveHist = (list) => { try { localStorage.setItem(KEY, JSON.stringify(list.slice(0, 12))); } catch { /* storage unavailable */ } };
  function renderHist() {
    const list = loadHist();
    el.hist.innerHTML = ""; el.histEmpty.hidden = list.length > 0;
    list.forEach((item) => {
      const li = document.createElement("li"), b = document.createElement("button"), s = document.createElement("small");
      b.type = "button"; b.textContent = item.topic; if (run && run.id === item.id) b.className = "on";
      s.textContent = new Date(item.created_at).toLocaleString(); b.appendChild(s);
      b.addEventListener("click", () => { stop(); run = item; seen = []; el.topic.value = item.topic; render(item, true); renderHist(); });
      li.appendChild(b); el.hist.appendChild(li);
    });
  }

  // ---- rendering ----
  function log(text, cls) {
    if (el.term.firstChild && el.term.firstChild.tagName === "SPAN" && !el.term.dataset.live) { el.term.textContent = ""; }
    el.term.dataset.live = "1";
    const d = document.createElement("div"); if (cls) d.className = cls; d.textContent = text;
    el.term.appendChild(d); el.term.scrollTop = el.term.scrollHeight;
  }
  function buildPipe() {
    el.pipe.innerHTML = "";
    STEPS.forEach((name, i) => {
      const d = document.createElement("div"); d.className = "step"; d.id = "s" + i;
      const b = document.createElement("b"); b.textContent = `${i + 1}. ${name}`;
      const s = document.createElement("span"); s.textContent = "Waiting";
      d.append(b, s); el.pipe.appendChild(d);
    });
  }
  const LABEL = { idle: "Waiting", working: "Working...", done: "Done", error: "Failed" };
  function renderTabs() {
    el.tabs.innerHTML = "";
    TABS.forEach(([id, label]) => {
      const b = document.createElement("button"); b.type = "button"; b.role = "tab"; b.textContent = label;
      b.setAttribute("aria-selected", String(id === tab));
      b.addEventListener("click", () => { tab = id; renderTabs(); renderDoc(); });
      el.tabs.appendChild(b);
    });
    const tools = document.createElement("div"); tools.className = "tools";
    [["Copy", copyOut], ["Download .md", download]].forEach(([t, fn]) => {
      const b = document.createElement("button"); b.type = "button"; b.className = "btn btn-ghost btn-sm"; b.textContent = t;
      b.addEventListener("click", fn); tools.appendChild(b);
    });
    el.tabs.appendChild(tools);
  }
  const stepOut = (i) => (run && run.steps[i] && run.steps[i].output) || "";
  function currentMarkdown() {
    if (!run) return "";
    if (tab === "article") return run.article || "";
    if (tab === "research") return stepOut(0);
    if (tab === "outline") return stepOut(1);
    return "";
  }
  function renderDoc() {
    el.doc.innerHTML = "";
    if (tab === "seo") {
      const seo = run && run.seo;
      if (!seo || !seo.title) { el.doc.innerHTML = '<p class="placeholder">SEO details appear when the SEO agent finishes.</p>'; return; }
      const g = document.createElement("div"); g.className = "seo-grid";
      const add = (k, v) => { const d = document.createElement("div"), s = document.createElement("small"), p = document.createElement("div"); s.textContent = k; p.textContent = v; d.append(s, p); g.appendChild(d); return d; };
      add("SEO title", seo.title); add("Meta description", seo.meta_description);
      const k = add("Keywords", ""); seo.keywords.forEach((w) => { const c = document.createElement("span"); c.className = "kw"; c.textContent = w; k.lastChild.appendChild(c); });
      add("Suggested headings", seo.headings.join("  /  "));
      el.doc.appendChild(g); return;
    }
    const text = currentMarkdown();
    el.doc.innerHTML = text ? md(text) : '<p class="placeholder">This tab fills in when its agent finishes.</p>';
  }
  function render(r, fromHistory) {
    if (!el.pipe.children.length) buildPipe();
    let done = 0;
    r.steps.forEach((s, i) => {
      const node = $("#s" + i); node.className = "step " + (s.status === "idle" ? "" : s.status);
      node.lastChild.textContent = LABEL[s.status] || s.status; if (s.status === "done") done++;
      if (!fromHistory && !seen[i] && s.status !== "idle") { seen[i] = s.status; log(`> ${STEPS[i]} started`, "go"); }
      if (!fromHistory && seen[i] === "working" && s.status === "done") { seen[i] = "done"; log(`  ${STEPS[i]} finished`, "ok"); }
    });
    el.bar.style.width = done * 20 + "%";
    if (fromHistory) { el.term.textContent = ""; log("Loaded from history.", "ok"); }
    renderTabs(); renderDoc();
  }

  // ---- run lifecycle: the API streams newline-delimited JSON events ----
  let ctrl = null;
  const NET = "Cannot reach the API. Locally run: uvicorn backend.app.main:app --port 8000";
  function stop() { if (ctrl) ctrl.abort(); ctrl = null; el.run.disabled = false; el.run.textContent = "Run crew"; }
  function fail(msg) { stop(); el.err.textContent = msg; log(msg, "bad"); }
  function handle(ev) {
    if (ev.type === "meta") run.mode = ev.mode;
    else if (ev.type === "start") run.steps[ev.index].status = "working";
    else if (ev.type === "done") { const s = run.steps[ev.index]; s.status = "done"; s.output = ev.output; if (ev.index === 3) run.article = ev.output; }
    else if (ev.type === "seo") run.seo = ev.seo;
    else if (ev.type === "complete") run.status = "completed";
    else if (ev.type === "error") { run.status = "failed"; run.error = ev.message; run.steps.forEach((s) => { if (s.status === "working") s.status = "error"; }); }
    render(run);
  }
  async function startRun(topic) {
    run = { id: Date.now().toString(36), topic, status: "running", mode: "", created_at: new Date().toISOString(),
      steps: STEPS.map((name) => ({ name, status: "idle", output: "" })), article: "", seo: null, error: "" };
    ctrl = new AbortController();
    const res = await fetch(`${API}/api/run`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ topic }), signal: ctrl.signal });
    if (!res.ok) throw new Error(res.status === 422 ? "Please enter a topic of 3 to 200 characters." : `The API returned an error (${res.status}).`);
    const reader = res.body.getReader(), dec = new TextDecoder(); let buf = "";
    for (;;) {
      const { done, value } = await reader.read(); if (done) break;
      buf += dec.decode(value, { stream: true });
      let i; while ((i = buf.indexOf("\n")) >= 0) { const line = buf.slice(0, i).trim(); buf = buf.slice(i + 1); if (line) handle(JSON.parse(line)); }
    }
    if (run.status === "failed") return fail("Crew failed: " + run.error);
    if (run.status !== "completed") return fail("The connection closed before the crew finished. Please run it again.");
    stop(); log("Crew finished. Open the tabs to read the results.", "ok");
    const list = loadHist().filter((h) => h.id !== run.id); list.unshift(run); saveHist(list); renderHist();
    if (run.mode === "demo") log("Demo mode: set GROQ_API_KEY on the server for real articles.");
  }
  el.form.addEventListener("submit", async (e) => {
    e.preventDefault(); stop(); el.err.textContent = "";
    const topic = el.topic.value.trim(); if (topic.length < 3) return;
    el.run.disabled = true; el.run.textContent = "Running..."; seen = []; tab = "article"; buildPipe();
    el.term.textContent = ""; log(`Topic: ${topic}`); el.bar.style.width = "0";
    try { await startRun(topic); }
    catch (err) { if (err.name === "AbortError") return; fail(/^(Please|The API)/.test(err.message) ? err.message : NET); }
  });
  $("#chips").addEventListener("click", (e) => { if (e.target.classList.contains("chip")) { el.topic.value = e.target.textContent; el.topic.focus(); } });
  $("#clear").addEventListener("click", () => { saveHist([]); renderHist(); });
  async function copyOut() {
    const text = tab === "seo" ? JSON.stringify(run && run.seo, null, 2) : currentMarkdown();
    try { await navigator.clipboard.writeText(text || ""); log("Copied to clipboard.", "ok"); } catch { log("Copy is not available in this browser.", "bad"); }
  }
  function download() {
    if (!run || !run.article) { log("Nothing to download yet.", "bad"); return; }
    const seo = run.seo || {};
    const body = `---\ntitle: ${seo.title}\ndescription: ${seo.meta_description}\nkeywords: ${(seo.keywords || []).join(", ")}\n---\n\n${run.article}\n`;
    const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([body], { type: "text/markdown" }));
    a.download = run.topic.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") + ".md"; a.click(); URL.revokeObjectURL(a.href);
  }

  const burger = $("#burger"), menu = $("#menu");
  burger.addEventListener("click", () => { const o = menu.classList.toggle("open"); burger.setAttribute("aria-expanded", String(o)); });
  buildPipe(); renderTabs(); renderHist();
})();
