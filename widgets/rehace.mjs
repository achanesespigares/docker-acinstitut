// rehace.mjs · Cambias algo, dices qué líneas de la receta se rehacen y lo compruebas (libro de Docker y Kubernetes · AC Institut)
// No imagina nada: los estados y los tiempos son los de datos/capas/recetas.json, que graba herramientas/graba.py construyendo con Docker.
// Directiva: {"titulo":"…","etiqueta":"…","idea":"…","recetas":["receta-1","receta-2"],"cambios":["nada","programa",…],"notas":{"programa":"…","receta-2/programa":"…"}}
import { esc, md, lee, marco, trae, carga } from "./base.mjs";
const CSS = `
.rh-t{ font:600 13px/1.3 var(--titulo); color:var(--banda); }
.rh-l{ list-style:none; margin:0; padding:0; } .rh-l li{ margin:0; border-top:1px solid var(--fila); } .rh-l li:first-child{ border-top:0; }
.rh-l button, .rh-l .fija{ width:100%; display:grid; grid-template-columns:22px minmax(0,1fr) 92px 64px; gap:10px; align-items:center; text-align:left; font:400 15px/1.4 var(--texto); color:var(--tinta); background:#fff; border:0; padding:9px 12px; min-height:44px; } .rh-l button{ cursor:pointer; } .rh-l button:hover{ background:var(--suave); } .rh-l button:disabled{ cursor:default; }
.rh-l i{ width:20px; height:20px; border:2px solid var(--tinta); border-radius:4px; display:grid; place-items:center; font:700 14px/1 var(--texto); } .rh-l [aria-pressed=true] i{ background:var(--acento); border-color:var(--acento); color:#fff; } .rh-l .fija i{ border-color:transparent; }
.rh-l li code{ background:none; padding:0; overflow-wrap:anywhere; } .rh-l span{ font-size:14px; color:var(--banda); } .rh-l span:last-child{ text-align:right; font-variant-numeric:tabular-nums; }
.rh-l .otra button, .rh-l .otra .fija{ background:var(--rosa); box-shadow:inset 4px 0 0 var(--acento); } .rh-l .otra span{ color:var(--tinta); font-weight:700; } .rh-l button:disabled{ opacity:1; }
.rh-p{ border-top:2px solid var(--tinta); padding:10px 12px; display:flex; justify-content:space-between; gap:12px; flex-wrap:wrap; align-items:baseline; min-height:52px; } .rh-p b{ font:700 20px/1.2 var(--titulo); color:var(--acento); }
@container (max-width:560px){ .rh-l button, .rh-l .fija{ grid-template-columns:22px minmax(0,1fr) auto; } .rh-l code{ grid-column:2/-1; } .rh-l .e{ grid-column:2; } }
`;
const seg = s => s < .05 ? "< 0,1 s" : s.toFixed(1).replace(".", ",") + " s";
function monta(C, D, el) {
  let r = C.recetas[0], c = C.cambios[0], visto = false, S = new Set();
  const varias = C.recetas.length > 1, nom = x => "Receta " + x.slice(-1);
  const q = marco(el, C, CSS, (varias ? '<div class="mv-fila mv-tabs" role="group" aria-label="Qué receta">' + C.recetas.map(x => '<button type="button" class="mv-b" data-r="' + x + '">' + nom(x) + "</button>").join("") + "</div>" : "") +
    '<div><p class="rh-t">Qué cambias</p><div class="mv-opc rh-c" role="group" aria-label="Qué cambias" style="margin-top:6px">' + C.cambios.map(x => '<button type="button" class="mv-b" data-c="' + x + '">' + esc((D[C.recetas[0]].cambios[x] || D["receta-1"].ignora).nombre) + "</button>").join("") + '</div></div><p class="mv-narr" aria-live="polite"></p><div class="mv-caja"><div class="mv-barra vino"><span></span><span>Docker ' + esc(D.docker) + '</span></div><ol class="rh-l"></ol><div class="rh-p"></div></div><div class="mv-fila"><button type="button" class="mv-b prim rh-ok">Construir</button><button type="button" class="mv-b mv-proy" title="Pantalla completa, para clase">Proyectar</button></div>');
  function pinta() {
    const x = D[r], v = x.cambios[c] || D["receta-1"].ignora, L = x.receta, P = v.pasos, rehace = i => P[i] && P[i].estado === "hecha", pide = i => i > 0 && i < P.length;
    el.querySelectorAll("[data-r]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.r === r))); el.querySelectorAll("[data-c]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.c === c)));
    q(".mv-barra span").textContent = varias ? nom(r) : "La receta";
    let t = "**Dilo tú.** Toca las líneas que crees que Docker volverá a hacer, y pulsa «Construir». Si crees que ninguna, construye sin tocar nada.";
    if (visto) { const son = P.map((_, i) => i).filter(i => pide(i) && rehace(i)), bien = son.length === S.size && son.every(i => S.has(i)); t = (bien ? "**Justo.** " : "**Casi.** ") + ((C.notas || {})[r + "/" + c] || (C.notas || {})[c] || ""); }
    q(".mv-narr").innerHTML = md(t);
    q(".rh-l").innerHTML = L.map((l, i) => { const e = !visto ? "" : !P[i] ? "Solo una orden" : i === 0 ? "Ya estaba" : rehace(i) ? "Se rehace" : "Guardada", s = visto && P[i] && rehace(i) ? seg(P[i].seg) : "", d = "<code>" + esc(l) + '</code><span class="e">' + e + "</span><span>" + s + "</span>";
      return '<li class="' + (visto && rehace(i) ? "otra" : "") + '">' + (pide(i) ? '<button type="button" data-i="' + i + '" aria-pressed="' + S.has(i) + '"' + (visto ? " disabled" : "") + "><i>" + (S.has(i) ? "✓" : "") + "</i>" + d + "</button>" : '<div class="fija"><i></i>' + d + "</div>") + "</li>"; }).join("");
    q(".rh-p").innerHTML = visto ? "<span>Empaquetar la imagen: " + seg(v.guardar) + "</span><b>" + seg(v.total) + " en total</b>" : "<span>Aún no has construido.</span>"; q(".rh-ok").textContent = visto ? "Otra vez" : "Construir";
  }
  const limpia = () => { visto = false; S = new Set(); pinta(); };
  el.addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; if (b.dataset.r) { r = b.dataset.r; limpia(); } else if (b.dataset.c) { c = b.dataset.c; limpia(); } else if (b.dataset.i) { const i = +b.dataset.i; S.has(i) ? S.delete(i) : S.add(i); pinta(); const n = q('[data-i="' + i + '"]'); if (n) n.focus({ preventScroll: true }); } else if (b.classList.contains("rh-ok")) { if (visto) limpia(); else { visto = true; pinta(); } } });
  pinta();
}
export default { render({ model, el }) { const C = lee(model, ["recetas", "cambios"]); carga(el, trae("datos/capas/recetas.json"), D => { el.textContent = ""; monta(C, D, el); }); } };
