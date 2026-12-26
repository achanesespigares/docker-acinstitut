// pila.mjs · Una imagen, lámina a lámina, con lo que pesa cada una (libro de Docker y Kubernetes · AC Institut)
// Los pesos son los que da «docker history» (datos/capas/*.json, los graba herramientas/graba.py). La altura crece con el peso, pero no en proporción: una lámina de 8 kB no se vería.
// Directiva: {"titulo":"…","etiqueta":"…","idea":"…","modo":"crece"|"borra"|"comparte","notas":["…",…]}
import { esc, lee, trae, carga, avanza } from "./base.mjs";
const CSS = `
.pl-g{ display:grid; grid-template-columns:repeat(var(--n),minmax(0,1fr)); gap:16px; align-items:end; } @container (max-width:560px){ .pl-g{ gap:10px; } }
.pl{ display:flex; flex-direction:column; min-width:0; } .pl h6{ order:3; margin:8px 0 0; font:700 14px/1.3 var(--titulo); text-align:center; } .pl p{ order:4; text-align:center; font:700 20px/1.3 var(--titulo); color:var(--acento); font-variant-numeric:tabular-nums; }
.pl-t{ display:flex; flex-direction:column-reverse; gap:4px; justify-content:flex-start; min-height:var(--alto); }
.pl-l{ flex:none; border:2px solid var(--tinta); border-radius:6px; background:#fff; padding:2px 10px; display:flex; justify-content:space-between; align-items:center; gap:10px; font-size:13.5px; line-height:1.25; min-width:0; } .pl-l code{ background:none; padding:0; font-size:13px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; min-width:0; } .pl-l b{ flex:none; font:600 13px/1.2 var(--titulo); font-variant-numeric:tabular-nums; }
.pl-l.base{ background:var(--tinta); color:#fff; } .pl-l.va{ background:var(--acento); border-color:var(--acento); color:#fff; } .pl-l.nada{ border-style:dashed; border-color:var(--filete); color:var(--banda); } .pl-l.va.nada{ background:#fff; border-color:var(--acento); color:var(--tinta); } .pl-l.comun{ background:var(--verdef); border-color:var(--verde); }
@container (max-width:560px){ .pl-l{ flex-direction:column; align-items:flex-start; justify-content:center; gap:1px; padding:3px 8px; } .pl-l code{ max-width:100%; } .pl-l.baja{ min-height:44px; } }
`;
const pesa = b => b >= 1e6 ? Math.round(b / 1e6) + " MB" : b >= 1000 ? Math.round(b / 1000) + " kB" : b + " B";
const alto = b => b >= 1e6 ? Math.round(24 + Math.sqrt(b / 1e6) * 6) : 30;
const lam = (o, b, c = "", corto) => '<div class="pl-l ' + c + (b < 1e6 ? " baja" : "") + '" style="height:' + alto(b) + 'px" title="' + esc(o) + '"><code>' + esc(corto || o) + "</code><b>" + pesa(b) + "</b></div>";
const pila = (n, ls, t) => '<div class="pl"><div class="pl-t">' + ls.join("") + "</div><h6>" + n + "</h6><p>" + t + "</p></div>";
const breve = l => l.startsWith("FROM") ? "Python" : l.startsWith("WORKDIR") ? "/app" : l.includes("requirements.txt .") ? "la lista" : l.startsWith("RUN pip") ? "pandas" : l.startsWith("CMD") ? "CMD" : l;   // con tres pilas, la línea entera no cabe
const suma = l => l.reduce((a, x) => a + x.bytes, 0);
function monta(C, R, B, el) {
  const base = R.base, H = n => (c => c.reduce((a, b) => a + b + 4, 0))(n.map(alto)); let n, pinta, extra = {}, col = 1, alt;
  if (C.modo === "crece") { const L = R["receta-2"].capas, T = R["receta-2"].receta; n = L.length + 1; alt = H([base, ...L.map(x => x.bytes)]);
    pinta = (q, k) => { q(".pl-g").innerHTML = pila("La imagen", [lam(T[0], base, "base" + (k ? "" : " va")), ...L.slice(0, k).map((x, i) => lam(T[i + 1], x.bytes, (i === k - 1 ? "va " : "") + (x.bytes ? "" : "nada")))], pesa(base + suma(L.slice(0, k)))); }; }
  if (C.modo === "borra") { col = 2; n = 4; const A = B["borrar-2"], Z = B["borrar-1"], t = "FROM python:3.14-slim"; alt = H([base, ...A.capas.map(x => x.bytes)]);
    pinta = (q, k, tap) => { const i = tap ? k - 1 : k, a = A.capas.slice(0, Math.min(i, 2)), z = i >= 2 ? Z.capas : []; q(".pl-g").innerHTML = pila("En dos líneas", [lam(t, base, "base"), ...a.map((x, j) => lam(A.receta[j + 1], x.bytes, j === i - 1 ? "va" : "", ["traer datos.zip", "rm datos.zip"][j]))], pesa(A.base + suma(a))) + pila("En una línea", [lam(t, base, "base"), ...z.map(x => lam(Z.receta[1], x.bytes, i === 2 ? "va" : "", "traer && rm"))], pesa(Z.base + suma(z))); };
    extra = { opciones: () => ({ baja: "La imagen vuelve a pesar " + pesa(A.base), igual: "La imagen sigue pesando " + pesa(A.base + A.capas[0].bytes) }), acierto: k => k === 2 ? new Set(["igual"]) : null, pregunta: () => "La segunda línea borra el archivo de 50 MB. ¿Qué pasa con la imagen de la izquierda?" }; }
  if (C.modo === "comparte") { col = 3; n = 3; const c = R["receta-1"].capas, d = R["receta-2"].capas, T = R["receta-1"].receta, U = R["receta-2"].receta, s = pesa; alt = H([base, 8000, ...c.slice(1).map(x => x.bytes), ...d.slice(1).map(x => x.bytes)]) + 0;
    const una = (n, L, T, k) => pila(n, [lam(T[0], base, k > 1 ? "comun" : "base", breve(T[0])), ...L.map((x, i) => lam(T[i + 1], x.bytes, x.bytes ? (k > 1 && i === 0 ? "comun" : "") : "nada", breve(T[i + 1])))], s(base + suma(L)));
    pinta = (q, k) => { q(".pl-g").innerHTML = una("Receta 1", c, T, k) + (k ? una("Receta 2", d, U, k) : pila("Receta 2", [], "—")) + (k > 1 ? pila("En tu disco", [lam(T[0], base, "comun", breve(T[0])), lam(T[1], c[0].bytes, "comun", breve(T[1])), ...c.slice(1).filter(x => x.bytes).map((x, i) => lam(T[i + 2], x.bytes, "", breve(T[i + 2]))), ...d.slice(1).filter(x => x.bytes).map((x, i) => lam(U[i + 2], x.bytes, "", breve(U[i + 2])))], s(base + suma(c) + suma(d.slice(1)))) : pila("En tu disco", [], "—")); }; }
  avanza(el, C, C.modo + "·" + C.etiqueta, { n, css: CSS, dentro: '<div class="pl-g" style="--n:' + col + ";--alto:" + alt + 'px"></div>', pinta, ...extra });
}
export default { render({ model, el }) { const C = lee(model, ["modo"]); carga(el, Promise.all([trae("datos/capas/recetas.json"), trae("datos/capas/borrar.json")]), ([R, B]) => { el.textContent = ""; monta(C, R, B, el); }); } };
