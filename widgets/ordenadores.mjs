// ordenadores.mjs · El mismo programa en cuatro ordenadores: dices dónde sale lo mismo y lo compruebas (libro de Docker y Kubernetes · AC Institut)
// Cada ordenador es una imagen de Docker distinta. Lo que contestó cada uno está en datos/parte1/ordenadores.json y lo graba herramientas/graba_parte1.py.
// Directiva: {"titulo":"…","etiqueta":"…","idea":"…","programas":{"media":"La media de dos notas"},"notas":{"media":"…"}}
import { esc, md, lee, marco, trae, carga } from "./base.mjs";
const CSS = `
.or-c pre{ margin:0; padding:10px 12px; background:var(--fondo); border:0; border-radius:0; font:400 13.5px/1.65 var(--mono); color:var(--tinta); white-space:pre-wrap; overflow-wrap:anywhere; min-height:6.6em; }
.or-g{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:12px; } @container (max-width:560px){ .or-g{ grid-template-columns:minmax(0,1fr); } }
.or-o{ display:flex; flex-direction:column; width:100%; text-align:left; padding:0; border:2px solid var(--tinta); border-radius:8px; overflow:hidden; background:#fff; color:var(--tinta); font:400 15px/1.45 var(--texto); } button.or-o{ cursor:pointer; } button.or-o:hover{ background:var(--suave); }
.or-o .n{ display:flex; justify-content:space-between; gap:10px; align-items:center; padding:9px 12px 0; font:700 15px/1.3 var(--titulo); } .or-o .n i{ flex:none; width:20px; height:20px; border:2px solid var(--tinta); border-radius:4px; display:grid; place-items:center; font:700 14px/1 var(--texto); } .or-o[aria-pressed=true] .n i{ background:var(--acento); border-color:var(--acento); color:#fff; }
.or-o .t{ padding:3px 12px 10px; color:var(--banda); font-size:14px; } .or-o .n em{ font:600 13px/1.3 var(--titulo); text-align:right; }
.or-o pre{ margin:0; padding:9px 12px; border:0; border-top:1px solid var(--fila); border-radius:0; background:var(--fondo); font:500 13px/1.5 var(--mono); white-space:pre-wrap; overflow-wrap:anywhere; color:var(--tinta); flex:1; }
.or-o.ok{ border-color:var(--verde); } .or-o.ok .n em{ color:var(--verde); } .or-o.ok pre{ background:var(--verdef); } .or-o.no{ border-color:var(--acento); } .or-o.no .n em{ color:var(--acento); } .or-o.no pre{ background:var(--rosa); }
`;
function monta(C, D, el) {
  const P = Object.keys(C.programas), O = Object.keys(D.ordenadores); let p = P[0], visto = false, S = new Set();
  const q = marco(el, C, CSS, '<div class="mv-fila mv-tabs" role="group" aria-label="Qué programa">' + P.map(x => '<button type="button" class="mv-b" data-p="' + x + '">' + esc(C.programas[x]) + '</button>').join("") + '</div><div class="mv-caja or-c"><div class="mv-barra"><span></span></div><pre></pre></div><p class="mv-narr" aria-live="polite"></p><div class="or-g"></div><div class="mv-fila"><button type="button" class="mv-b prim or-ok">Ejecutar</button><button type="button" class="mv-b mv-proy" title="Pantalla completa, para clase">Proyectar</button></div>');
  function pinta() {
    const X = D.programas[p], bueno = X.sale[O[0]].sale, igual = k => X.sale[k].sale === bueno, estado = k => igual(k) ? "Sale lo mismo" : X.sale[k].falla ? "Falla" : "Sale otra cosa", son = O.slice(1).filter(igual);
    el.querySelectorAll("[data-p]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.p === p))); q(".or-c .mv-barra span").textContent = p + ".py"; q(".or-c pre").textContent = X.codigo;
    q(".mv-narr").innerHTML = md(!visto ? "**Dilo tú.** En el tuyo funciona. Toca los ordenadores en los que crees que saldrá **lo mismo**, y pulsa «Ejecutar»." : (son.length === S.size && son.every(k => S.has(k)) ? "**Justo.** " : "**Casi.** ") + (C.notas[p] || ""));
    q(".or-g").innerHTML = O.map((k, i) => { const o = D.ordenadores[k], ve = visto || !i, cab = '<span class="n"><span>' + esc(o.nombre) + "</span>" + (visto && i ? "<em>" + estado(k) + "</em>" : i ? "<i>" + (S.has(k) ? "✓" : "") + "</i>" : "") + '</span><span class="t">' + esc(o.tiene.join(" · ")) + "</span>" + (ve ? "<pre>" + esc(X.sale[k].sale) + "</pre>" : "");
      return i && !visto ? '<button type="button" class="or-o" data-o="' + k + '" aria-pressed="' + S.has(k) + '">' + cab + "</button>" : '<div class="or-o ' + (!i || igual(k) ? "ok" : "no") + '">' + cab + "</div>"; }).join("");
    q(".or-ok").textContent = visto ? "Otra vez" : "Ejecutar";
  }
  el.addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; if (b.dataset.p) { p = b.dataset.p; visto = false; S = new Set(); } else if (b.dataset.o) { const k = b.dataset.o; S.has(k) ? S.delete(k) : S.add(k); pinta(); q('[data-o="' + k + '"]').focus({ preventScroll: true }); return; } else if (b.classList.contains("or-ok")) { visto = !visto; if (!visto) S = new Set(); } else return; pinta(); });
  pinta();
}
export default { render({ model, el }) { const C = lee(model, ["programas"]); carga(el, trae("datos/parte1/ordenadores.json"), D => { el.textContent = ""; monta(C, D, el); }); } };
