"use strict";
const $ = id => document.getElementById(id);
let skins = [];

const esc = s => String(s).replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const res = s => s.size[0] + "×" + s.size[1];
const kb = n => n >= 1e6 ? (n / 1e6).toFixed(1) + " MB" : Math.round(n / 1e3) + " KB";

function fill(sel, values) {
  for (const v of values) sel.add(new Option(v, v));
}

// Older catalog indexes identified signed skins only by their official origin.
const access = s => (s.free ?? s.official) === true ? "free" : "pro";

function card(s) {
  const tier = access(s);
  return `<article class="card">
    <img src="${esc(s.preview)}" alt="Preview of ${esc(s.name)}" loading="lazy">
    <div class="body">
      <div class="top"><h2 class="name">${esc(s.name)}</h2>
        <span class="access ${tier}">${tier === "free" ? "Free" : "PRO required"}</span></div>
      <div class="by">by ${esc(s.author)} · v${esc(s.version)}</div>
      <p class="desc">${esc(s.description)}</p>
      <div class="chips">${s.official ? '<span class="chip off">Official</span>' : ""}<span class="chip">${res(s)}</span>${s.tags.map(t => `<span class="chip">${esc(t)}</span>`).join("")}</div>
      <div class="foot"><span class="meta">${esc(s.license)} · ${kb(s.bytes)}</span>
      <a class="btn" href="${esc(s.download)}" download>Download</a></div>
    </div></article>`;
}

function render() {
  const q = $("q").value.trim().toLowerCase(), r = $("res").value, t = $("tag").value, o = $("src").value;
  const tier = $("access").value;
  const list = skins.filter(s =>
    (!tier || access(s) === tier) &&
    (!r || res(s) === r) && (!t || s.tags.includes(t)) &&
    (!o || (o === "official") === s.official) &&
    (!q || [s.name, s.author, s.description, ...s.tags].join(" ").toLowerCase().includes(q)));
  $("grid").innerHTML = list.map(card).join("");
  $("empty").hidden = list.length > 0;
  $("count").textContent = list.length + (list.length === 1 ? " skin" : " skins");
}

fetch("index.json").then(r => r.json()).then(d => {
  skins = d.skins;
  fill($("res"), [...new Set(skins.map(res))].sort());
  fill($("tag"), [...new Set(skins.flatMap(s => s.tags))].sort());
  $("tag").hidden = $("tag").options.length === 1;
  for (const id of ["q", "res", "tag", "src", "access"]) $(id).addEventListener("input", render);
  render();
}).catch(() => { $("count").textContent = "The catalog could not be loaded."; });
