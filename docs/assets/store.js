// 진도와 점수는 이 브라우저에만 저장됩니다. 서버로 보내지 않습니다.
window.Store = (() => {
  const KEY = "kaggle-first-steps-v1";
  let mem = {};
  try { mem = JSON.parse(localStorage.getItem(KEY)) || {}; } catch { mem = {}; }
  mem.lessons ??= {};
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(mem)); } catch { /* 저장이 막힌 브라우저 */ } };
  return {
    data: mem, save,
    lesson(id) { return (mem.lessons[id] ??= { cells: [] }); },
    reset() { for (const k of Object.keys(mem)) delete mem[k]; mem.lessons = {}; save(); },
  };
})();
window.LESSONS = [["l0", "준비", "데이터 분석 첫걸음"], ["la", "A", "타이타닉 생존자 예측"], ["lb", "B", "집값 예측"], ["lc", "C", "손글씨 숫자 인식"]];
window.el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
