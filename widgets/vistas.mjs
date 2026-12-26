// vistas.mjs · La misma pregunta, hecha fuera y dentro de un contenedor (libro de Docker y Kubernetes · AC Institut)
// Las respuestas son de verdad: están en datos/parte1/dentro.json y las graba herramientas/graba_parte1.py.
// Directiva: {"titulo":"…","etiqueta":"…","idea":"…","preguntas":{"nombre":"¿Cómo te llamas?"},"notas":{"nombre":"…"}}
import { esc, md, lee, marco, trae, carga } from "./base.mjs";
const CSS = `
.vs-g{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:12px; } @container (max-width:480px){ .vs-g{ grid-template-columns:minmax(0,1fr); } }
.vs-g pre{ margin:0; padding:14px 12px; background:none; border:0; border-radius:0; font:600 15px/1.5 var(--mono); color:var(--tinta); white-space:pre-wrap; overflow-wrap:anywhere; min-height:4.6em; } .vs-g pre.nada{ font:400 15px/1.5 var(--texto); color:var(--banda); } .vs-g.igual .mv-caja{ border-color:var(--verde); } .vs-g.igual pre{ background:var(--verdef); } .vs-g.otra .mv-caja:last-child{ border-color:var(--acento); } .vs-g.otra .mv-caja:last-child pre{ background:var(--rosa); }
.vs-o{ font:500 13.5px/1.5 var(--mono); color:var(--banda); overflow-wrap:anywhere; }
`;
function monta(C, D, el) {
  const K = Object.keys(C.preguntas); let k = K[0], dice = null;
  const q = marco(el, C, CSS, '<div class="mv-opc" role="group" aria-label="Qué preguntas">' + K.map(x => '<button type="button" class="mv-b" data-k="' + x + '">' + esc(C.preguntas[x]) + '</button>').join("") + '</div><p class="mv-narr" aria-live="polite"></p><p class="vs-o"></p><div class="vs-g"><div class="mv-caja"><div class="mv-barra"><span>Fuera</span><span>tu ordenador</span></div><pre></pre></div><div class="mv-caja"><div class="mv-barra vino"><span>Dentro</span><span>el contenedor</span></div><pre></pre></div></div><div class="mv-fila"><button type="button" class="mv-b prim" data-d="igual">Lo mismo</button><button type="button" class="mv-b prim" data-d="otra">Otra cosa</button><button type="button" class="mv-b mv-proy" title="Pantalla completa, para clase">Proyectar</button></div>');
  const pon = (e, t) => { e.className = t ? "" : "nada"; e.textContent = t || "(nada)"; };
  function pinta() {
    const x = D.preguntas[k], igual = x.fuera === x.dentro, [a, b] = el.querySelectorAll(".vs-g pre");
    el.querySelectorAll("[data-k]").forEach(y => y.setAttribute("aria-pressed", String(y.dataset.k === k))); q(".vs-o").textContent = "$ " + x.orden; pon(a, x.fuera); if (dice === null) { b.className = "nada"; b.textContent = "¿?"; } else pon(b, x.dentro);
    q(".vs-g").className = "vs-g " + (dice === null ? "" : igual ? "igual" : "otra"); el.querySelectorAll("[data-d]").forEach(y => { y.disabled = dice !== null; });
    q(".mv-narr").innerHTML = md(dice === null ? "**Dilo tú.** Le haces la misma pregunta a tu ordenador y al contenedor. ¿Contestan lo mismo?" : ((dice === "igual") === igual ? "**Justo.** " : "**Casi.** ") + C.notas[k]);
  }
  el.addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; if (b.dataset.k) { k = b.dataset.k; dice = null; pinta(); } else if (b.dataset.d) { dice = b.dataset.d; pinta(); } });
  pinta();
}
export default { render({ model, el }) { const C = lee(model, ["preguntas"]); carga(el, trae("datos/parte1/dentro.json"), D => { el.textContent = ""; monta(C, D, el); }); } };
