// Ohne Skript bleibt alles lesbar: Stufe und Sprache sind einfache Links. Dazu kommen hier hell und dunkel, Suche, Hervorheben im Inhaltsverzeichnis und derselbe Abschnitt beim Wechsel der Sprache.
// Merkt sich nur hell oder dunkel und die Sprache, im Browser des Lesers, mit denselben Namen wie das Berichte-Repo.
"use strict";
(() => {
const memory = {get: k => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch { /* dann eben nicht */ } }};
const fold = s => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/ł/g, "l").replace(/ß/g, "ss");

// [{level, head, mark, text, at}] beste zuerst: alle Wörter müssen vorkommen, die Überschrift zählt mehr, dann die offene Stufe
function find(parts, typed, level) {
  const words = fold(typed).split(/\s+/).filter(Boolean);
  if (!words.length || words.join("").length < 2) return [];
  const out = [];
  parts.forEach(([lv, head, mark, text], n) => {
    const h = fold(head), t = fold(text);
    if (!words.every(w => h.includes(w) || t.includes(w))) return;
    out.push({level: lv, head, mark, text, at: Math.max(0, t.indexOf(words.find(w => t.includes(w)) || "")), n, score: words.filter(w => h.includes(w)).length * 2 + (lv === level ? 1 : 0)});
  });
  return out.sort((a, b) => b.score - a.score || a.n - b.n);
}
if (typeof module !== "undefined") { module.exports = {find, fold}; return; }

const root = document.documentElement, wish = matchMedia("(prefers-color-scheme:dark)"), kept = memory.get("theme");
if (kept === "dark" || kept === "light") root.dataset.theme = kept;
const dark = () => root.dataset.theme ? root.dataset.theme === "dark" : wish.matches;

