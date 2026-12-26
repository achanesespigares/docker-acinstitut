// conjunto.mjs · Orden a orden, qué piezas del proyecto siguen siendo las mismas y cuáles son nuevas (libro de Docker y Kubernetes · AC Institut)
// Una pieza es la misma si conserva su identificador (el volumen, su fecha de creación). Lo graba herramientas/graba_parte4.py.
// Directiva: {"titulo":"…","etiqueta":"…","idea":"…","archivo":"datos/parte4/compose.json","notas":["…",…]}  (una nota por paso, contando el inicial)
import { esc, lee, trae, carga, avanza } from "./base.mjs";
const CSS = `
.co-t pre{ margin:0; padding:10px 12px; background:var(--fondo); border:0; border-radius:0; font:500 13px/1.55 var(--mono); color:var(--tinta); white-space:pre-wrap; overflow-wrap:anywhere; min-height:10.4em; } .co-t pre b{ display:block; font-weight:600; color:var(--acento); } .co-t pre i{ display:block; font:italic 400 14px/1.5 var(--texto); color:var(--sub); } .co-t .vacio{ font-family:var(--texto); color:var(--banda); } @container (max-width:560px){ .co-t pre{ min-height:13.6em; } }
.co-p{ list-style:none; margin:0; padding:0; display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:10px; } @container (max-width:560px){ .co-p{ grid-template-columns:repeat(2,minmax(0,1fr)); } }
.co-p li{ margin:0; border:2px solid var(--verde); background:var(--verdef); border-radius:8px; padding:10px 12px; font:600 13px/1.35 var(--titulo); color:var(--verde); min-height:5.6em; } .co-p li b{ display:block; font:700 14.5px/1.3 var(--titulo); color:var(--tinta); } .co-p li small{ display:block; font:400 13px/1.3 var(--texto); color:var(--sub); } .co-p .no{ border:2px dashed var(--fila); background:#fff; color:var(--banda); } .co-p .nueva{ border-color:var(--acento); background:var(--rosa); color:var(--acento); } .co-p .fuera{ border:2px dashed var(--acento); background:#fff; color:var(--acento); }
.co-w{ display:grid; grid-template-columns:auto minmax(0,1fr); gap:2px 12px; align-items:baseline; border:2px solid var(--tinta); border-radius:8px; padding:10px 14px; } .co-w span{ font:600 13px/1.3 var(--mono); color:var(--banda); } .co-w b{ font:600 15px/1.4 var(--mono); }
`;
const PZ = { db: ["db", "la base de datos"], web: ["web", "la página"], red: ["La red", "academia_default"], volumen: ["El volumen", "academia_datos"] };
function monta(C, D, el) {
  const P = D.pasos, cambia = k => { const s = Object.keys(PZ).filter(z => P[k][z] !== P[k - 1][z]); return new Set(s.length ? s : ["nada"]); };
  avanza(el, C, "conjunto·" + C.archivo, { n: P.length, css: CSS, palabra: "Orden", dentro: '<div class="mv-caja co-t"><div class="mv-barra"><span>Terminal</span><span>Compose ' + esc(D.compose) + '</span></div><pre></pre></div><ul class="co-p"></ul><div class="co-w"><span>localhost:8080</span><b></b></div>',
    pinta: (q, k, tapado) => { const p = P[k], v = tapado ? P[k - 1] : p, a = tapado || !k ? v : P[k - 1];
      q(".co-t pre").innerHTML = !k ? '<span class="vacio">Solo tienes la carpeta. No hay nada en marcha.</span>' : (p.antes ? "<i>✎ " + esc(p.antes.replace(/`/g, "")) + "</i>" : "") + "<b>$ " + esc(p.orden) + "</b>" + (tapado ? "…" : esc(p.sale));
      q(".co-p").innerHTML = Object.entries(PZ).map(([z, [n, d]]) => { const hay = v[z], era = a[z]; return '<li class="' + (!hay ? era ? "fuera" : "no" : hay === era ? "" : "nueva") + '"><b>' + n + "</b><small>" + d + "</small>" + (!hay ? era ? "Ya no está" : "No está" : hay === era ? tapado ? "Está" : k ? z === "volumen" ? "El mismo" : "La misma" : "Está" : era ? "Otra en su lugar" : z === "volumen" ? "Nuevo" : "Nueva") + "</li>"; }).join("");
      q(".co-w b").textContent = tapado ? "…" : v.pagina || "No contesta nadie"; },
    opciones: () => ({ db: "El contenedor db", web: "El contenedor web", red: "La red", volumen: "El volumen", nada: "Ninguna" }), acierto: cambia, pregunta: k => (P[k].antes ? P[k].antes + ". " : "") + "Escribes `" + (P[k].orden.length > 60 ? P[k].orden.split(" -c ")[0] + " …" : P[k].orden) + "`. ¿Qué piezas cambian?" });
}
export default { render({ model, el }) { const C = lee(model, ["archivo"]); carga(el, trae(C.archivo), D => { el.textContent = ""; monta(C, D, el); }); } };
