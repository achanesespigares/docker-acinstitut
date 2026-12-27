// prueba.mjs · Eliges cómo lo montas, dices si funcionará y ves lo que contestó y dónde se corta el camino (libro de Docker y Kubernetes · AC Institut)
// Todas las combinaciones se han ejecutado de verdad: están en «casos» del archivo, y las graban herramientas/graba_parte3.py, graba_parte4.py y graba_parte5.py.
// Directiva: {"titulo":"…","etiqueta":"…","idea":"…","archivo":"datos/parte3/puertos.json","ejes":[{"nombre":"…","opciones":{"nada":"sin -p"}}],"tramos":["…",…],
//   "pregunta":"¿Se abre?","si":"Se abre","no":"No se abre","casos":[["bien/*/tu",null,"nota"],["nada/*/*",1,"nota"]]}   caso: patrón, en qué tramo se corta (null, en ninguno) y nota; vale el primero que encaja
import { esc, md, lee, marco, trae, carga } from "./base.mjs";
const CSS = `
.pr-e{ display:grid; gap:10px; } .pr-e > div{ display:grid; grid-template-columns:minmax(0,11em) minmax(0,1fr); gap:6px 12px; align-items:center; } .pr-e b{ font:700 14px/1.3 var(--titulo); } .pr-e .mv-b{ border-radius:6px; font:600 13.5px/1.25 var(--titulo); min-height:44px; padding:8px 12px; } .pr-e .mv-b.co{ font-family:var(--mono); } @container (max-width:560px){ .pr-e > div{ grid-template-columns:minmax(0,1fr); } }
.pr-t pre{ margin:0; padding:10px 12px; background:var(--fondo); border:0; border-radius:0; font:500 13px/1.55 var(--mono); color:var(--tinta); white-space:pre-wrap; overflow-wrap:anywhere; min-height:8.4em; } .pr-t pre b{ font-weight:600; color:var(--acento); } .pr-t.si pre{ background:var(--verdef); } .pr-t.no pre{ background:var(--rosa); }
.pr-c{ list-style:none; margin:0; padding:0; display:flex; gap:26px; } .pr-c:empty{ display:none; } .pr-c li{ position:relative; flex:1; margin:0; border:2px solid var(--fila); border-radius:8px; padding:10px 8px; text-align:center; font:600 13px/1.3 var(--titulo); color:var(--banda); display:grid; place-items:center; min-height:4.6em; } .pr-c li + li::before{ content:"→"; position:absolute; left:-23px; top:50%; transform:translateY(-50%); color:var(--banda); font-size:17px; }
.pr-c .pasa{ border-color:var(--verde); background:var(--verdef); color:var(--verde); } .pr-c .corta{ border-color:var(--acento); background:var(--rosa); color:var(--acento); } .pr-c .corta::after{ content:"Se corta aquí"; display:block; font-size:12px; font-weight:700; margin-top:3px; }
@container (max-width:560px){ .pr-c{ flex-direction:column; gap:20px; } .pr-c li{ min-height:0; } .pr-c li + li::before{ content:"↓"; left:50%; top:-20px; transform:translateX(-50%); } }
.pr-d{ display:flex; gap:8px; flex-wrap:wrap; min-height:44px; align-items:center; } .pr-d .mv-b{ border-radius:6px; min-height:44px; }
`;
function monta(C, D, el) {
  const E = C.ejes, claves = E.map(e => Object.keys(e.opciones)), R = new Map(); let s = claves.map(c => c[0]);
  const encaja = (p, k) => p.split("/").every((x, i) => x === "*" || x === k.split("/")[i]), caso = k => C.casos.find(c => encaja(c[0], k)) || [k, null, ""], ok = x => x.abre ?? x.contesta ?? x.puede ?? x.publica ?? x.consigue ?? x.quien !== "nadie", buena = x => C.respuestas ? x.quien : ok(x) ? "1" : "0", RS = C.respuestas || { 1: C.si, 0: C.no };
  const q = marco(el, C, CSS, '<div class="pr-e">' + E.map((e, i) => '<div><b>' + esc(e.nombre) + '</b><span class="mv-fila" role="group" aria-label="' + esc(e.nombre) + '">' + Object.entries(e.opciones).map(([k, t]) => '<button type="button" class="mv-b' + (t.startsWith("`") ? " co" : "") + '" data-e="' + i + '" data-k="' + k + '">' + esc(t.replace(/`/g, "")) + "</button>").join("") + "</span></div>").join("") + '</div><p class="mv-narr" aria-live="polite"></p><div class="pr-d"></div><div class="mv-caja pr-t"><div class="mv-barra"><span>Terminal</span><span>' + esc(C.motor === "kubernetes" ? "Kubernetes " + D.kubernetes : "Docker " + D.docker) + '</span></div><pre></pre></div><ol class="pr-c">' + C.tramos.map(t => "<li><span>" + esc(t) + "</span></li>").join("") + '</ol><div class="mv-fila"><button type="button" class="mv-b mv-proy" title="Pantalla completa, para clase">Proyectar</button><span class="mv-cuenta"></span></div>');
  function pinta() {
    const k = s.join("/"), x = D.casos[k], v = R.has(k), [, corte, nota] = caso(k), bien = R.get(k) === buena(x);
    el.querySelectorAll("[data-e]").forEach(b => b.setAttribute("aria-pressed", String(s[+b.dataset.e] === b.dataset.k)));
    q(".mv-narr").innerHTML = md(v ? (bien ? "**Justo.** " : "**Casi.** ") + nota : "**Dilo tú.** " + C.pregunta);
    q(".pr-d").innerHTML = v ? '<span class="mv-cuenta">Cambia una opción y prueba otra vez.</span>' : Object.entries(RS).sort(([a], [b]) => C.respuestas ? 0 : b - a).map(([r, z]) => '<button type="button" class="mv-b" data-r="' + r + '">' + esc(z) + "</button>").join("");
    q(".pr-t").className = "mv-caja pr-t " + (v ? ok(x) ? "si" : "no" : ""); q(".pr-t pre").innerHTML = "<b>$ " + esc(x.orden) + "</b>\n" + (x.pide ? "<b>$ " + esc(x.pide) + "</b>\n" : "") + (v ? esc(x.sale) : "…");
    el.querySelectorAll(".pr-c li").forEach((l, i) => { l.className = !v ? "" : corte === null || i < corte ? "pasa" : i === corte ? "corta" : ""; });
    const n = [...R].filter(([c, r]) => r === buena(D.casos[c])).length; el.querySelector(".mv-fila:last-child .mv-cuenta").textContent = R.size ? n + (n === 1 ? " acierto" : " aciertos") + " de " + R.size : Object.keys(D.casos).length + " combinaciones";
  }
  el.addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; if (b.dataset.e) { s[+b.dataset.e] = b.dataset.k; pinta(); } else if (b.dataset.r) { R.set(s.join("/"), b.dataset.r); pinta(); } });
  pinta();
}
export default { render({ model, el }) { const C = lee(model, ["archivo", "ejes", "tramos", "pregunta", "si", "no", "respuestas", "motor", "casos"]); carga(el, trae(C.archivo), D => { el.textContent = ""; monta(C, D, el); }); } };
