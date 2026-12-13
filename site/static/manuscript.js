// Margin notes and the inspector panel for the manuscript page.
(async function () {
  const base = document.body.dataset.base || ".";
  const [anchors, repro] = await Promise.all([
    fetch(`${base}/data/equation-anchors.json`).then(r => r.ok ? r.json() : []),
    fetch(`${base}/data/examples.json`).then(r => r.ok ? r.json() : []),
  ]);

  const panel = document.querySelector(".inspector");
  const frame = panel.querySelector("iframe");
  const titleEl = panel.querySelector(".title");
  const tabsEl = panel.querySelector(".tabs");
  const roleEl = panel.querySelector(".role");
  const newTab = panel.querySelector("a.newtab");
  let activeButton = null;

  function viewerUrl(impl) {
    const q = new URLSearchParams({ file: impl.file });
    if (impl.line) q.set("line", impl.line);
    if (impl.line_end) q.set("end", impl.line_end);
    return `${base}/code/viewer.html?${q}&embed=1`;
  }

  function open(title, items, button) {
    if (activeButton) activeButton.classList.remove("active");
    activeButton = button; button.classList.add("active");
    titleEl.textContent = title;
    tabsEl.replaceChildren();
    const show = (item, tab) => {
      frame.src = item.url;
      newTab.href = item.url.replace(/[&?]embed=1/, "");
      roleEl.textContent = item.role || "";
      tabsEl.querySelectorAll("button").forEach(b => b.classList.toggle("on", b === tab));
    };
    if (items.length > 1) {
      items.forEach((item, i) => {
        const tab = document.createElement("button");
        tab.textContent = item.tab;
        tab.onclick = () => show(item, tab);
        tabsEl.append(tab);
        if (i === 0) show(item, tab);
      });
    } else {
      show(items[0], null);
    }
    document.body.classList.add("inspecting");
    shiftPage();
  }

  // Slide the text left into free space so the inspector covers as little of it as possible.
  const pageEl = document.querySelector(".page");
  const article = document.querySelector("article");
  function shiftPage() {
    if (!document.body.classList.contains("inspecting")) { pageEl.style.transform = ""; return; }
    pageEl.style.transform = "";
    const rect = article.getBoundingClientRect();
    const panelLeft = window.innerWidth - panel.getBoundingClientRect().width;
    const need = rect.right + 24 - panelLeft;
    const room = rect.left - 16;
    const shift = Math.max(0, Math.min(need, room));
    pageEl.style.transform = shift ? `translateX(${-shift}px)` : "";
  }
  window.addEventListener("resize", shiftPage);

  function close() {
    document.body.classList.remove("inspecting");
    pageEl.style.transform = "";
    if (activeButton) activeButton.classList.remove("active");
    activeButton = null;
  }
  panel.querySelector("button.close").onclick = close;
  document.addEventListener("keydown", e => { if (e.key === "Escape") close(); });

  function note(host, kind, glyph, what, where, onClick) {
    host.classList.add("mnote-host");
    const aside = document.createElement("aside");
    aside.className = `mnote ${kind}`;
    const b = document.createElement("button");
    b.className = "inspect";
    b.innerHTML = `<span class="glyph">${glyph}</span><span><span class="what"></span><span class="where"></span></span>`;
    b.querySelector(".what").textContent = what;
    b.querySelector(".where").textContent = where;
    b.onclick = () => onClick(b);
    aside.append(b);
    host.prepend(aside);
  }

  // Equations with a C++ implementation.
  for (const eq of anchors) {
    const impls = (eq.implementations || []).filter(i => i.line);
    if (!impls.length) continue;
    const block = document.getElementById(eq.label);
    if (!block) continue;
    const objs = [...new Set(impls.map(i => i.object))];
    const first = impls[0];
    note(block, "code", "C++", objs.join(", "), `${first.file.split("/").pop()}:${first.line}`, btn =>
      open(`Eq. ${eq.number || ""} — ${objs.join(", ")}`,
        impls.map(i => ({
          tab: `${i.object}${i.method ? "::" + i.method : ""}`,
          url: viewerUrl(i),
          role: i.role,
        })), btn));
  }

  // Figures and tables produced by a reproducible example.
  for (const ex of repro) {
    for (const label of ex.labels || []) {
      const marker = document.getElementById(label);
      if (!marker) continue;
      const host = marker.closest(".figure, .table, div.float") || marker.parentElement;
      const url = `${base}/reproduce/${ex.id}.html?embed=1`;
      note(host, "repro", ex.status === "complete" ? "RUN" : "RUN…",
        `Reproduce: ${ex.title}`, `${(ex.files || []).length} files · ${ex.status}`,
        btn => open(`Reproduce — ${ex.title}`, [{ tab: "instructions", url, role: "" }], btn));
    }
  }

  // Deep link: ?inspect=<label> opens that label's margin note.
  const want = new URLSearchParams(location.search).get("inspect");
  if (want) {
    const host = document.getElementById(want);
    const btn = host && (host.querySelector(".mnote button") ||
      host.closest(".mnote-host")?.querySelector(".mnote button"));
    if (btn) { if (!new URLSearchParams(location.search).get("noscroll")) host.scrollIntoView({ block: "center" }); btn.click(); }
  }

  // Equation reference links: scroll and flash the target block.
  document.addEventListener("click", e => {
    const a = e.target.closest("a.eqref");
    if (!a) return;
    const target = document.getElementById(decodeURIComponent(a.hash.slice(1)));
    if (!target) return;
    e.preventDefault();
    target.scrollIntoView({ behavior: "smooth", block: "center" });
    target.classList.remove("target-flash"); void target.offsetWidth; target.classList.add("target-flash");
    history.replaceState(null, "", a.hash);
  });
})();
