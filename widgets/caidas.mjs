// caidas.mjs · El mismo accidente con docker run, con Compose y con Kubernetes: cuánto rato deja de contestar (libro de Docker y Kubernetes · AC Institut)
// Se preguntó a la página diez veces por segundo y se provocó cada accidente de verdad. Lo graba herramientas/graba_parte5.py.
// Directiva: {"titulo":"…","etiqueta":"…","idea":"…","archivo":"datos/parte5/caidas.json","sistemas":{"docker":"docker run"},"accidentes":{"programa":"El programa se cae"},"notas":{"docker/programa":["vuelves","nota"]}}
//   el primer dato de cada nota es la respuesta buena: "nada" (no se nota), "rato" (falla un rato y vuelve sola) o "vuelves" (no vuelve hasta que lo arreglas tú)
import { esc, md, lee, marco, trae, carga } from "./base.mjs";
const CSS = `
.ca-e{ display:grid; gap:10px; } .ca-e > div{ display:grid; grid-template-columns:minmax(0,8em) minmax(0,1fr); gap:6px 12px; align-items:center; } .ca-e b{ font:700 14px/1.3 var(--titulo); } .ca-e .mv-b, .ca-d .mv-b{ border-radius:6px; font:600 13.5px/1.25 var(--titulo); min-height:44px; padding:8px 12px; } @container (max-width:560px){ .ca-e > div{ grid-template-columns:minmax(0,1fr); } }
.ca-d{ display:flex; gap:8px; flex-wrap:wrap; min-height:44px; align-items:center; } .ca-g h6{ margin:0 0 6px; font:700 14px/1.3 var(--titulo); display:flex; justify-content:space-between; gap:10px; flex-wrap:wrap; } .ca-g h6 span{ font:500 13px/1.4 var(--texto); color:var(--sub); }
.ca-v{ display:flex; gap:1px; height:72px; background:var(--fondo); border-radius:4px; overflow:hidden; align-items:stretch; } .ca-v i{ flex:1; display:flex; flex-direction:column; justify-content:flex-end; min-width:0; } .ca-v i u{ display:block; background:var(--verde); } .ca-v i s{ display:block; background:repeating-linear-gradient(135deg,var(--acento) 0 4px,#b4576d 4px 8px); }
.ca-x{ position:relative; height:36px; margin-top:4px; font:500 12.5px/1 var(--mono); color:var(--banda); } .ca-x span{ position:absolute; top:0; transform:translateX(-50%); } .ca-x span:first-child{ transform:none; } .ca-x span.fin{ transform:translateX(-100%); } .ca-x b{ position:absolute; top:17px; transform:translateX(-.42em); font:700 12.5px/1.2 var(--titulo); color:var(--acento); white-space:nowrap; } .ca-x b::before{ content:"▲ "; }
.ca-q{ display:flex; flex-wrap:wrap; gap:6px 18px; font-size:13.5px; color:var(--sub); } .ca-q span{ display:flex; align-items:center; gap:7px; } .ca-q i{ width:22px; height:14px; border-radius:3px; flex:none; }
`;
const R3 = { nada: "No se nota", rato: "Falla un rato y vuelve sola", vuelves: "No vuelve hasta que la arregles tú" };
function monta(C, D, el) {
  const S = Object.keys(C.sistemas), A = Object.keys(C.accidentes), R = new Map(); let s = S[0], a = A[0];
  const grupo = (n, k, o) => "<div><b>" + n + '</b><span class="mv-fila" role="group" aria-label="' + n + '">' + Object.entries(o).map(([c, t]) => '<button type="button" class="mv-b" data-' + k + '="' + c + '">' + esc(t) + "</button>").join("") + "</span></div>";
  const q = marco(el, C, CSS, '<div class="ca-e">' + grupo("Lo cuida", "s", C.sistemas) + grupo("El accidente", "a", C.accidentes) + '</div><p class="mv-narr" aria-live="polite"></p><div class="ca-d"></div><div class="ca-g"><h6>¿Contesta la página?<span></span></h6><div class="ca-v" role="img"></div><div class="ca-x"></div></div><p class="ca-q"><span><i style="background:var(--verde)"></i>contesta</span><span><i style="background:repeating-linear-gradient(135deg,var(--acento) 0 4px,#b4576d 4px 8px)"></i>no contesta, o tarda más de 2 s</span></p><div class="mv-fila"><button type="button" class="mv-b mv-proy" title="Pantalla completa, para clase">Proyectar</button><span class="mv-cuenta ca-c"></span></div>');
  function pinta() {
    const k = s + "/" + a, x = D.casos[k], [buena, nota] = C.notas[k], ve = R.has(k), m = x.malas, seg = x.trozos.length / 2, pc = t => t / seg * 100 + "%";
    el.querySelectorAll("[data-s]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.s === s))); el.querySelectorAll("[data-a]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.a === a)));
    q(".mv-narr").innerHTML = md(ve ? (R.get(k) === buena ? "**Justo.** " : "**Casi.** ") + nota : "**Dilo tú.** ¿Qué verá quien está usando la página?");
    q(".ca-d").innerHTML = ve ? '<span class="mv-cuenta">Cambia algo y prueba otra vez.</span>' : Object.entries(R3).map(([c, t]) => '<button type="button" class="mv-b" data-r="' + c + '">' + t + "</button>").join("");
    const dice = !m.cuantas ? "Ha contestado las " + m.de + " veces" : "Ha fallado " + m.cuantas + " de " + m.de + " veces"; q(".ca-g h6 span").textContent = ve ? dice : "Se pregunta 10 veces por segundo"; q(".ca-v").setAttribute("aria-label", ve ? dice : "Todavía sin contestar");
    q(".ca-v").innerHTML = x.trozos.map((t, i) => { if (!ve && i >= D.cuando * 2) return "<i></i>"; const mal = t.mal || 0, tot = Object.values(t).reduce((p, n) => p + n, 0) || 1; return "<i>" + (mal ? '<s style="height:' + mal / tot * 100 + '%"></s>' : "") + (mal < tot ? '<u style="height:' + (1 - mal / tot) * 100 + '%"></u>' : "") + "</i>"; }).join("");
    const paso = seg > 60 ? 20 : 10; q(".ca-x").innerHTML = Array.from({ length: Math.floor(seg / paso) + 1 }, (_, i) => i * paso).map(t => "<span" + (t === seg ? ' class="fin"' : "") + ' style="left:' + pc(t) + '">' + t + (t ? "" : " s") + "</span>").join("") + '<b style="left:' + pc(D.cuando) + '">el accidente</b>';
    const n = [...R].filter(([c, r]) => r === C.notas[c][0]).length; q(".ca-c").textContent = R.size ? n + (n === 1 ? " acierto" : " aciertos") + " de " + R.size : S.length * A.length + " accidentes";
  }
  el.addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; if (b.dataset.s) { s = b.dataset.s; pinta(); } else if (b.dataset.a) { a = b.dataset.a; pinta(); } else if (b.dataset.r) { R.set(s + "/" + a, b.dataset.r); pinta(); } });
  pinta();
}
export default { render({ model, el }) { const C = lee(model, ["archivo", "sistemas", "accidentes"]); carga(el, trae(C.archivo), D => { el.textContent = ""; monta(C, D, el); }); } };
