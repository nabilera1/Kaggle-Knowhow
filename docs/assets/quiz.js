(() => {
  const box = document.getElementById("quiz"); if (!box) return;
  const Q = JSON.parse(document.getElementById("quiz-data").textContent), id = document.body.dataset.lesson, L = Store.lesson(id);
  const norm = (s) => s.toLowerCase().replace(/[−–]/g, "-").replace(/[\s'"`‘’“”]/g, "").replace(/(입니다|이에요|예요|이다)?[.!?]*$/, "");
  const fresh = () => ({ s: Array(10).fill(""), graded: false, e: Array(5).fill(""), open: Array(5).fill(false), r: Q.essay.map((q) => q.rubric.map(() => false)) });
  let d = L.draft && L.draft.r ? L.draft : (L.draft = fresh());
  const right = (i) => { const a = norm(d.s[i]); return a !== "" && Q.short[i].accept.some((x) => norm(x) === a); };
  const sPts = () => d.graded ? Q.short.filter((_, i) => right(i)).length * 5 : 0;
  const ePts = () => Q.essay.reduce((t, q, i) => t + (d.open[i] ? q.rubric.reduce((a, [, p], j) => a + (d.r[i][j] ? p : 0), 0) : 0), 0);
  function record() {
    const s = sPts(), e = ePts(), total = s + e;
    if (d.graded) {
      if (!d.counted) { d.counted = true; L.tries = (L.tries || 0) + 1; }
      L.last = total;
      if (!L.best || total >= L.best.total) L.best = { total, short: s, essay: e, date: new Date().toLocaleDateString("sv") };
    }
    Store.save(); score();
  }
  const board = el("div", { className: "board" }); board.setAttribute("aria-live", "polite");
  function score() {
    const s = sPts(), e = ePts();
    board.replaceChildren(
      el("div", { className: "big" }, el("b", { textContent: s + e }), " / 100점"),
      el("dl", {}, el("dt", { textContent: "단답형" }), el("dd", { textContent: d.graded ? `${s} / 50` : "채점 전" }), el("dt", { textContent: "서술형" }), el("dd", { textContent: `${e} / 50` }), el("dt", { textContent: "최고 점수" }), el("dd", { textContent: L.best ? L.best.total + "점" : "아직 없음" })),
      Object.assign(el("button", { type: "button", textContent: "처음부터 다시 풀기" }), { onclick: () => { if (confirm("쓴 답을 모두 지우고 다시 풀까요? 최고 점수는 남아 있어요.")) { d = L.draft = fresh(); Store.save(); draw(); box.scrollIntoView(); } } }),
      el("a", { href: document.body.dataset.root + "scores/", textContent: "내 성적 보기" }));
  }
  function draw() {
    box.innerHTML = "";
    const f = el("form", { className: "short" }); f.append(el("h3", { textContent: "단답형 10문제" }), el("p", { textContent: "한 문제에 5점이에요. 띄어쓰기와 대소문자는 달라도 괜찮습니다." }));
    const ol = el("ol");
    Q.short.forEach((q, i) => {
      const li = el("li"), n = `short${i+1}`; li.append(el("label", { htmlFor: n, textContent: q.q }));
      const inp = el("input", { id: n, value: d.s[i], disabled: d.graded, autocomplete: "off" }); inp.oninput = () => { d.s[i] = inp.value; Store.save(); };
      li.append(inp);
      if (d.graded) { const ok = right(i); li.className = ok ? "ok" : "no"; li.append(el("p", { className: "fb" }, el("b", { textContent: ok ? "맞았어요. " : `정답: ${q.show}. ` }), q.why)); }
      ol.append(li);
    });
    f.append(ol);
    if (!d.graded) f.append(el("button", { className: "btn", textContent: "단답형 채점하기" }));
    f.onsubmit = (ev) => { ev.preventDefault(); const n = d.s.filter((x) => !x.trim()).length; if (n && !confirm(`아직 ${n}문제가 비어 있어요. 그대로 채점할까요?`)) return; d.graded = true; record(); draw(); };
    const g = el("div", { className: "essay" }); g.append(el("h3", { textContent: "서술형 5문제" }), el("p", { textContent: "한 문제에 10점이에요. 먼저 자기 말로 쓴 다음, 모범 답안과 비교하며 채점 기준에 맞는 항목을 스스로 표시하세요." }));
    const eo = el("ol");
    Q.essay.forEach((q, i) => {
      const li = el("li"), n = `essay${i+1}`; li.append(el("label", { htmlFor: n, textContent: q.q }));
      const ta = el("textarea", { id: n, value: d.e[i], rows: 4, readOnly: d.open[i] }), msg = el("p", { className: "fb" }); msg.setAttribute("role", "status");
      ta.oninput = () => { d.e[i] = ta.value; Store.save(); }; li.append(ta);
      if (!d.open[i]) {
        const b = el("button", { type: "button", textContent: "모범 답안 보고 채점하기" });
        b.onclick = () => { if (d.e[i].trim().length < 20) { msg.textContent = "먼저 두 문장쯤 직접 써 보세요. 그래야 무엇을 모르는지 알 수 있어요."; ta.focus(); return; } d.open[i] = true; record(); li.replaceWith(item(q, i)); };
        li.append(b, msg);
      } else li.append(...opened(q, i));
      eo.append(li);
      function item(q2, k) { const l2 = el("li"); l2.append(el("label", { htmlFor: n, textContent: q2.q }), el("textarea", { id: n, value: d.e[k], rows: 4, readOnly: true }), ...opened(q2, k)); return l2; }
    });
    g.append(eo); score(); box.append(f, g, board);
  }
  function opened(q, i) {
    const fs = el("fieldset"); const lg = el("legend"), up = () => lg.textContent = `내 답에 들어 있는 것을 표시하세요 (${q.rubric.reduce((a, [, p], j) => a + (d.r[i][j] ? p : 0), 0)} / 10점)`; up(); fs.append(lg);
    q.rubric.forEach(([t, p], j) => { const c = el("input", { type: "checkbox", checked: d.r[i][j] }); c.onchange = () => { d.r[i][j] = c.checked; up(); record(); }; fs.append(el("label", {}, c, ` ${t} (${p}점)`)); });
    return [el("div", { className: "model" }, el("b", { textContent: "모범 답안" }), el("p", { textContent: q.model })), fs];
  }
  draw();
})();
