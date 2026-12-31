(() => {
  const $ = (i) => document.getElementById(i), D = Store.data;
  $("name").value = D.name || ""; $("klass").value = D.klass || "";
  $("name").oninput = () => { D.name = $("name").value; Store.save(); }; $("klass").oninput = () => { D.klass = $("klass").value; Store.save(); };
  const pct = (n) => { const m = el("div", { className: "meter" }); m.append(el("i")); m.firstChild.style.width = n + "%"; return m; };
  const done = LESSONS.map(([id]) => D.lessons[id]?.best?.total).filter((x) => x !== undefined);
  $("avg").textContent = done.length ? `${LESSONS.length}편 중 ${done.length}편을 풀었고, 평균은 ${Math.round(done.reduce((a, b) => a + b, 0) / done.length)}점이에요.` : "아직 푼 퀴즈가 없어요. 수업을 하나 골라 마지막의 퀴즈를 풀어 보세요.";
  const tb = $("mine").tBodies[0];
  for (const [id, no, title] of LESSONS) {
    const l = D.lessons[id] || { cells: [] }, b = l.best;
    const td = el("td", { className: "bar" }); if (b) td.append(pct(b.total));
    tb.append(el("tr", {}, el("th", { scope: "row", textContent: `${no}편 ${title}`.replace("준비편 ", "준비편 ") }), td, el("td", { textContent: b ? b.total + "점" : "아직" }), el("td", { textContent: b ? b.short : "" }), el("td", { textContent: b ? b.essay : "" }), el("td", { textContent: l.tries ? l.tries + "번" : "" }), el("td", { textContent: l.total ? `${Math.min(l.cells.length, l.total)}/${l.total}` : "" })));
  }
  const save = (name, text, type) => { const a = el("a", { download: name, href: URL.createObjectURL(new Blob([text], { type })) }); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); };
  $("export").onclick = () => {
    if (!D.name?.trim()) { $("msg").textContent = "이름을 먼저 적어 주세요."; $("name").focus(); return; }
    const o = { kind: "kaggle-first-steps-score", name: D.name.trim(), klass: (D.klass || "").trim(), saved: new Date().toISOString(), lessons: {} };
    for (const [id] of LESSONS) { const l = D.lessons[id]; if (l) o.lessons[id] = { best: l.best || null, tries: l.tries || 0, cells: l.cells.length, total: l.total || 0 }; }
    save(`점수_${o.klass}_${o.name}.json`.replace(/[^\p{L}\p{N}_.-]/gu, ""), JSON.stringify(o, null, 1), "application/json"); $("msg").textContent = "점수 파일을 저장했어요. 선생님께 내세요.";
  };
  $("wipe").onclick = () => { if (confirm("이 브라우저에 저장된 진도와 점수를 모두 지울까요? 되돌릴 수 없어요.")) { Store.reset(); location.reload(); } };
  let rows = [];
  const num = (x, hi) => Math.max(0, Math.min(hi, Number(x) || 0));
  $("files").onchange = async (e) => {
    let bad = 0;
    for (const f of e.target.files) {
      try {
        const o = JSON.parse(await f.text()); if (o.kind !== "kaggle-first-steps-score") throw 0;
        const r = { name: String(o.name).slice(0, 40), klass: String(o.klass || "").slice(0, 20), s: LESSONS.map(([id]) => o.lessons?.[id]?.best ? num(o.lessons[id].best.total, 100) : null) };
        rows = rows.filter((x) => x.name !== r.name || x.klass !== r.klass); rows.push(r);
      } catch { bad++; }
    }
    e.target.value = ""; draw(bad);
  };
  const mean = (a) => { a = a.filter((x) => x !== null); return a.length ? Math.round(a.reduce((p, q) => p + q, 0) / a.length * 10) / 10 : null; };
  function draw(bad = 0) {
    rows.sort((a, b) => a.klass.localeCompare(b.klass, "ko", { numeric: true }) || a.name.localeCompare(b.name, "ko"));
    $("tmsg").textContent = `학생 ${rows.length}명의 점수를 모았어요.` + (bad ? ` 점수 파일이 아닌 ${bad}개는 건너뛰었습니다.` : "");
    $("class").hidden = $("tbtn").hidden = !rows.length;
    const b = $("class").tBodies[0]; b.replaceChildren(); const c = (x) => el("td", { textContent: x === null ? "" : x });
    for (const r of rows) b.append(el("tr", {}, el("td", { textContent: r.klass }), el("th", { scope: "row", textContent: r.name }), ...r.s.map(c), c(mean(r.s))));
    const m = LESSONS.map((_, i) => mean(rows.map((r) => r.s[i])));
    b.append(el("tr", { className: "sum" }, el("td"), el("th", { scope: "row", textContent: "평균" }), ...m.map(c), c(mean(rows.map((r) => mean(r.s))))));
  }
  $("csv").onclick = () => {
    const q = (x) => { x = x === null ? "" : String(x); if (/^[=+\-@\t]/.test(x)) x = "'" + x; return '"' + x.replaceAll('"', '""') + '"'; };
    save("학급점수.csv", "\ufeff" + [["반", "이름", ...LESSONS.map((l) => l[1]), "평균"], ...rows.map((r) => [r.klass, r.name, ...r.s, mean(r.s)])].map((r) => r.map(q).join(",")).join("\r\n"), "text/csv");
  };
  $("clear").onclick = () => { rows = []; draw(); $("tmsg").textContent = ""; };
})();
