"use strict";
const $ = id => document.getElementById(id), root = document.documentElement;
const SLATS = 12, FEW = 6, PAGE = 24; // the search bar waits until there are FEW skins; the shelf grows PAGE at a time
const TOOLS = ["q", "access", "src", "res", "tag", "sort"];
let skins = [], list = [], current = null, turn = 0, shown = PAGE;

const esc = s => String(s).replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const res = s => s.size[0] + "×" + s.size[1];
const kb = n => n >= 1e6 ? (n / 1e6).toFixed(1) + " MB" : Math.round(n / 1e3) + " KB";
// Older catalog indexes identified signed skins only by their official origin.
const access = s => (s.free ?? s.official) === true ? "free" : "pro";
const fresh = s => s.added && Date.now() - Date.parse(s.added) < 45 * 864e5;
const day = s => new Date(s.added).toLocaleDateString("en-GB", {day: "numeric", month: "long", year: "numeric", timeZone: "UTC"});
const origin = s => s.official ? "official" : "community";
// Some descriptions start by repeating the size and the name, which are already on the page.
const about = s => ["×", "x"].map(x => s.size.join(x)).concat(s.name).reduce((t, bit) => t.startsWith(bit + " · ") ? t.slice(bit.length + 3) : t, s.description);

function fill(id, values, label = v => v) {
  values = [...new Set(values)].sort();
  for (const v of values) $(id).add(new Option(label(v), v));
  $(id).hidden = values.length < 2;
}

// The page wears the skin: take the strongest colour of its picture.
function colour(img) {
  const c = document.createElement("canvas"), W = c.width = 48, H = c.height = 27, g = c.getContext("2d"), hues = new Float32Array(24);
  g.drawImage(img, img.naturalWidth * 0.3, 0, img.naturalWidth * 0.4, img.naturalHeight * 0.7, 0, 0, W, H); // the middle: gauges look alike
  const d = g.getImageData(0, 0, W, H).data;
  for (let i = 0; i < d.length; i += 4) {
    const [r, v, b] = [d[i] / 255, d[i + 1] / 255, d[i + 2] / 255], max = Math.max(r, v, b), span = max - Math.min(r, v, b);
    if (span < 0.15) continue;
    const h = max === r ? ((v - b) / span + 6) % 6 : max === v ? (b - r) / span + 2 : (r - v) / span + 4;
    hues[Math.floor(h * 4) % 24] += span * (span / max) ** 6; // vivid beats pale
  }
  const best = hues.indexOf(Math.max(...hues));
  return hues[best] ? `hsl(${best * 15 + 7} 88% 66%)` : "#4cc9f3";
}

async function show(s) {
  if (s === current) return;
  current = s;
  const mine = ++turn, shot = $("shot"), glass = shot.parentNode, before = shot.getAttribute("src"), next = new Image();
  const screens = (s.screens || []).map((c, i) => `<button type="button" data-shot="${esc(c.image)}" aria-pressed="${!i}">${esc(c.label)}</button>`).join("");
  $("screens").innerHTML = screens;
  $("info").innerHTML = `<h2>${esc(s.name)}</h2>
    <p class="by">By ${esc(s.author)}${s.official ? ", official skin" : ""}${s.added ? `. Added ${day(s)}` : ""}</p><p>${esc(about(s))}</p>
    <dl class="specs"><div><dt>Licence</dt><dd>${access(s) === "free" ? "Free, no PRO needed" : "Needs OpenLauncher PRO"}</dd></div>
    <div><dt>Drawn for</dt><dd>${res(s)}</dd></div><div><dt>Version</dt><dd>${esc(s.version)}, ${kb(s.bytes)}, ${esc(s.license)}</dd></div></dl>
    <a class="btn" href="${esc(s.download)}" download>Download ${esc(s.name)}</a>`;
  next.src = s.preview;
  try { await next.decode(); } catch { /* the page still works without the picture */ }
  if (mine !== turn) return;
  glass.style.setProperty("--ratio", s.size.join("/"));
  shot.src = s.preview; shot.alt = `${s.name} on the dash`;
  if (!next.naturalWidth) return;
  root.style.setProperty("--skin", colour(next));
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  $("slats").innerHTML = "<i><b></b><b></b></i>".repeat(SLATS);
  glass.classList.add("turning");
  const moves = [...$("slats").children].map((slat, i) => {
    [before, s.preview].forEach((src, face) => {
      const b = slat.children[face];
      if (src) b.style.backgroundImage = `url("${encodeURI(src)}")`;
      b.style.backgroundPositionX = `${i / (SLATS - 1) * 100}%`;
    });
    return slat.animate([{transform: "perspective(900px) rotateY(0)"}, {transform: "perspective(900px) rotateY(180deg)"}],
      {duration: 620, delay: i * 45, easing: "cubic-bezier(.5,0,.2,1)", fill: "both"}).finished;
  });
  await Promise.allSettled(moves);
  if (mine === turn) glass.classList.remove("turning");
}

