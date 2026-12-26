// clasifica.mjs · Cada cosa, a uno de dos sitios. Lo dices tú y sale el porqué (libro de Docker y Kubernetes · AC Institut)
// No mide nada: aplica la lista de la directiva.
// Directiva: {"titulo":"…","etiqueta":"…","idea":"…","sitios":["Al construir","Al arrancar"],"cosas":[{"que":"Instalar pandas","va":0,"porque":"…"}]}
import { esc, md, lee, marco } from "./base.mjs";
const CSS = `
.cl-l{ list-style:none; margin:0; padding:0; border:2px solid var(--tinta); border-radius:8px; overflow:hidden; } .cl-l li{ margin:0; padding:12px; display:grid; grid-template-columns:minmax(0,1fr) auto; gap:8px 14px; align-items:center; } .cl-l li + li{ border-top:1px solid var(--fila); } .cl-l .q{ font-weight:700; }
.cl-l .b{ display:flex; gap:8px; } .cl-l .mv-b{ border-radius:6px; min-height:44px; padding:8px 12px; line-height:1.2; } .cl-l .mv-b:disabled{ opacity:1; } .cl-l .p{ grid-column:1/-1; color:var(--sub); }
.cl-l .mv-b.si{ background:var(--verdef); border:2px solid var(--verde); } .cl-l .mv-b.no{ background:var(--rosa); border:2px solid var(--acento); } @container (max-width:560px){ .cl-l li{ grid-template-columns:minmax(0,1fr); } .cl-l .b .mv-b{ flex:1; } }
`;
function monta(C, el) {
  const R = new Map(), q = marco(el, C, CSS, '<ul class="cl-l"></ul><div class="mv-fila"><button type="button" class="mv-b cl-o">Empezar otra vez</button><button type="button" class="mv-b mv-proy" title="Pantalla completa, para clase">Proyectar</button><span class="mv-cuenta" aria-live="polite"></span></div>');
  function pinta() {
    q(".cl-l").innerHTML = C.cosas.map((c, i) => { const r = R.get(i); return '<li><span class="q">' + md(c.que) + '</span><span class="b">' + C.sitios.map((s, j) => '<button type="button" class="mv-b ' + (r === undefined ? "" : j === c.va ? "si" : j === r ? "no" : "") + '" data-i="' + i + '" data-j="' + j + '"' + (r === undefined ? "" : " disabled") + ">" + esc(s) + "</button>").join("") + "</span>" + (r === undefined ? "" : '<span class="p">' + md((r === c.va ? "**Justo.** " : "**Casi.** ") + c.porque) + "</span>") + "</li>"; }).join("");
    const n = [...R].filter(([i, j]) => C.cosas[i].va === j).length; q(".mv-cuenta").textContent = R.size ? n + (n === 1 ? " acierto" : " aciertos") + " de " + R.size : C.cosas.length + " por colocar"; q(".cl-o").disabled = !R.size;
  }
  el.addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; if (b.dataset.i) { R.set(+b.dataset.i, +b.dataset.j); pinta(); } else if (b.classList.contains("cl-o")) { R.clear(); pinta(); } });
  pinta();
}
export default { render({ model, el }) { monta(lee(model, ["sitios", "cosas"]), el); } };
