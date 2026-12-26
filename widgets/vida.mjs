// vida.mjs · Orden a orden, qué imágenes hay y qué contenedores, en marcha o parados (libro de Docker y Kubernetes · AC Institut)
// Los estados son los que dio «docker ps -a», «docker images» y «docker diff» después de cada orden. Los graba herramientas/graba_parte1.py.
// Directiva: {"titulo":"…","etiqueta":"…","idea":"…","archivo":"datos/parte1/primero.json","notas":["…",…]}  (una nota por paso, contando el inicial)
import { esc, lee, trae, carga, avanza } from "./base.mjs";
const CSS = `
.vi-t pre{ margin:0; padding:10px 12px; background:var(--fondo); border:0; border-radius:0; font:500 13px/1.55 var(--mono); color:var(--tinta); white-space:pre-wrap; overflow-wrap:anywhere; overflow:auto; height:12.4em; } .vi-t pre.tabla{ white-space:pre; } .vi-t pre b{ display:block; white-space:pre-wrap; font-weight:600; color:var(--acento); } @container (max-width:560px){ .vi-t pre{ height:16em; } } .vi-t pre .nada{ font-family:var(--texto); color:var(--banda); }
.vi-g{ display:grid; grid-template-columns:minmax(0,1fr) minmax(0,2fr); gap:16px; } @container (max-width:560px){ .vi-g{ grid-template-columns:minmax(0,1fr); gap:12px; } }
.vi-g h6{ margin:0 0 8px; font:700 14px/1.3 var(--titulo); } .vi-e{ display:grid; gap:8px; align-content:start; } .vi-e.cs{ grid-template-columns:repeat(auto-fill,minmax(150px,1fr)); min-height:var(--alto); } .vi-e.is{ min-height:var(--altoi); }
.vi-i{ background:var(--tinta); color:#fff; border-radius:6px; padding:9px 12px; font:600 14px/1.35 var(--mono); overflow-wrap:anywhere; } .vi-c{ border:2px solid var(--fila); border-radius:8px; padding:8px 10px; line-height:1.35; font-size:14px; color:var(--banda); } .vi-c b{ display:block; font:600 14px/1.35 var(--mono); color:var(--tinta); overflow-wrap:anywhere; } .vi-c.on{ border-color:var(--verde); background:var(--verdef); color:var(--verde); font-weight:700; } .vi-c span{ display:block; margin-top:5px; font:500 13px/1.3 var(--mono); color:var(--acento); }
.vi-nuevo{ box-shadow:0 0 0 3px var(--acento); } .vi-v{ color:var(--banda); font-size:14px; border:2px dashed var(--fila); border-radius:8px; padding:9px 12px; }
`;
const O = { imagen: "Aparece una imagen", nace: "Aparece un contenedor", arranca: "Hay uno más en marcha", para: "Hay uno menos en marcha", borra: "Desaparecen contenedores", nada: "Nada" };
function monta(C, D, el) {
  const P = D.pasos, marcha = p => p.contenedores.filter(c => c.marcha).length, tiene = (p, n) => p.contenedores.find(c => c.nombre === n);
  const pasa = k => { const a = P[k - 1], b = P[k], s = new Set(); if (b.imagenes.length > a.imagenes.length) s.add("imagen"); if (b.contenedores.some(c => !tiene(a, c.nombre))) s.add("nace"); if (a.contenedores.some(c => !tiene(b, c.nombre))) s.add("borra"); if (marcha(b) > marcha(a)) s.add("arranca"); if (marcha(b) < marcha(a)) s.add("para"); if (!s.size) s.add("nada"); return s; };
  const mc = Math.max(...P.map(p => p.contenedores.length)), mi = Math.max(...P.map(p => p.imagenes.length));
  avanza(el, C, "vida·" + C.archivo, { n: P.length, css: CSS, palabra: "Orden", dentro: '<div class="mv-caja vi-t"><div class="mv-barra"><span>Terminal</span><span>Docker ' + esc(D.docker) + '</span></div><pre tabindex="0"></pre></div><div class="vi-g" style="--alto:' + (Math.ceil(mc / 2) * 66) + "px;--altoi:" + (mi * 46) + 'px"><div><h6>Imágenes</h6><div class="vi-e is"></div></div><div><h6>Contenedores</h6><div class="vi-e cs"></div></div></div>',
    pinta: (q, k, tapado) => { const p = P[k], v = tapado ? P[k - 1] : p, a = k ? P[k - 1] : p, h = !tapado && k;
      q(".vi-t pre").innerHTML = !k ? '<span class="nada">Aún no has escrito nada.</span>' : "<b>$ " + esc(p.orden) + "</b>" + (tapado ? "…" : esc(p.sale)); q(".vi-t pre").classList.toggle("tabla", /^(CONTAINER ID|NAMES)/.test(p.sale)); q(".vi-t pre").scrollTo(0, 0);
      q(".is").innerHTML = v.imagenes.map(i => '<div class="vi-i' + (h && !a.imagenes.includes(i) ? " vi-nuevo" : "") + '">' + esc(i) + "</div>").join("") || '<p class="vi-v">Ninguna</p>';
      q(".cs").innerHTML = v.contenedores.map(c => { const o = tiene(a, c.nombre), n = h && (!o || o.marcha !== c.marcha); return '<div class="vi-c' + (c.marcha ? " on" : "") + (n ? " vi-nuevo" : "") + '"><b>' + esc(c.nombre) + "</b>" + (c.marcha ? "En marcha" : "Parado") + c.archivos.map(f => "<span>+ " + esc(f) + "</span>").join("") + "</div>"; }).join("") || '<p class="vi-v">Ninguno</p>'; },
    opciones: () => O, acierto: k => /^docker (ps|diff)/.test(P[k].orden) ? null : pasa(k), pregunta: k => "Escribes `" + P[k].orden + "`. ¿Qué cambia?" });
}
export default { render({ model, el }) { const C = lee(model, ["archivo"]); carga(el, trae(C.archivo), D => { el.textContent = ""; monta(C, D, el); }); } };
