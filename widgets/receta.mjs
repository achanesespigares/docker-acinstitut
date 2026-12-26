// receta.mjs · La receta crece línea a línea, y se ve qué contesta cada versión (libro de Docker y Kubernetes · AC Institut)
// Cada versión se ha construido y ejecutado de verdad: está en datos/parte2/receta.json y lo graba herramientas/graba_parte2.py.
// Directiva: {"titulo":"…","etiqueta":"…","idea":"…","mios":["notas.py",…],"notas":["…",…]}  (una nota por versión)
import { esc, lee, trae, carga, avanza } from "./base.mjs";
const CSS = `
.rc-l{ list-style:none; margin:0; padding:6px 0; background:var(--fondo); min-height:11.4em; } .rc-l li{ margin:0; padding:3px 12px; font:500 14px/1.6 var(--mono); overflow-wrap:anywhere; } .rc-l .va{ background:var(--rosa); box-shadow:inset 4px 0 0 var(--acento); }
.rc-t{ display:flex; flex-direction:column; } .rc-t pre{ flex:1; margin:0; padding:10px 12px; background:#fff; border:0; border-radius:0; font:500 13px/1.55 var(--mono); color:var(--tinta); white-space:pre-wrap; overflow-wrap:anywhere; min-height:9.8em; } .rc-t pre b{ font-weight:600; color:var(--acento); } .rc-t.mal pre{ background:var(--rosa); } .rc-t.bien pre{ background:var(--verdef); }
.rc-c{ display:flex; flex-wrap:wrap; gap:6px; align-content:flex-start; min-height:8.4em; } .rc-c span{ font:500 13px/1.3 var(--mono); padding:5px 9px; border:1px solid var(--fila); border-radius:5px; color:var(--banda); } .rc-c .mio{ background:var(--acento); border-color:var(--acento); color:#fff; } .rc-h{ font:700 14px/1.3 var(--titulo); }
@container (min-width:640px){ .rc-g{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:14px; } } @container (max-width:639px){ .rc-g{ display:grid; gap:14px; } }
`;
const O = { va: "Funciona", archivo: "No encuentra el programa", lib: "Le falta una librería" }, que = p => !p.falla ? "va" : /can't open file/.test(p.sale) ? "archivo" : "lib";
function monta(C, D, el) {
  const P = D.pasos;
  avanza(el, C, "receta", { n: P.length, css: CSS, palabra: "Versión", dentro: '<div class="rc-g"><div class="mv-caja"><div class="mv-barra vino"><span>Dockerfile</span></div><ol class="rc-l"></ol></div><div class="mv-caja rc-t"><div class="mv-barra"><span>Terminal</span><span>Docker ' + esc(D.docker) + '</span></div><pre></pre></div></div><div><p class="rc-h"></p><div class="rc-c" style="margin-top:8px"></div></div>',
    pinta: (q, k, tapado) => { const p = P[k], v = tapado ? P[k - 1] : p, nueva = [...p.nueva];
      q(".rc-l").innerHTML = p.receta.map(l => { const i = k ? nueva.indexOf(l) : -1; return '<li class="' + (i >= 0 ? "va" : "") + '">' + esc(l) + "</li>"; }).join("");
      q(".rc-t").className = "mv-caja rc-t " + (tapado ? "" : p.falla ? "mal" : "bien"); q(".rc-t pre").innerHTML = "<b>$ docker build -t academia .</b>\n<b>$ docker run --rm academia</b>\n" + (tapado ? "…" : esc(p.sale));
      q(".rc-h").textContent = "Dentro, en la carpeta " + v.carpeta; q(".rc-c").innerHTML = v.ls.map(f => '<span class="' + (C.mios.includes(f) ? "mio" : "") + '">' + esc(f) + "</span>").join(""); },
    opciones: () => O, acierto: k => new Set([que(P[k])]), pregunta: k => "Añades `" + P[k].nueva[0] + "`. ¿Qué pasará al ejecutar?" });
}
export default { render({ model, el }) { const C = lee(model, ["mios"]); carga(el, trae("datos/parte2/receta.json"), D => { el.textContent = ""; monta(C, D, el); }); } };