function render() {
  const [q, tier, o, r, t, sort] = TOOLS.map(id => $(id).value.trim().toLowerCase());
  list = skins.filter(s =>
    (!tier || access(s) === tier) && (!r || res(s) === r) && (!t || s.tags.includes(t)) && (!o || origin(s) === o) &&
    (!q || [s.name, s.author, s.description, ...s.tags].join(" ").toLowerCase().includes(q)));
  if (sort === "name") list.sort((a, b) => a.name.localeCompare(b.name));
  $("grid").innerHTML = list.slice(0, shown).map(s => `<button type="button" data-id="${esc(s.id)}">
    <img src="${esc(s.preview)}" width="1280" height="720" alt="" loading="lazy"><h3>${esc(s.name)}</h3>
    <span class="meta">By ${esc(s.author)}. <span class="tier">${access(s) === "free" ? "Free" : "Needs PRO"}</span>${fresh(s) ? '<span class="fresh">New</span>' : ""}${s.screens ? `<span class="pages">${s.screens.length} screens</span>` : ""}</span></button>`).join("") +
    (list.length > shown ? "" : `<a class="slot" href="#share"><h3>${list.length ? "Yours could be next" : "Nothing matches"}</h3>${list.length ? "See how to share a skin" : "Try fewer filters, or make it yourself"}</a>`);
  $("more").hidden = list.length <= shown;
  $("count").textContent = list.length + (list.length === 1 ? " skin" : " skins");
}

// The big dash moves into the sheet while a skin is open, and goes back to the newest one afterwards.
const sheet = $("sheet"), linked = () => skins.find(s => s.id === decodeURIComponent(location.hash.slice(1)));
function open(s) {
  const already = sheet.open;
  history[already ? "replaceState" : "pushState"]({sheet: true}, "", "#" + s.id); // Back closes the sheet
  lift(s);
}
function lift(s) {
  if (!sheet.open) { $("slot").append($("fitting")); sheet.showModal(); $("close").focus(); }
  $("prev").disabled = $("next").disabled = list.length < 2;
  show(s);
}
function step(by) {
  if (list.length) open(list[(list.indexOf(current) + by + list.length) % list.length]);
}
sheet.addEventListener("close", () => {
  $("stage").append($("fitting"));
  document.querySelector(`[data-id="${CSS.escape(current.id)}"]`)?.focus({preventScroll: true});
  if (history.state?.sheet) history.back(); else show(linked() || skins[0]);
});
addEventListener("popstate", () => {
  const s = linked();
  if (history.state?.sheet && s) lift(s);
  else if (sheet.open) sheet.close();
  else if (skins.length && (s || !location.hash)) show(s || skins[0]);
});
$("close").addEventListener("click", () => sheet.close());
$("screens").addEventListener("click", e => {
  const b = e.target.closest("[data-shot]");
  if (!b) return;
  turn++; // a skin still turning over must not put its first picture back
  $("shot").parentNode.classList.remove("turning");
  $("shot").src = b.dataset.shot;
  for (const o of b.parentNode.children) o.setAttribute("aria-pressed", o === b);
});
$("prev").addEventListener("click", () => step(-1));
$("next").addEventListener("click", () => step(1));
sheet.addEventListener("keydown", e => { const by = {ArrowLeft: -1, ArrowRight: 1}[e.key]; if (by) step(by); });
$("more").addEventListener("click", () => { const n = shown; shown += PAGE; render(); $("grid").children[n].focus({preventScroll: true}); });
$("tools").addEventListener("input", () => { shown = PAGE; render(); });
$("grid").addEventListener("click", e => { const b = e.target.closest("[data-id]"); if (b) open(skins.find(s => s.id === b.dataset.id)); });

fetch("index.json").then(r => { if (!r.ok) throw r; return r.json(); }).then(d => {
  skins = d.skins.sort((a, b) => (b.added || "").localeCompare(a.added || ""));
  fill("access", skins.map(access), v => v === "free" ? "Free" : "Needs PRO");
  fill("src", skins.map(origin), v => v === "official" ? "Official" : "Community");
  fill("res", skins.map(res));
  fill("tag", skins.flatMap(s => s.tags));
  $("tools").hidden = $("count").hidden = skins.length < FEW;
  render();
  if (skins.length) show(linked() || skins[0]);
  else $("info").innerHTML = "<p>There are no skins here yet.</p>";
}).catch(() => {
  $("tools").hidden = true;
  $("info").innerHTML = '<p>The catalogue could not be loaded. Reload the page, or <a href="https://github.com/drkbcn/OpenLauncher_ZT">open it on GitHub</a>.</p>';
});
