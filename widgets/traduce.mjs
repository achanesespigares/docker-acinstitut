// traduce.mjs · Las órdenes sueltas y el archivo de Compose, lado a lado: tocas la línea que hace lo mismo (libro de Docker y Kubernetes · AC Institut)
// Las dos versiones se han ejecutado y dan la misma página: están en datos/parte4/compose.json, y lo graba herramientas/graba_parte4.py.
// Directiva: {"titulo":"…","etiqueta":"…","idea":"…","archivo":"datos/parte4/compose.json","trozos":[{"linea":3,"trozo":"--name db","va":[1],"porque":"…"}]}
//   linea: de las órdenes, desde 0. va: líneas del archivo que valen, desde 0; vacío si no hace falta escribir nada.
import { esc, md, lee, marco, trae, carga, asoma } from "./base.mjs";
const CSS = `
.tr-g{ display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:14px; align-items:start; } @container (max-width:640px){ .tr-g{ grid-template-columns:minmax(0,1fr); } .tr-o{ order:2; } }
.tr-o .mv-ord mark{ background:var(--acento); color:#fff; padding:2px 4px; border-radius:3px; }
.tr-y{ background:var(--fondo); padding:6px 0; overflow-x:auto; } .tr-y button, .tr-y i{ display:block; width:100%; min-width:max-content; min-height:28px; margin:0; padding:0 12px; border:0; border-radius:0; background:none; text-align:left; white-space:pre; font:400 13.5px/28px var(--mono); color:var(--tinta); cursor:pointer; } .tr-y i{ min-height:12px; line-height:12px; cursor:default; } .tr-y button:hover:not(:disabled){ background:var(--rosa); } .tr-y button:disabled{ cursor:default; } .tr-y :focus-visible{ outline-offset:-3px; }
.tr-y .si{ background:var(--verdef); box-shadow:inset 4px 0 0 var(--verde); font-weight:600; } .tr-y .no{ background:var(--rosa); box-shadow:inset 4px 0 0 var(--acento); }
.tr-n.si:disabled{ opacity:1; background:var(--verdef); border:2px solid var(--verde); } .tr-n.no:disabled{ opacity:1; background:var(--rosa); border:2px solid var(--acento); } .mv .tr-n{ border-radius:6px; min-height:44px; } .mv .mv-narr{ min-height:6.2em; } @container (max-width:560px){ .mv .mv-narr{ min-height:9.2em; } }
`;
function monta(C, D, el) {
  const n = C.trozos.length; let k = 0, dice = null, bien = new Set();
  const q = marco(el, C, CSS, '<p class="mv-narr" aria-live="polite"></p><div class="mv-fila"><button type="button" class="mv-b tr-n" data-l="-1">No hace falta: lo hace él</button><button type="button" class="mv-b prim tr-s">Siguiente ▶</button><button type="button" class="mv-b mv-proy" title="Pantalla completa, para clase">Proyectar</button><span class="mv-cuenta"></span></div><div class="tr-g"><div class="mv-caja tr-o"><div class="mv-barra"><span>Las órdenes sueltas</span></div><pre class="mv-ord"></pre></div><div class="mv-caja"><div class="mv-barra vino"><span>compose.yaml</span><span>toca una línea</span></div><div class="tr-y" role="group" aria-label="Líneas de compose.yaml"></div></div></div>');
  function pinta() {
    const t = C.trozos[k], hecho = dice !== null, nada = !t.va.length, ok = hecho && (nada ? dice === -1 : t.va.includes(dice)), clase = (i, va) => !hecho ? "" : va ? "si" : i === dice ? "no" : "";
    q(".mv-narr").innerHTML = md(hecho ? (ok ? "**Justo.** " : "**Casi.** ") + t.porque : "**Dilo tú.** ¿Dónde está `" + t.trozo + "` en el archivo?");
    q(".tr-o pre").innerHTML = D.ordenes.map((l, i) => { const e = esc(l), z = esc(t.trozo); return '<span class="' + (i === t.linea ? "va" : "") + '">' + (i === t.linea ? e.replace(z, "<mark>" + z + "</mark>") : e) + "</span>"; }).join("");
    q(".tr-y").innerHTML = D.archivo.map((l, i) => l.trim() ? '<button type="button" data-l="' + i + '" class="' + clase(i, t.va.includes(i)) + '"' + (hecho ? " disabled" : "") + ">" + esc(l) + "</button>" : "<i></i>").join("");
    q(".tr-n").className = "mv-b tr-n " + clase(-1, nada); q(".tr-n").disabled = hecho; q(".tr-s").disabled = !hecho; q(".tr-s").textContent = k === n - 1 ? "Empezar otra vez" : "Siguiente ▶";
    q(".mv-cuenta").textContent = "Trozo " + (k + 1) + " de " + n + (bien.size ? " · " + bien.size + (bien.size === 1 ? " acierto" : " aciertos") : "");
  }
  el.addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; const t = C.trozos[k];
    if (b.dataset.l) { dice = +b.dataset.l; if (t.va.length ? t.va.includes(dice) : dice === -1) bien.add(k); pinta(); q(".tr-s").focus({ preventScroll: true }); asoma(q(".mv-narr")); }
    else if (b.classList.contains("tr-s")) { if (k === n - 1) bien = new Set(); k = (k + 1) % n; dice = null; pinta(); } });
  pinta();
}
export default { render({ model, el }) { const C = lee(model, ["archivo", "trozos"]); carga(el, trae(C.archivo), D => { el.textContent = ""; monta(C, D, el); }); } };
