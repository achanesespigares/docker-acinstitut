// detective.mjs · Un proyecto que no va, seis pistas y un diagnóstico: con cuántas te basta (libro de Docker y Kubernetes · AC Institut)
// Las seis averías se han provocado de verdad y las pistas son lo que contestó cada orden. Las graba herramientas/graba_parte4.py.
// Directiva: {"titulo":"…","etiqueta":"…","idea":"…","archivo":"datos/parte4/averias.json","pistas":{"ps":"Quién está en marcha"},"casos":[{"id":"1","sintoma":"…","causa":"…","basta":["ps"],"porque":"…"}]}
import { esc, md, lee, marco, trae, carga, asoma } from "./base.mjs";
const CSS = `
.de-p{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:8px; } .de-c{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px; } @container (max-width:560px){ .de-p{ grid-template-columns:repeat(2,minmax(0,1fr)); } .de-c{ grid-template-columns:minmax(0,1fr); } } .de-p .mv-b, .de-c .mv-b{ border-radius:6px; min-height:44px; padding:8px 10px; text-align:left; font:600 13.5px/1.25 var(--titulo); } .de-p .vista:not([aria-pressed=true]){ background:var(--suave); } .de-p .clave::after{ content:" ★"; } .de-p .clave:not([aria-pressed=true]){ background:var(--verdef); border-color:var(--verde); }
.de-c .mv-b:disabled{ opacity:1; } .de-c .si{ background:var(--verdef); border:2px solid var(--verde); } .de-c .no{ background:var(--rosa); border:2px solid var(--acento); } .de-h{ font:700 14px/1.3 var(--titulo); }
.de-t pre{ margin:0; padding:10px 12px; background:var(--fondo); border:0; border-radius:0; font:500 13px/1.55 var(--mono); color:var(--tinta); white-space:pre; overflow:auto; height:15em; } .de-t pre b{ display:block; white-space:pre-wrap; font-weight:600; color:var(--acento); } .de-t pre i{ font:400 14px/1.5 var(--texto); color:var(--banda); white-space:normal; } .mv .mv-narr{ min-height:6.2em; } @container (max-width:560px){ .mv .mv-narr{ min-height:12.4em; } }
`;
function monta(C, D, el) {
  const n = C.casos.length, P = Object.keys(C.pistas), orden = C.casos.map((_, i) => i).sort((a, b) => C.casos[a].causa.localeCompare(C.casos[b].causa, "es")); let k = 0, dice = null, mira = null, vistas = new Set(), bien = new Set();
  const q = marco(el, C, CSS, '<p class="mv-narr" aria-live="polite"></p><div class="mv-fila"><button type="button" class="mv-b prim de-s">Siguiente ▶</button><button type="button" class="mv-b mv-proy" title="Pantalla completa, para clase">Proyectar</button><span class="mv-cuenta"></span></div><p class="de-h">Las pistas</p><div class="de-p" role="group" aria-label="Pistas"></div><div class="mv-caja de-t"><div class="mv-barra"><span>Terminal</span><span></span></div><pre tabindex="0"></pre></div><p class="de-h">¿Qué pasa?</p><div class="de-c" role="group" aria-label="Diagnóstico"></div>');
  function pinta() {
    const c = C.casos[k], hecho = dice !== null, ok = dice === k, V = vistas.size, X = D.casos[c.id].pistas;
    q(".mv-narr").innerHTML = md(!hecho ? "**Avería " + (k + 1) + ".** " + c.sintoma : (ok ? "**Justo" + (V ? ", con " + V + (V === 1 ? " pista" : " pistas") : ", sin mirar ninguna") + ".** " : "**Casi.** Era «" + c.causa + "». ") + c.porque);
    q(".de-p").innerHTML = P.map(p => '<button type="button" class="mv-b ' + (vistas.has(p) ? "vista " : "") + (hecho && c.basta.includes(p) ? "clave" : "") + '" data-p="' + p + '" aria-pressed="' + (mira === p) + '">' + esc(C.pistas[p]) + "</button>").join("");
    q(".de-t pre").innerHTML = mira ? D.ordenes[mira].split("   ·   ").map(o => "<b>$ " + esc(o) + "</b>").join("") + (X[mira] ? esc(X[mira]) : "<i>" + (mira === "abrir" ? "Una página en blanco." : "Nada. Ni una línea.") + "</i>") : "<i>Elige una pista.</i>"; q(".de-t pre").scrollTo(0, 0);
    q(".de-c").innerHTML = orden.map(i => '<button type="button" class="mv-b ' + (!hecho ? "" : i === k ? "si" : i === dice ? "no" : "") + '" data-i="' + i + '"' + (hecho ? " disabled" : "") + ">" + esc(C.casos[i].causa) + "</button>").join("");
    q(".mv-cuenta").textContent = "Avería " + (k + 1) + " de " + n + (bien.size ? " · " + bien.size + (bien.size === 1 ? " acierto" : " aciertos") : ""); q(".de-s").disabled = !hecho; q(".de-s").textContent = k === n - 1 ? "Empezar otra vez" : "Siguiente ▶";
  }
  el.addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return;
    if (b.dataset.p) { mira = b.dataset.p; if (dice === null) vistas.add(mira); pinta(); q('[data-p="' + mira + '"]').focus({ preventScroll: true }); }
    else if (b.dataset.i) { dice = +b.dataset.i; if (dice === k) bien.add(k); pinta(); q(".de-s").focus({ preventScroll: true }); asoma(q(".mv-narr")); }
    else if (b.classList.contains("de-s")) { if (k === n - 1) bien = new Set(); k = (k + 1) % n; dice = mira = null; vistas = new Set(); pinta(); asoma(q(".mv-narr")); } });
  pinta();
}
export default { render({ model, el }) { const C = lee(model, ["archivo", "pistas", "casos"]); carga(el, trae(C.archivo), D => { el.textContent = ""; monta(C, D, el); }); } };
