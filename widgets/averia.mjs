// averia.mjs · Lees lo que contesta la terminal, dices qué pasa y ves cómo se arregla (libro de Docker y Kubernetes · AC Institut)
// Los mensajes son de verdad: están en datos/parte1/averias.json y los graba herramientas/graba_parte1.py.
// Directiva: {"titulo":"…","etiqueta":"…","idea":"…","casos":[{"id":"apagado","causa":"El motor está apagado","arregla":"…"}]}
import { esc, md, lee, marco, trae, carga } from "./base.mjs";
const CSS = `
.av-t pre{ margin:0; padding:12px; background:var(--fondo); border:0; border-radius:0; font:500 13.5px/1.6 var(--mono); color:var(--tinta); white-space:pre-wrap; overflow-wrap:anywhere; min-height:9.6em; } .av-t pre b{ font-weight:600; color:var(--acento); }
.av-c{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px; } @container (max-width:560px){ .av-c{ grid-template-columns:minmax(0,1fr); } } .av-c .mv-b{ border-radius:6px; min-height:44px; text-align:left; line-height:1.3; } .av-c .mv-b:disabled{ opacity:1; }
.av-c .si{ background:var(--verdef); border:2px solid var(--verde); } .av-c .no{ background:var(--rosa); border:2px solid var(--acento); }
`;
function monta(C, D, el) {
  const n = C.casos.length, orden = C.casos.map((_, i) => i).sort((a, b) => C.casos[a].causa.localeCompare(C.casos[b].causa, "es")); let k = 0, dice = null, bien = new Set();
  const q = marco(el, C, CSS, '<div class="mv-caja av-t"><div class="mv-barra"><span>Terminal</span><span></span></div><pre></pre></div><p class="mv-narr" aria-live="polite"></p><div class="av-c" role="group" aria-label="Qué pasa"></div><div class="mv-fila"><button type="button" class="mv-b prim av-s">Siguiente ▶</button><button type="button" class="mv-b mv-proy" title="Pantalla completa, para clase">Proyectar</button><span class="mv-cuenta"></span></div>');
  function pinta() {
    const c = C.casos[k], x = D[c.id], ok = dice === k; q(".av-t .mv-barra span:last-child").textContent = "Docker " + D.docker; q(".av-t pre").innerHTML = "<b>$ " + esc(x.orden) + "</b>\n" + esc(x.sale);
    q(".mv-narr").innerHTML = md(dice === null ? "**Dilo tú.** ¿Qué está pasando aquí?" : (ok ? "**Justo.** " : "**Casi.** Era «" + c.causa + "». ") + c.arregla);
    q(".av-c").innerHTML = orden.map(i => '<button type="button" class="mv-b ' + (dice === null ? "" : i === k ? "si" : i === dice ? "no" : "") + '" data-i="' + i + '"' + (dice === null ? "" : " disabled") + ">" + esc(C.casos[i].causa) + "</button>").join("");
    q(".mv-cuenta").textContent = "Mensaje " + (k + 1) + " de " + n + (bien.size ? " · " + bien.size + (bien.size === 1 ? " acierto" : " aciertos") : ""); q(".av-s").disabled = dice === null; q(".av-s").textContent = k === n - 1 ? "Empezar otra vez" : "Siguiente ▶";
  }
  el.addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; if (b.dataset.i) { dice = +b.dataset.i; if (dice === k) bien.add(k); pinta(); q(".av-s").focus({ preventScroll: true }); } else if (b.classList.contains("av-s")) { if (k === n - 1) bien = new Set(); k = (k + 1) % n; dice = null; pinta(); } });
  pinta();
}
export default { render({ model, el }) { const C = lee(model, ["casos"]); carga(el, trae("datos/parte1/averias.json"), D => { el.textContent = ""; monta(C, D, el); }); } };
