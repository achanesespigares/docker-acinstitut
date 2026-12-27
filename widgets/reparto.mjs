// reparto.mjs · Peticiones de una en una: quién contesta cada vez, y cuántas lleva cada cual (libro de Docker y Kubernetes · AC Institut)
// La secuencia es la que salió de verdad al hacer 300 peticiones seguidas. La graba herramientas/graba_parte5.py.
// Directiva: {"titulo":"…","etiqueta":"…","idea":"…","archivo":"…","series":{"reparto":"Por el servicio"},"nota":"…"}  o, con pesos, {"pesos":{"90/10":"90 y 10"},"nombres":{"w":"web","n":"notas"},"notas":{"90/10":"…"}}
import { esc, md, lee, marco, trae, carga } from "./base.mjs";
const CSS = `
.re-e .mv-b{ border-radius:6px; font:600 13.5px/1.25 var(--titulo); min-height:44px; padding:8px 12px; }
.re-s{ display:flex; flex-wrap:wrap; gap:3px; min-height:23px; align-content:start; } .re-s i{ width:10px; height:20px; border-radius:2px; font-style:normal; } .c0{ background:var(--tinta); } .c1{ background:var(--acento); } .c2{ background:repeating-linear-gradient(135deg,#8a8a8a 0 3px,#cfcfcf 3px 6px); }
.re-b{ display:grid; gap:10px; } .re-b > div{ display:grid; grid-template-columns:minmax(0,8em) minmax(0,1fr) 7.4em; gap:10px; align-items:center; } .re-b b{ font:600 14px/1.3 var(--mono); overflow-wrap:anywhere; } .re-b span{ height:26px; background:var(--fondo); border-radius:3px; position:relative; } .re-b span i{ position:absolute; inset:0 auto 0 0; border-radius:3px; } .re-b em{ font:600 14px/1.3 var(--titulo); font-style:normal; text-align:right; } @container (max-width:560px){ .re-b > div{ grid-template-columns:minmax(0,1fr) auto; } .re-b span{ grid-column:1/-1; grid-row:2; } }
`;
const corto = n => n.split("-").pop();
function monta(C, D, el) {
  const S = Object.keys(C.pesos || C.series), serie = s => C.pesos ? D.pesos[s].split("") : D[s]; let s = S[0], n = 0;
  const q = marco(el, C, CSS, (S.length > 1 ? '<div class="mv-fila re-e" role="group" aria-label="Por dónde">' + S.map(x => '<button type="button" class="mv-b" data-s="' + esc(x) + '">' + esc((C.pesos || C.series)[x]) + "</button>").join("") + "</div>" : "") + '<div class="mv-fila"><button type="button" class="mv-b prim" data-n="1">Una petición</button><button type="button" class="mv-b" data-n="10">10 más</button><button type="button" class="mv-b" data-n="999">Todas</button><button type="button" class="mv-b" data-n="0">Vaciar</button><button type="button" class="mv-b mv-proy" title="Pantalla completa, para clase">Proyectar</button></div><p class="mv-narr" aria-live="polite"></p><div class="re-b"></div><div class="re-s" role="img" aria-label="Quién ha contestado cada petición, en orden"></div>');
  function pinta() {
    const L = serie(s), Q = C.nombres ? Object.keys(C.nombres) : [...new Set(D.reparto)].sort(), nom = x => C.nombres ? C.nombres[x] : corto(x), v = L.slice(0, n), cu = Q.map(x => v.filter(y => y === x).length), ult = v[n - 1];
    el.querySelectorAll("[data-s]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.s === s)));
    q(".mv-narr").innerHTML = md(!n ? "**Dilo tú.** ¿Quién contestará la primera? ¿Y la segunda?" : n === L.length ? (C.notas || {})[s] || C.nota || "" : "Ha contestado `" + nom(ult) + "`. " + (n < 4 ? "¿Y la siguiente?" : "Llevas " + n + "."));
    q(".re-b").innerHTML = Q.map((x, i) => "<div><b>" + esc(nom(x)) + '</b><span><i class="c' + i + '" style="width:' + (n ? cu[i] / n * 100 : 0) + '%"></i></span><em>' + cu[i] + (n ? " · " + (cu[i] / n * 100).toFixed(0) + " %" : "") + "</em></div>").join("");
    q(".re-s").innerHTML = v.slice(-300).map(x => '<i class="c' + Q.indexOf(x) + '"></i>').join(""); el.querySelectorAll("[data-n]").forEach(b => { b.disabled = b.dataset.n === "0" ? !n : n >= L.length; });
  }
  el.addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; if (b.dataset.s) { s = b.dataset.s; n = 0; pinta(); } else if (b.dataset.n) { const m = +b.dataset.n; n = m ? Math.min(serie(s).length, n + m) : 0; pinta(); } });
  pinta();
}
export default { render({ model, el }) { const C = lee(model, ["archivo", "series", "pesos", "nombres", "nota"]); carga(el, trae(C.archivo), D => { el.textContent = ""; monta(C, D, el); }); } };
