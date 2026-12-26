// pegatinas.mjs · Dos ordenadores y un registro: qué imagen tiene cada uno y qué etiqueta lleva puesta (libro de Docker y Kubernetes · AC Institut)
// Grabado con dos motores de Docker y un registro de verdad: datos/parte2/pegatinas.json, de herramientas/graba_parte2.py.
// Directiva: {"titulo":"…","etiqueta":"…","idea":"…","sale":{"A":"da 7","B":"da 7.5"},"preguntas":{"6":{"p":"…","o":{"a":"7","b":"7.5"},"bien":["a"]}},"notas":["…",…]}
import { esc, lee, trae, carga, avanza } from "./base.mjs";
const CSS = `
.pg-t pre{ margin:0; padding:10px 12px; background:var(--fondo); border:0; border-radius:0; font:500 13px/1.55 var(--mono); color:var(--tinta); white-space:pre-wrap; overflow-wrap:anywhere; overflow:auto; height:11.4em; } .pg-t pre b{ display:block; font-weight:600; color:var(--acento); } .pg-t pre .nada{ font-family:var(--texto); color:var(--banda); } @container (max-width:560px){ .pg-t pre{ height:14em; } }
.pg-g{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:12px; } @container (max-width:560px){ .pg-g{ gap:8px; } } .pg-c{ border:2px solid var(--fila); border-radius:8px; padding:10px; min-height:14.4em; display:flex; flex-direction:column; gap:8px; } .pg-c.quien{ border-color:var(--tinta); } .pg-c h6{ margin:0; font:700 14px/1.3 var(--titulo); min-height:2.6em; }
.pg-i{ border-radius:6px; padding:8px 10px; color:#fff; font-size:14px; line-height:1.35; } .pg-i.A{ background:var(--acento); } .pg-i.B{ background:#0b6b62; } .pg-i b{ display:block; font:600 13px/1.4 var(--mono); overflow-wrap:anywhere; } .pg-i i{ display:inline-block; margin:6px 6px 0 0; padding:3px 8px; border-radius:4px; background:#fff; color:var(--tinta); font:700 13px/1.3 var(--mono); } .pg-i i.nueva{ outline:3px solid var(--tinta); }
.pg-v{ color:var(--banda); font-size:14px; }
`;
const QUIEN = { tuyo: "Tu ordenador", registro: "El registro", nora: "El de Nora" };
function monta(C, D, el) {
  const P = D.pasos, T = C.preguntas || {};
  avanza(el, C, "pegatinas", { n: P.length, css: CSS, palabra: "Orden", dentro: '<div class="mv-caja pg-t"><div class="mv-barra"><span></span><span>Docker ' + esc(D.docker) + '</span></div><pre tabindex="0"></pre></div><div class="pg-g">' + Object.keys(QUIEN).map(k => '<div class="pg-c" data-c="' + k + '"><h6>' + QUIEN[k] + '</h6><div class="pg-e" style="display:grid;gap:8px"></div></div>').join("") + "</div>",
    pinta: (q, k, tapado) => { const p = P[k], v = tapado ? P[k - 1] : p, a = k ? P[k - 1] : p; q(".pg-t .mv-barra span").textContent = p.quien ? "Terminal · " + QUIEN[p.quien] : "Terminal";
      q(".pg-t pre").innerHTML = !k ? '<span class="nada">Aún no ha escrito nadie.</span>' : "<b>$ " + esc(p.orden) + "</b>" + (tapado ? "…" : esc(p.sale)); q(".pg-t pre").scrollTo(0, 0);
      for (const c of Object.keys(QUIEN)) { const e = q('[data-c="' + c + '"]'); e.classList.toggle("quien", c === p.quien); e.querySelector(".pg-e").innerHTML = v[c].map(i => { const o = a[c].find(x => x.letra === i.letra); return '<div class="pg-i ' + i.letra + '"><b>' + esc(i.huella) + "</b>" + esc(C.sale[i.letra]) + "<br>" + i.pegatinas.map(t => '<i class="' + (!tapado && k && !(o && o.pegatinas.includes(t)) ? "nueva" : "") + '">' + esc(t) + "</i>").join("") + "</div>"; }).join("") || '<span class="pg-v">Nada</span>'; } },
    opciones: k => (T[k] || {}).o || {}, acierto: k => T[k] ? new Set(T[k].bien) : null, pregunta: k => T[k].p });
}
export default { render({ model, el }) { const C = lee(model, ["sale", "preguntas"]); carga(el, trae("datos/parte2/pegatinas.json"), D => { el.textContent = ""; monta(C, D, el); }); } };
