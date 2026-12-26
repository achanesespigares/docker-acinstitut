// pesos.mjs · Cuánto pesa cada manera de hacer la misma imagen, con apuesta antes de verlo (libro de Docker y Kubernetes · AC Institut)
// Los pesos son los de «docker history»: datos/parte2/pesos.json, de herramientas/graba_parte2.py. Las barras van en proporción.
// Directiva: {"titulo":"…","etiqueta":"…","idea":"…","casos":[{"id":"llena","nombre":"python:3.14","apuesta":["500 MB","1403 MB"]}],"notas":["…",…]}
import { esc, md, lee, trae, carga, avanza } from "./base.mjs";
const CSS = `
.ps-c .mv-ord{ min-height:var(--al); white-space:normal; } .ps-c .mv-ord > span{ white-space:pre-wrap; min-width:0; overflow-wrap:anywhere; } .ps-l{ list-style:none; margin:0; padding:0; display:grid; gap:12px; min-height:var(--af); align-content:start; } .ps-l li{ margin:0; } .ps-l .n{ display:flex; justify-content:space-between; gap:12px; align-items:baseline; font:600 14px/1.4 var(--mono); } .ps-l .n b{ flex:none; font:700 18px/1.3 var(--titulo); color:var(--acento); font-variant-numeric:tabular-nums; }
.ps-b{ height:22px; margin-top:4px; background:var(--fondo); border-radius:4px; overflow:hidden; display:flex; } .ps-b span{ display:block; min-width:2px; } .ps-b .x{ background:var(--tinta); } .ps-b .y{ background:var(--acento); } .ps-k{ display:flex; gap:6px 18px; flex-wrap:wrap; font-size:14px; color:var(--banda); } .ps-k i{ display:inline-block; width:12px; height:12px; border-radius:3px; margin-right:6px; vertical-align:-1px; }
`;
export const pesa = b => b >= 1e6 ? Math.round(b / 1e6) + " MB" : Math.round(b / 1000) + " kB";
function monta(C, D, el) {
  const X = C.casos.map(c => { const i = D.imagenes[c.id], base = i.base || 0, t = i.total || base + i.anade; return { ...c, base, t, receta: i.receta }; }), max = Math.max(...X.map(x => x.t)), pct = b => (b / max * 100).toFixed(3) + "%", hay = X.some(x => x.base), al = Math.max(...X.map(x => x.receta.length));
  avanza(el, C, "pesos·" + X[0].id, { n: X.length, css: CSS, palabra: "Receta", dentro: '<div class="mv-caja ps-c"><div class="mv-barra vino"><span>Dockerfile</span></div><div class="mv-ord" style="--al:' + (al * 1.85 + 1) + 'em"></div></div><ul class="ps-l" style="--af:' + X.length * 64 + 'px"></ul>' + (hay ? '<div class="ps-k"><span><i style="background:var(--tinta)"></i>La base</span><span><i style="background:var(--acento)"></i>pandas, y lo que necesita</span></div>' : ""),
    pinta: (q, k, tapado) => { q(".ps-c .mv-ord").innerHTML = X[k].receta.map(l => "<span>" + (esc(l) || "&nbsp;") + "</span>").join("");
      q(".ps-l").innerHTML = X.slice(0, k + 1).map((x, i) => { const t = tapado && i === k; return '<li><div class="n"><span>' + esc(x.nombre) + "</span><b>" + (t ? "¿?" : pesa(x.t)) + '</b></div><div class="ps-b">' + (t ? "" : (x.base ? '<span class="x" style="width:' + pct(x.base) + '"></span><span class="y" style="width:' + pct(x.t - x.base) + '"></span>' : '<span class="y" style="width:' + pct(x.t) + '"></span>')) + "</div></li>"; }).join(""); },
    opciones: k => Object.fromEntries((X[k].apuesta || []).map(a => [a, a])), acierto: k => X[k].apuesta ? new Set([pesa(X[k].t)]) : null, pregunta: k => "¿Cuánto pesará `" + X[k].nombre + "`?" });
}
export default { render({ model, el }) { const C = lee(model, ["casos"]); carga(el, trae("datos/parte2/pesos.json"), D => { el.textContent = ""; monta(C, D, el); }); } };
