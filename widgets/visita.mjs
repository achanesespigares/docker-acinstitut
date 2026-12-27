// visita.mjs · La web de la academia, para pasearse por ella sin instalarla (libro de Docker y Kubernetes · AC Institut)
// Las páginas son las que contestó el programa de programas/26, guardadas tal cual: están en datos/parte6/visita.json, y las graba herramientas/graba_parte6.py.
// Directiva: {"titulo":"…","etiqueta":"…","idea":"…","archivo":"datos/parte6/visita.json","notas":{"/":"…","/horario":"…","/boletin":"…","falta":"…","no_vale":"…","guardada":"…","despues":"…"}}
//   falta: un boletín con un examen sin nota; despues: ese boletín, con la nota ya guardada. Se puede guardar en todos los que les falte.
import { esc, md, lee, marco, trae, carga } from "./base.mjs";
const CSS = `
.vi-b{ display:flex; gap:10px; align-items:center; background:var(--tinta); color:#fff; padding:7px 12px; font:500 13.5px/1.3 var(--mono); } .vi-b::before{ content:"● ● ●"; font-size:9px; letter-spacing:2px; opacity:.55; white-space:nowrap; } .vi-b span{ overflow-wrap:anywhere; }
.vi-p{ padding:14px 16px 18px; min-height:21em; overflow-x:auto; } .vi-p h1{ font:700 21px/1.25 var(--texto); margin:4px 0 12px; color:var(--tinta); } .vi-p p{ margin:0 0 10px; } .vi-p table{ border-collapse:collapse; width:100%; margin:0; font-size:15px; display:table; } .vi-p tr{ background:none; } .vi-p th, .vi-p td{ text-align:left; padding:9px 12px 9px 0; border:0; border-bottom:1px solid var(--fila); vertical-align:baseline; background:none; color:var(--tinta); } .vi-p th{ font-weight:700; }
.vi-p a{ color:var(--acento); text-decoration:underline; display:inline-block; padding:3px 0; } .vi-f{ margin-top:16px; display:flex; flex-wrap:wrap; gap:8px; align-items:center; }
`;
function monta(C, D, el) {
  let ruta = "/", extra = ""; const hechas = new Set();
  const q = marco(el, C, CSS, '<p class="mv-narr" aria-live="polite"></p><div class="mv-caja"><div class="vi-b"><span></span></div><div class="vi-p"></div></div><div class="mv-fila"><button type="button" class="mv-b vi-i">Inicio</button><button type="button" class="mv-b vi-o">Empezar otra vez</button><button type="button" class="mv-b mv-proy" title="Pantalla completa, para clase">Proyectar</button></div>');
  function pinta() {
    const cambia = hechas.has(ruta) && D.despues[ruta], h = extra ? D[extra] : cambia || D.paginas[ruta], falta = !extra && h.includes("<form"), clase = "/" + ruta.split("/")[1];
    q(".vi-b span").textContent = "localhost:8080" + (extra ? "/nota" : ruta); q(".mv-narr").innerHTML = md(C.notas[extra || (falta ? "falta" : cambia ? "despues" : clase)] || "");
    q(".vi-p").innerHTML = "<p>" + '<a href="/">Academia</a></p>' + h.replace(/<form[\s\S]*?<\/form>/, m => '<div class="vi-f"><span>' + esc(m.replace(/<[^>]+>/g, "").replace(/:.*$/s, ":")) + '</span><button type="button" class="mv-b" data-g="guardada">Guardar un 8,0</button><button type="button" class="mv-b" data-g="no_vale">Guardar un 11</button></div>');
  }
  el.addEventListener("click", e => { const a = e.target.closest(".vi-p a, button"); if (!a) return;
    if (a.dataset.g) { extra = a.dataset.g; if (extra === "guardada") hechas.add(ruta); } else if (a.classList.contains("vi-i")) { ruta = "/"; extra = ""; } else if (a.classList.contains("vi-o")) { ruta = "/"; extra = ""; hechas.clear(); } else if (a.hasAttribute("href")) { e.preventDefault(); const r = decodeURIComponent(a.getAttribute("href")); if (D.paginas[r]) { ruta = r; extra = ""; } } else return;
    pinta(); });
  pinta();
}
export default { render({ model, el }) { const C = lee(model, ["archivo"]); carga(el, trae(C.archivo), D => { el.textContent = ""; monta(C, D, el); }); } };
