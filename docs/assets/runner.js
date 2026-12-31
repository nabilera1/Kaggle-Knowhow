(() => {
  const root = document.body.dataset.root, lesson = document.body.dataset.lesson;
  const RAW = "https://raw.githubusercontent.com/", JS = "https://cdn.jsdelivr.net/gh/";
  const DATA = {
    penguins: [["data/penguins.csv", [new URL(root + "data/penguins.csv", location.href).href, RAW + "mwaskom/seaborn-data/master/penguins.csv"]]],
    titanic: [["data/titanic/train.csv", [RAW + "datasciencedojo/datasets/master/titanic.csv", JS + "datasciencedojo/datasets@master/titanic.csv"]],
              ["data/titanic/test.csv", [RAW + "agconti/kaggle-titanic/master/data/test.csv", JS + "agconti/kaggle-titanic@master/data/test.csv"]]],
    "house-prices": ["train", "test"].map((n) => [`data/house-prices/${n}.csv`, [
      `${RAW}djeada/kaggle-house-prices/master/data/${n}.csv`, `${RAW}maydaythecoder/HousePricePredictionModel/main/house-prices-advanced-regression-techniques/${n}.csv`, `${JS}djeada/kaggle-house-prices@master/data/${n}.csv`]]),
  };
  const HINT = {
    NameError: "아직 만들지 않은 이름을 썼어요. 철자가 맞는지, 앞 칸을 먼저 실행했는지 확인하세요.",
    SyntaxError: "문법이 맞지 않아요. 괄호나 따옴표를 닫았는지, 콜론(:)을 빠뜨리지 않았는지 보세요.",
    IndentationError: "들여쓰기가 맞지 않아요. 같은 묶음은 빈칸 수가 같아야 합니다.",
    KeyError: "그런 이름의 열이나 키가 없어요. 대소문자까지 똑같은지 확인하세요.",
    TypeError: "종류가 맞지 않는 값끼리 계산했거나, 함수에 넣은 값이 맞지 않아요.",
    ValueError: "값의 모양이나 내용이 맞지 않아요. 빈칸(NaN)이나 글자가 섞였는지 확인하세요.",
    IndexError: "없는 순서의 값을 꺼내려고 했어요. 파이썬은 0부터 센다는 점을 기억하세요.",
    AttributeError: "그 대상에는 없는 기능이에요. 철자를 확인하세요.",
    ZeroDivisionError: "0으로 나눌 수는 없어요.",
    ModuleNotFoundError: "이 브라우저 실습에서는 쓸 수 없는 도구예요. 캐글 노트북에서 실행해 보세요.",
    FileNotFoundError: "파일을 찾지 못했어요. 폴더와 파일 이름을 확인하세요.",
  };
  const KW = new Set("False None True and as assert break class continue def del elif else except finally for from global if import in is lambda not or pass raise return try while with yield".split(" "));
  const BI = new Set("print len range max min sum round abs sorted list dict set tuple str int float zip enumerate open type map".split(" "));
  const esc = (s) => s.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[c]);
  const RE = /(#[^\n]*)|([fr]?"""[\s\S]*?(?:"""|$)|[fr]?"(?:\\.|[^"\\\n])*"?|[fr]?'(?:\\.|[^'\\\n])*'?)|(\b\d+(?:\.\d+)?\b)|([A-Za-z_\u3131-\uD79D][\w\u3131-\uD79D]*)|([\s\S])/g;
  const paint = (s) => s.replace(RE, (m, c, st, n, w) => c ? `<span class="c1">${esc(c)}</span>` : st ? `<span class="s2">${esc(st)}</span>` : n ? `<span class="mi">${n}</span>` : w ? (KW.has(w) ? `<span class="k">${w}</span>` : BI.has(w) ? `<span class="nb">${w}</span>` : w) : esc(m));

  let worker, seq = 0; const waiting = new Map(); let onStatus = () => {};
  function getWorker() {
    if (worker) return worker;
    worker = new Worker(new URL(root + "assets/py-worker.mjs", location.href), { type: "module" });
    worker.onmessage = ({ data: m }) => {
      if (m.type === "status") return onStatus(m.text);
      waiting.get(m.id)?.(m); waiting.delete(m.id);
    };
    worker.onerror = () => { for (const f of waiting.values()) f({ out: [], files: [], fail: "load" }); waiting.clear(); worker = null; };
    return worker;
  }
  const call = (msg) => new Promise((ok) => { const id = ++seq; waiting.set(id, ok); getWorker().postMessage({ ...msg, id }); });
  const cells = [], chain = []; let busy = false, uploads = [];
  function restart() {
    worker?.terminate(); worker = null;
    for (const f of waiting.values()) f({ out: [], files: [], fail: "stop" });
    waiting.clear(); cells.forEach((c) => c.done = false);
  }
  const filesFor = () => (document.body.dataset.data || "").split(" ").filter(Boolean).flatMap((k) => DATA[k]).map(([path, urls]) => ({ path, urls }));

  function show(cell, m) {
    const o = cell.out; o.hidden = false; o.innerHTML = ""; o.classList.add("mine");
    const label = el("span", { className: "outl", textContent: m.fail === "stop" ? "멈췄어요" : m.err || m.fail ? "오류가 났어요" : "내 실행 결과" }); o.append(label);
    for (const [k, v] of m.out) {
      if (k === "text") o.append(el("pre", { textContent: v }));
      else if (k === "img") o.append(el("img", { src: "data:image/png;base64," + v, alt: cell.alt || "내가 그린 그래프" }));
      else { const d = el("div", { className: "scroll" }); d.innerHTML = v; d.querySelectorAll("script,style").forEach((x) => x.remove()); o.append(d); }
    }
    if (m.err) {
      const [name, text, line] = m.err;
      o.append(el("pre", { className: "err", textContent: (line ? line + "번째 줄, " : "") + name + ": " + text }));
      o.append(el("p", { className: "hint", textContent: HINT[name] || "오류 문장을 천천히 읽어 보세요. 그대로 검색해도 도움이 됩니다." }));
    }
    if (m.fail) o.append(el("p", { className: "hint", textContent: {
      stop: "실행을 멈췄어요. 다음에 실행하면 앞 칸부터 다시 준비합니다.",
      data: "데이터를 가져오지 못했어요. 인터넷 연결을 확인하세요. 학교망에서 막혔다면 실습장에서 CSV 파일을 직접 넣을 수 있어요.",
      load: "파이썬을 불러오지 못했어요. 인터넷 연결을 확인하고 다시 눌러 주세요. 학교망이 cdn.jsdelivr.net을 막고 있을 수도 있습니다.",
    }[m.fail] }));
    if (!m.out.length && !m.err && !m.fail) o.append(el("p", { className: "hint", textContent: "잘 실행됐어요. 화면에 보여 줄 결과가 없는 코드입니다." }));
    for (const f of m.files || []) {
      const a = el("a", { className: "dl", textContent: f.name + " 내려받기", download: f.name, href: URL.createObjectURL(new Blob([f.bytes], { type: "text/csv" })) });
      o.append(a);
    }
  }
  async function exec(cell) {
    cell.root.classList.add("running"); cell.status.textContent = "준비하는 중이에요.";
    onStatus = (t) => cell.status.textContent = t;
    const m = await call({ type: "run", code: cell.get(), files: filesFor() });
    cell.root.classList.remove("running"); cell.status.textContent = "";
    show(cell, m);
    cell.done = !m.err && !m.fail;
    if (cell.done && lesson && cell.i !== undefined) {
      const L = Store.lesson(lesson); if (!L.cells.includes(cell.i)) L.cells.push(cell.i); L.total = chain.length; Store.save(); bar();
    }
    return cell.done;
  }
  async function run(cell) {
    if (busy) return;
    if (location.protocol === "file:") return show(cell, { out: [], err: ["안내", "파일을 바로 열면 실습이 되지 않아요. GitHub Pages 주소로 열어 주세요.", null], files: [] });
    busy = true; document.body.classList.add("busy");
    const before = chain.slice(0, cell.i ?? cell.after ?? 0).filter((c) => !c.done);
    let ok = true;
    for (const c of before) { if (!(await exec(c))) { ok = false; c.root.scrollIntoView({ block: "center" }); break; } }
    if (ok) await exec(cell);
    busy = false; document.body.classList.remove("busy");
  }
  function bar() {
    const p = document.getElementById("prog"); if (!p) return;
    const n = Store.lesson(lesson).cells.length; p.querySelector("progress").value = n; p.querySelector("progress").max = chain.length;
    p.querySelector("span").textContent = `실습 ${chain.length}칸 중 ${Math.min(n, chain.length)}칸 완료`;
  }
  document.querySelectorAll(".cell").forEach((rootEl) => {
    const pre = rootEl.querySelector("pre"), code = pre.querySelector("code"), first = code.textContent.replace(/\n$/, ""), kind = rootEl.dataset.k;
    const tools = el("div", { className: "tools" }), btn = (t, f, c = "") => { const b = el("button", { type: "button", textContent: t, className: c }); b.onclick = () => f(b); tools.append(b); return b; };
    rootEl.prepend(tools);
    const copy = (get) => async (b) => { try { await navigator.clipboard.writeText(get()); b.textContent = "복사했어요"; } catch { b.textContent = "직접 선택해 주세요"; } setTimeout(() => b.textContent = "복사", 1500); };
    if (kind === "norun") { btn("복사", copy(() => first)); return; }
    const ta = el("textarea", { value: first, spellcheck: false, autocapitalize: "off", autocomplete: "off" }); ta.setAttribute("aria-label", "파이썬 코드 편집. Shift와 Enter를 함께 누르면 실행됩니다.");
    pre.append(ta);
    const cell = { root: rootEl, first, get: () => ta.value, done: false, alt: rootEl.dataset.alt };
    const sync = () => { code.innerHTML = paint(ta.value) + "\n"; back.hidden = ta.value === first; };
    btn("실행", () => run(cell), "go"); btn("멈추기", restart, "stop"); btn("복사", copy(cell.get));
    const back = btn("처음 코드로", () => { ta.value = first; sync(); cell.done = false; }); back.hidden = true;
    cell.set = (v) => { ta.value = v; sync(); };
    cell.status = el("span", { className: "status" }); cell.status.setAttribute("role", "status"); tools.append(cell.status);
    ta.addEventListener("input", () => { sync(); cell.done = false; });
    let free = false;
    const ins = (t) => { ta.setRangeText(t, ta.selectionStart, ta.selectionEnd, "end"); ta.dispatchEvent(new Event("input", { bubbles: true })); };
    ta.addEventListener("keydown", (e) => {
      if (e.key === "Escape") { free = true; return; }
      if (e.key === "Tab" && !e.shiftKey && !free) { e.preventDefault(); ins("    "); }
      else if (e.key === "Enter" && (e.shiftKey || e.ctrlKey || e.metaKey)) { e.preventDefault(); run(cell); }
      else if (e.key === "Enter" && !e.isComposing) {
        const line = ta.value.slice(0, ta.selectionStart).split("\n").pop(), pad = line.match(/^ */)[0] + (/:\s*(#.*)?$/.test(line) ? "    " : "");
        if (pad) { e.preventDefault(); ins("\n" + pad); }
      }
      if (e.key !== "Tab") free = false;
    });
    let out = rootEl.nextElementSibling;
    if (!out || !out.classList.contains("out")) { out = el("div", { className: "out", hidden: true }); rootEl.after(out); }
    cell.out = out; cells.push(cell);
    if (kind === "try" || kind === "free") cell.after = chain.length; else { cell.i = chain.length; chain.push(cell); }
    sync(); rootEl.cell = cell;
  });
  if (lesson) { Store.lesson(lesson).total = chain.length; bar(); }
  window.Runner = { cells, put: (path, bytes) => call({ type: "put", path, bytes }), DATA };
})();