addEventListener("DOMContentLoaded", () => {
  const body = document.body, id = x => document.getElementById(x);
  if (body.dataset.languages) {                                   // Startseite: weiter in der gewählten Sprache oder der des Browsers
    const known = body.dataset.languages.split(" "), pick = x => known.includes(x) ? x : "";
    const lang = pick(memory.get("lang")) || (navigator.languages || [navigator.language]).map(x => pick(String(x).slice(0, 2).toLowerCase())).find(Boolean) || "en";
    location.replace(lang + "/anfaenger.html");
    return;
  }
  const theme = id("theme"), look = () => { theme.textContent = dark() ? "☀ " + body.dataset.light : "☾ " + body.dataset.dark; };
  theme.addEventListener("click", () => { root.dataset.theme = dark() ? "light" : "dark"; memory.set("theme", root.dataset.theme); look(); });
  wish.addEventListener("change", look);
  theme.hidden = false;
  look();

  // Sprache: derselbe Abschnitt. Die Überschriften stehen in jeder Sprache in derselben Reihenfolge, darum genügt die Nummer
  const heads = JSON.parse(body.dataset.heads);
  // Wo liest man gerade? Nach einem Klick auf einen Verweis gilt genau dieser Abschnitt, bis man selbst weiterrollt: Am Ende der Seite kommt eine Überschrift nie bis nach oben, und oft stehen zwei dicht beieinander
  let chosen = 0, moved = false;
  const here = () => {
    if (chosen) return chosen;
    if (scrollY > 0 && scrollY + innerHeight >= root.scrollHeight - 2) return heads.length - 1;
    let n = 0;
    heads.forEach((h, i) => { const e = i && id(h); if (e && e.getBoundingClientRect().top < 60) n = i; });
    return n;
  };
  const choose = hash => { let mark = ""; try { mark = decodeURIComponent(hash.slice(1)); } catch { /* keine Sprungmarke von hier */ } chosen = Math.max(0, heads.indexOf(mark)); moved = false; };
  const menu = id("lang");
  menu.addEventListener("click", e => { const a = e.target.closest("a"); if (!a) return; memory.set("lang", a.lang); const n = here(); if (n) a.hash = "nr-" + n; });
  document.addEventListener("click", e => { if (!menu.contains(e.target)) menu.open = false; });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && menu.open) { menu.open = false; menu.querySelector("summary").focus(); } });
  const nr = /^#nr-(\d+)$/.exec(location.hash);
  if (nr && heads[+nr[1]]) location.replace("#" + encodeURIComponent(heads[+nr[1]]));

  // Inhaltsverzeichnis: auf dem Handy zu, sonst offen, und der Abschnitt, den man liest, ist hervorgehoben
  const toc = id("toc"), small = matchMedia("(max-width:900px)");
  const fit = () => { toc.open = !small.matches; };
  small.addEventListener("change", fit);
  fit();
  const links = new Map([...toc.querySelectorAll("#toc>ul a")].map(a => [decodeURIComponent(a.hash.slice(1)), a]));
  let job = 0;
  const mark = () => {
    job = 0;
    const a = links.get(heads[here()]);
    for (const x of toc.querySelectorAll(".on")) x.classList.remove("on");
    if (!a) return;
    a.classList.add("on");
    const chapter = a.closest("#toc>ul>li");
    chapter.classList.add("on");
    if (!small.matches) { const box = toc.closest("aside"), r = a.getBoundingClientRect(), b = box.getBoundingClientRect(); if (r.top < b.top + 60 || r.bottom > b.bottom - 20) box.scrollTop += r.top - b.top - b.height / 3; }
  };
  // Von Hand gerollt: Rad, Finger, Tasten oder Bildlaufleiste. Erst wenn sich die Seite danach wirklich bewegt, gilt wieder die Stelle, an der man ist
  for (const kind of ["wheel", "touchmove"]) addEventListener(kind, () => { moved = true; }, {passive: true});
  addEventListener("keydown", e => { if (["ArrowUp", "ArrowDown", "PageUp", "PageDown", "Home", "End", " "].includes(e.key) && !e.target.closest("input,button,summary")) moved = true; });
  addEventListener("mousedown", e => { if (e.button === 1 || e.clientX >= root.clientWidth) moved = true; });
  addEventListener("scroll", () => { if (moved) chosen = 0; job = job || setTimeout(mark, 60); }, {passive: true});
  let handled = location.hash;                                     // das Ereignis zu einem Klick kommt später, vielleicht rollt man da schon wieder
  addEventListener("hashchange", () => { if (location.hash === handled) return; handled = location.hash; choose(handled); mark(); });
  document.addEventListener("click", e => { const a = e.target.closest && e.target.closest("a"); if (a && a.hash && a.pathname === location.pathname && !menu.contains(a)) { handled = a.hash; choose(a.hash); mark(); } });
  toc.addEventListener("click", e => { if (e.target.closest("a") && small.matches) toc.open = false; });
  choose(location.hash);
  mark();

  // Nach oben: erst, wenn man weit unten ist
  const up = document.querySelector(".up"), far = () => { up.hidden = scrollY < innerHeight * 1.5; };
  up.addEventListener("click", e => { e.preventDefault(); moved = true; chosen = 0; history.replaceState(null, "", location.pathname + location.search); handled = ""; scrollTo({top: 0, behavior: matchMedia("(prefers-reduced-motion:reduce)").matches ? "auto" : "smooth"}); document.querySelector(".top .home").focus({preventScroll: true}); });
  addEventListener("scroll", far, {passive: true});
  far();

  // Suche in allen drei Stufen dieser Sprache
  addEventListener("load", () => {
    if (!window.GUIDE) return;
    const box = id("find"), hits = id("hits");
    id("search").hidden = false;
    const show = () => {
      const typed = box.value.trim(), found = find(GUIDE.parts, typed, body.dataset.level).slice(0, 30);
      hits.replaceChildren();
      if (typed.length < 2) return;
      if (!found.length) { const p = document.createElement("p"); p.textContent = body.dataset.none; hits.append(p); return; }
      for (const f of found) {
        const a = document.createElement("a"), level = document.createElement("small"), head = document.createElement("b"), said = document.createElement("span"), from = Math.max(0, f.at - 40);
        a.href = f.level + ".html" + (f.mark ? "#" + encodeURIComponent(f.mark) : "");
        level.textContent = GUIDE.levels[f.level];
        head.textContent = f.head;
        said.textContent = (from ? "… " : "") + f.text.slice(from, from + 130) + (f.text.length > from + 130 ? " …" : "");
        a.append(level, head, said);
        hits.append(a);
      }
    };
    box.addEventListener("input", show);
    hits.addEventListener("click", e => { if (e.target.closest("a")) { box.value = ""; hits.replaceChildren(); } });
    box.addEventListener("keydown", e => { if (e.key === "Escape") { box.value = ""; show(); } if (e.key === "Enter") { const a = hits.querySelector("a"); if (a) a.click(); } });
    if (box.value) show();
  });
});
})();
