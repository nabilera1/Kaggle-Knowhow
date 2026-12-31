// 브라우저 안에서 파이썬을 실행하는 일꾼. 화면이 멈추지 않도록 따로 돌아갑니다.
const CDN = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";
let boot;
const say = (text) => postMessage({ type: "status", text });

const HELPER = `
import ast, base64, contextlib, io, os, sys, traceback, warnings
os.environ["MPLBACKEND"] = "Agg"
warnings.filterwarnings("ignore", message=".*non-interactive.*")
_user = {"__name__": "__main__"}
_seen = {}

def _figs(out):
    plt = sys.modules.get("matplotlib.pyplot")
    if not plt: return
    for n in plt.get_fignums():
        b = io.BytesIO()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            plt.figure(n).savefig(b, format="png", dpi=130, bbox_inches="tight", facecolor="white")
        out.append(["img", base64.b64encode(b.getvalue()).decode()])
    plt.close("all")

def _run(src):
    out, buf = [], io.StringIO()
    def flush():
        if buf.getvalue(): out.append(["text", buf.getvalue()[:60000]])
        buf.seek(0); buf.truncate()
    def show(*a, **k):
        flush(); _figs(out)
    err = None
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            if "matplotlib" in src or "matplotlib.pyplot" in sys.modules:
                import matplotlib.pyplot as plt
                plt.show = show
            tree = ast.parse(src, "<내 코드>")
            last = None
            if tree.body and isinstance(tree.body[-1], ast.Expr) and not src.rstrip().endswith(";"):
                last = ast.Expression(tree.body.pop().value)
            exec(compile(tree, "<내 코드>", "exec"), _user)
            if last is not None:
                v = eval(compile(last, "<내 코드>", "eval"), _user)
                flush()
                if v is not None:
                    if hasattr(v, "_repr_html_"):
                        h = v._repr_html_()
                        out.append(["html", h] if h else ["text", repr(v)])
                    else: out.append(["text", repr(v)])
        except BaseException as e:
            line = getattr(e, "lineno", None) if isinstance(e, SyntaxError) else None
            if line is None:
                for f in traceback.extract_tb(e.__traceback__):
                    if f.filename == "<내 코드>": line = f.lineno
            err = [type(e).__name__, str(e), line]
        flush(); _figs(out)
    files = []
    for f in sorted(os.listdir(".")):
        if f.endswith(".csv"):
            k = (os.path.getsize(f), os.path.getmtime(f))
            if _seen.get(f) != k:
                _seen[f] = k; files.append(f)
    return out, err, files
`;

async function start() {
  say("파이썬을 내려받는 중이에요. 처음 한 번만 시간이 걸립니다.");
  const { loadPyodide } = await import(CDN + "pyodide.mjs");
  const py = await loadPyodide({ indexURL: CDN });
  py.runPython(HELPER);
  return py;
}

async function getFile(py, f) {
  if (py.FS.analyzePath(f.path).exists) return;
  say(`${f.path.split("/").pop()} 데이터를 가져오는 중이에요.`);
  for (const url of f.urls) {
    try {
      const r = await fetch(url);
      if (!r.ok) continue;
      put(py, f.path, new Uint8Array(await r.arrayBuffer()));
      return;
    } catch { /* 다음 주소로 */ }
  }
  throw new Error("DATA:" + f.path);
}
function put(py, path, bytes) {
  const dir = path.split("/").slice(0, -1).join("/");
  if (dir) py.FS.mkdirTree(dir);
  py.FS.writeFile(path, bytes);
}

let queue = Promise.resolve();
onmessage = ({ data: m }) => { queue = queue.then(() => handle(m)); };

async function handle(m) {
  try {
    boot ??= start();
    const py = await boot;
    if (m.type === "put") { put(py, m.path, m.bytes); py.globals.set("_p", m.path); py.runPython("_seen[_p] = (os.path.getsize(_p), os.path.getmtime(_p))"); postMessage({ type: "done", id: m.id, out: [], files: [] }); return; }
    for (const f of m.files || []) await getFile(py, f);
    say("필요한 도구를 준비하는 중이에요.");
    try { await py.loadPackagesFromImports(m.code); } catch { /* 문법 오류는 실행할 때 알려 줍니다 */ }
    say("실행하는 중이에요.");
    py.globals.set("_src", m.code);
    const res = py.runPython("_run(_src)");
    const [out, err, names] = res.toJs({ create_proxies: false });
    res.destroy();
    const files = names.map((n) => ({ name: n, bytes: py.FS.readFile(n) }));
    postMessage({ type: "done", id: m.id, out, err, files });
  } catch (e) {
    const s = String(e && e.message || e);
    if (!s.startsWith("DATA:")) boot = undefined;
    postMessage({ type: "done", id: m.id, out: [], files: [], fail: s.startsWith("DATA:") ? "data" : "load", detail: s });
  }
}
