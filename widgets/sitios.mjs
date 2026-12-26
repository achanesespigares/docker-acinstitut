// sitios.mjs · La misma orden de tres maneras, y quién se acuerda de lo anterior (libro de Docker y Kubernetes · AC Institut)
// Cada orden se ha ejecutado de verdad: está en datos/parte3/sitios.json y lo graba herramientas/graba_parte3.py.
// Directiva: {"titulo":"…","etiqueta":"…","idea":"…","notas":["…",…]}  (una nota por paso, contando el inicial)
import { esc, lee, trae, carga, avanza } from "./base.mjs";
const CSS = `
.si-a{ font:600 13.5px/1.5 var(--mono); color:var(--acento); min-height:1.5em; overflow-wrap:anywhere; } .si-g{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:12px; } @container (max-width:640px){ .si-g{ grid-template-columns:minmax(0,1fr); } }
.si-c{ border:2px solid var(--fila); border-radius:8px; padding:12px; display:flex; flex-direction:column; gap:8px; min-height:15.5em; } @container (max-width:640px){ .si-c{ min-height:10.5em; } } .si-c.ok{ border-color:var(--verde); } .si-c h6{ margin:0; font:700 15px/1.3 var(--titulo); } .mv .si-c code{ background:var(--fondo); padding:6px 8px; font:500 12.5px/1.5 var(--mono); overflow-wrap:anywhere; color:var(--acento); min-height:3.6em; }
.si-n{ font:700 15px/1.3 var(--titulo); } .si-l{ display:flex; flex-wrap:wrap; gap:6px; } .si-l span{ font:500 13px/1.3 var(--mono); padding:5px 9px; border-radius:5px; background:var(--verdef); color:var(--verde); } .si-l .hoy{ background:var(--tinta); color:#fff; } .si-v{ color:var(--banda); font-size:14px; }
`;
const M = { nada: "Sin nada", volumen: "Con un volumen", carpeta: "Con una carpeta tuya" };
function monta(C, D, el) {
  const P = D.pasos, lista = (k, m) => P[k].maneras[m].sale.split(": ")[1].split(", "), id = m => "m-" + m;
  avanza(el, C, "sitios", { n: P.length, css: CSS, palabra: "Paso", dentro: '<p class="si-a"></p><div class="si-g">' + Object.entries(M).map(([m, t]) => '<div class="si-c" data-m="' + m + '"><h6>' + t + '</h6><code></code><div class="si-r" style="display:grid;gap:8px"></div></div>').join("") + "</div>",
    pinta: (q, k, tapado) => { const p = P[k]; q(".si-a").textContent = p.antes ? "Antes: $ " + p.antes : "";
      for (const m of Object.keys(M)) { const c = q('[data-m="' + m + '"]'), x = p.maneras[m]; c.querySelector("code").textContent = x ? "$ " + x.orden : "$ …"; const L = x && !tapado ? lista(k, m) : [];
        c.classList.toggle("ok", L.length > 1); c.querySelector(".si-r").innerHTML = !x ? '<span class="si-v">Libreta por estrenar</span>' : tapado ? '<span class="si-n">¿?</span>' : '<span class="si-n">' + L.length + (L.length === 1 ? " nota" : " notas") + '</span><div class="si-l">' + L.map((n, i) => '<span class="' + (i === L.length - 1 ? "hoy" : "") + '">' + esc(n) + "</span>").join("") + "</div>"; } },
    opciones: () => Object.fromEntries(Object.entries(M).map(([m, t]) => [id(m), t])), acierto: k => k < 2 ? null : new Set(Object.keys(M).filter(m => lista(k, m).length > 1).map(id)), pregunta: k => (P[k].antes ? "Primero escribes `" + P[k].antes + "`. " : "") + "Ahora apuntas a " + P[k].quien + ". ¿Dónde siguen las notas de antes?" });
}
export default { render({ model, el }) { const C = lee(model, []); carga(el, trae("datos/parte3/sitios.json"), D => { el.textContent = ""; monta(C, D, el); }); } };
