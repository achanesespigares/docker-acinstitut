#!/usr/bin/env python3
"""Pone en marcha la academia (programas/26) con Compose y con Kubernetes, le provoca accidentes y lo guarda en datos/parte6/*.json.

    DOCKER_NORA=unix:///ruta/al/otro.sock python3 herramientas/graba_parte6.py [arranca] [lineas] [copia] [visita] [ejercicios26] [monta] [kube] [caidas] [ejercicios] [copia27]

Usa las funciones y las variables de graba_parte5.py (están explicadas allí). Además:
DOCKER_BUILD_MAS, como en graba.py. BASE_PYTHON es una orden que se ejecuta después de descargar las imágenes, por si la de Python necesita algo para salir a internet desde aquí.
"""
import difflib, http.client, json, os, pathlib, re, shlex, shutil, subprocess, sys, tempfile, time
import yaml
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import graba_parte5 as g5
from graba_parte5 import C, NORA, P, R, corre, d, espera, k, malas, pods, quietos, trozos
SAL = R / "datos/parte6"; A = P / "26"; CLAVE = "azul-42-inventada"; MAS = shlex.split(os.environ.get("DOCKER_BUILD_MAS", ""))
def guarda(n, x): SAL.mkdir(parents=True, exist_ok=True); (SAL / f"{n}.json").write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", "utf-8"); print(n, flush=True)
DV = lambda: dict(docker=d("version --format '{{.Server.Version}}'")[0], compose=d("compose version --short")[0])
def una(host="127.0.0.1", puerto=8080, ruta="/boletin/Nora", tope=2, cab={}):      # como la de la parte 5, con la página de la academia: vale si trae el boletín
    try: c = http.client.HTTPConnection(host, puerto, timeout=tope); c.request("GET", ruta, headers=cab); r = c.getresponse(); t = r.read().decode(); m = re.search(r"Versión (\d+) · te atiende (\S+)<", t); return (int(m[1]), m[2]) if m and r.status == 200 else (None, str(r.status))
    except TimeoutError: return None, "tarda"
    except (http.client.RemoteDisconnected, ConnectionResetError): return None, "corta"
    except OSError: return None, "nadie"
g5.una = una
def pide(u, *o): return corre(["curl", "-sS", "--noproxy", "*", "-m", "6", *o, u])[0]
def texto(h): h = h[h.index("<h1>"):] if "<h1>" in h else h; h = re.sub(r"</(tr|p|h1|table|form)>", "\n", h); h = re.sub(r"</t[hd]>", "  ", h); return re.sub(r"\n\s*\n+", "\n", __import__("html").unescape(re.sub(r"<[^>]+>", "", h))).strip()
def media(p): m = re.search(r"Matemáticas</td><td>\d+</td><td>\d+</td><td>([\d,]+)", pide(f"http://localhost:{p}/boletin/Nora")); return m[1] if m else ""
class Academia:
    """Una copia de programas/26 en una carpeta temporal, con su clave, y Compose apuntando a ella."""
    def __init__(s, h="", puerto=8080):
        s.t = tempfile.TemporaryDirectory(); s.c = pathlib.Path(s.t.name) / "academia"; shutil.copytree(A, s.c); s.h, s.p = h, puerto; (s.c / "clave.txt").write_text(CLAVE + "\n"); os.chmod(s.t.name, 0o755); s.y = s.c / "compose.yaml"; s.y.write_text(s.y.read_text().replace(":8080:", f":{puerto}:")); s.bien = s.y.read_text()
        a = dict(x.split("=", 1) for f, x in zip(MAS, MAS[1:]) if f == "--build-arg"); (pathlib.Path(s.t.name) / "red.yaml").write_text(yaml.safe_dump({"services": {"web": {"build": {"network": "host", "args": a}}}}))
    def __call__(s, *o, **x): return d(["compose", "--project-directory", str(s.c), "-f", str(s.y), *(["-f", s.t.name + "/red.yaml"] if MAS else []), *o], s.h, **x)
    def cambia(s, a, b, n=1): t = s.bien; assert a in t, a; s.y.write_text(t.replace(a, b, n))
def limpio(s): return "\n".join(l.strip() for l in s.splitlines() if l.strip() and not re.search(r" (Creating|Starting|Stopping|Removing|Building|Recreate|Created|Stopped|Waiting|Started|Removed|Built|Recreated)\s*$", l) and not l.startswith("#"))
def version(v, h=""):
    with tempfile.TemporaryDirectory() as t: c = pathlib.Path(t) / "web"; shutil.copytree(A / "web", c); w = c / "web.py"; w.write_text(w.read_text().replace("VERSION = 1", f"VERSION = {v}")); s, e = d(["build", "-q", *MAS, "-t", f"academia:{v}", str(c)], h); assert not e, s

def arranca():
    """El ordenador de Nora, sin ninguna imagen: qué se tarda y si sale lo mismo que en el tuyo."""
    n, y = Academia(NORA, 8081), Academia(); [z("down", "-v") for z in (n, y)]; out = DV(); I = ("postgres:19-alpine", "python:3.14-slim", "academia:1")
    corre(["sh", "-c", f"docker -H {NORA} images -q | sort -u | xargs -r docker -H {NORA} rmi -f"]); d("builder prune -af", NORA); out["antes"] = len(d("images -q", NORA)[0].split())
    def cuanto(*f): t = time.time(); [(lambda r: (_ for _ in ()).throw(SystemExit(r[0])) if r[1] else 0)(x()) for x in f]; return round(time.time() - t, 1)
    out["descargar"] = cuanto(*[lambda i=i: d(["pull", "-q", i], NORA) for i in I[:2]]); corre(["sh", "-c", os.environ.get("BASE_PYTHON", "true")]); out["construir"] = cuanto(lambda: n("build")); out["arrancar"] = cuanto(lambda: n("up", "-d", "--wait"))
    out["ps"] = n("ps", "--format", "table {{.Service}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}")[0]; y("build"); s, e = y("up", "-d", "--wait"); assert not e, s
    quita = lambda h: re.sub(r"te atiende \S+<", "te atiende …<", h); rutas = ["/", "/horario/2A", "/horario/2B", *(f"/boletin/{x}" for x in ("Aisha", "Elena", "Hugo", "Iker", "Marc", "Nora", "Pau"))]; out["paginas"] = {r: quita(pide("http://localhost:8080" + r)) == quita(pide("http://localhost:8081" + r)) for r in rutas}
    out["inicio"] = texto(pide("http://localhost:8081/")); out["nora"] = texto(pide("http://localhost:8081/boletin/Nora")); n("down"); out["otra_vez"] = cuanto(lambda: n("up", "-d", "--wait")); out["memoria"] = d(["stats", "--no-stream", "--format", "{{.Name}}\t{{.MemUsage}}"], NORA)[0]; out["pesa"] = {i: round(int(d(["image", "inspect", i, "--format", "{{.Size}}"], NORA)[0]) / 1e6) for i in I}
    out["sin_clave"] = ((n.c / "clave.txt").unlink(), n("down"), n("up", "-d", "--wait"))[2][0].splitlines()[-1].replace(str(n.c), "…/academia"); [z("down", "-v") for z in (n, y)]; guarda("arranca", out)

def lineas():
    """Se quita una línea de compose.yaml cada vez, y se enseña qué pasa."""
    a = Academia(); out = dict(**DV(), casos={}); ip = corre(["hostname", "-I"])[0].split()[0]; S = "    secrets: [clave]\n"
    nota = lambda: pide("http://localhost:8080/nota", "-d", "examen=1&alumno=7&nota=8")
    def caso(n, quita, quien, orden, mira, pone="", cual=0):
        a("down", "-v"); t = a.bien; i = -1
        for _ in range(cual + 1): i = t.index(quita, i + 1)
        a.y.write_text(t[:i] + pone + t[i + len(quita):]); s, e = a("up", "-d", "--wait"); out["casos"][n] = dict(orden=orden, sale=mira(s, e), quien=quien, puede=False, arranca=not e); print(n, not e, repr(out["casos"][n]["sale"])[:150], flush=True); a("down", "-v")
    caso("clave", S, "no", "docker compose up -d --wait\n$ docker compose logs db", lambda s, e: limpio(s).splitlines()[-1] + "\n" + [l for l in a("logs", "--no-log-prefix", "db")[0].splitlines() if l.strip()][-1].split(": ", 2)[-1])
    caso("base", "      - ./base:/docker-entrypoint-initdb.d:ro\n", "no", "docker compose up -d --wait\n$ curl http://localhost:8080/boletin/Nora", lambda s, e: limpio(s).splitlines()[-1] + "\n" + texto(pide("http://localhost:8080/boletin/Nora")).split("\nVersión")[0])
    caso("red", "networks: [dentro, fuera]", "no", "docker compose up -d --wait\n$ curl http://localhost:8080/boletin/Nora", lambda s, e: limpio(s).splitlines()[-1] + "\n" + texto(pide("http://localhost:8080/boletin/Nora")).split("\nVersión")[0], "networks: [fuera]")
    def cae(s, e): a("exec", "-T", "web", "sh", "-c", "kill 1"); time.sleep(6); return pide("http://localhost:8080/boletin/Nora")
    caso("restart", "    restart: unless-stopped\n", "luego", "docker compose exec web sh -c 'kill 1'\n$ curl http://localhost:8080/boletin/Nora", cae, cual=1)
    def pierde(s, e): antes = (nota(), media(8080))[1]; a("down"); a("up", "-d", "--wait"); return f"Matemáticas  {antes}   (antes, con la nota nueva)\nMatemáticas  {media(8080)}   (después)"
    caso("datos", "      - datos:/var/lib/postgresql\n", "luego", "docker compose down\n$ docker compose up -d", pierde)
    caso("local", "127.0.0.1:8080:8000", "peligro", f"curl http://{ip}:8080", lambda s, e: texto(pide(f"http://{ip}:8080/")).split("\nVersión")[0], "8080:8000"); out["ip"] = ip
    caso("lectura", "    read_only: true\n", "peligro", "docker compose exec web sh -c 'echo malo > /tmp/x; cat /tmp/x'", lambda s, e: a("exec", "-T", "web", "sh", "-c", "echo malo > /tmp/x; cat /tmp/x")[0])
    caso("dentro", "    internal: true\n", "peligro", "docker compose exec db ip route", lambda s, e: a("exec", "-T", "db", "ip", "route")[0])
    a.y.write_text(a.bien); s, e = a("up", "-d", "--wait"); assert not e, s; out["con_todo"] = dict(local=pide(f"http://{ip}:8080/"), lectura=a("exec", "-T", "web", "sh", "-c", "echo malo > /tmp/x; cat /tmp/x")[0], dentro=a("exec", "-T", "db", "ip", "route")[0], no_vale=texto(pide("http://localhost:8080/nota", "-d", "examen=1&alumno=7&nota=11")).split("\nVersión")[0]); a("down", "-v"); guarda("lineas", out)

def copia():
    """Se guarda una nota, se hace una copia, se pierde todo y se recupera."""
    a = Academia(); a("down", "-v"); a("up", "-d", "--wait"); out = DV(); f = a.c / "copia.sql"; out["antes"] = media(8080); out["guarda"] = texto(pide("http://localhost:8080/nota", "-d", "examen=1&alumno=7&nota=8,0")).split("\n")[0]; out["con_nota"] = media(8080)
    s, e = a("exec", "-T", "db", "pg_dump", "-U", "postgres", "--clean", "--if-exists", "academia"); assert not e, s; f.write_text(s + "\n"); out["copia_kb"] = round(f.stat().st_size / 1000); out["down"] = [l.strip() for l in a("down", "-v")[0].splitlines() if "Removed" in l]; a("up", "-d", "--wait"); out["tras_perderlo"] = media(8080)
    s, e = a("exec", "-T", "db", "psql", "-q", "-v", "ON_ERROR_STOP=1", "-U", "postgres", "academia", stdin=open(f)); out["recupera"] = dict(codigo=e, sale=s); out["despues"] = media(8080); out["pruebas"] = a("exec", "-T", "db", "psql", "-U", "postgres", "-d", "academia", "-f", "/docker-entrypoint-initdb.d/4-pruebas.sql")[0]; a("down", "-v"); guarda("copia", out)

def visita():
    """Todas las páginas de la web, tal como las contesta el programa, antes y después de guardar una nota."""
    a = Academia(NORA, 8082); a("down", "-v"); s, e = a("up", "-d", "--build", "--wait"); assert not e, s; dentro = lambda r, *o: (lambda h: h[h.index("<h1>"):h.index("<footer>")].strip())(pide("http://localhost:8082" + __import__("urllib.parse").parse.quote(r), *o))
    N = [x for x in ("Aisha", "Elena", "Hugo", "Iker", "Lucía", "Marc", "Nora", "Pau")]; rutas = ["/", "/horario/2A", "/horario/2B", *(f"/boletin/{x}" for x in N)]; out = dict(**DV(), paginas={r: dentro(r) for r in rutas})
    out["no_vale"] = dentro("/nota", "-d", "examen=1&alumno=7&nota=11"); out["despues"] = {}
    for r, h in out["paginas"].items():      # en cada boletín al que le falta una nota, se guarda un 8,0
        if "<form" in h: g = dentro("/nota", "-d", "&".join(re.findall(r'name="(\w+)" value="(\d+)"', h)[k][0] + "=" + re.findall(r'name="(\w+)" value="(\d+)"', h)[k][1] for k in (0, 1)) + "&nota=8,0"); assert out.setdefault("guardada", g) == g; out["despues"][r] = dentro(r)
    assert {r for r in rutas if dentro(r) != out["paginas"][r]} == set(out["despues"]); a("down", "-v"); guarda("visita", out)

def ejercicios26():
    a = Academia(NORA, 8082); a("down", "-v"); a("up", "-d", "--build", "--wait"); out = DV(); ve = lambda: texto(pide("http://localhost:8082/boletin/Nora")).split("\nVersión")[0]; psql = lambda q: a("exec", "-T", "db", "psql", "-U", "postgres", "-Atc", q, "academia")[0]
    a("exec", "-T", "web", "sh", "-c", "kill 1"); time.sleep(3); out["base_sigue"] = [psql("select count(*) from alumnos"), ve().splitlines()[0]]
    f = a.c / "base/1-tablas.sql"; f.write_text(f.read_text() + "\nCREATE TABLE avisos (texto text);\n"); s, e = a("up", "-d", "--wait"); out["tabla"] = dict(up=e, esta=psql("select count(*) from pg_tables where tablename = 'avisos'")); a("down", "-v"); a("up", "-d", "--wait"); out["tabla"]["desde_cero"] = psql("select count(*) from pg_tables where tablename = 'avisos'")
    (a.c / "clave.txt").write_text("verde-7-inventada\n"); a("restart"); time.sleep(8); out["clave"] = dict(web=ve(), base=[l.split("FATAL: ")[1].strip() for l in a("logs", "db")[0].splitlines() if "FATAL:  password" in l][:1]); psql("alter role postgres password 'verde-7-inventada'"); out["clave"]["despues"] = ve().splitlines()[0]
    s, e = a("-p", "pruebas", "up", "-d", "--wait"); out["dos"] = dict(codigo=e, sale=s.splitlines()[-1]); a("-p", "pruebas", "down", "-v")
    w = a.c / "web/web.py"; w.write_text(w.read_text().replace("Los grupos", f"Los grupos {time.time()}"))      # la hora, para que no valga la caché de otro día
    q = lambda: [l.split("] ", 1)[1].split()[0] + (" ya" if any(m.startswith(l.split()[0] + " CACHED") for m in s.splitlines()) else " otra vez") for l in s.splitlines() if re.match(r"#\d+ \[\d/\d\] ", l)]
    s, e = a("--progress=plain", "build"); out["cambio_web"] = q(); x = a.c / "web/requirements.txt"; x.write_text(x.read_text() + f"# {time.time()}\n"); s, e = a("--progress=plain", "build"); out["cambio_lista"] = q(); a("down", "-v"); d(["rmi", "-f", "academia:1"], NORA); guarda("ejercicios26", out)

def carga(*imagenes):
    for i in imagenes:
        f = tempfile.mktemp(suffix=".tar"); s, e = d(["save", "--platform", "linux/amd64", "-o", f, i]); assert not e, s; s, e = corre(["kind", "load", "image-archive", f, "--name", C]); os.unlink(f); assert not e, s
def monta():
    c = yaml.safe_load((P / "20/tres.yaml").read_text()); m = os.environ.get("KIND_MAS"); c.update(yaml.safe_load(open(m)) if m else {}); corre(["kind", "delete", "cluster", "--name", C]); f = tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False); yaml.safe_dump(c, f); f.close(); s, e = corre(["kind", "create", "cluster", "--name", C, "--config", f.name]); assert not e, s
    [version(v) for v in (1, 2)]; carga("academia:1", "academia:2", "postgres:19-alpine"); assert espera(lambda: k("get nodes")[0].count(" Ready ") == 3, 120); print("monta", flush=True)
def aplica(z): s, e = k(["apply", "-k", str(z.c)]); assert not e, s; return s
def lista(t=150): return espera(lambda: quietos(3, "app=web", 1) and quietos(1, "app=db", 1) and una()[0], t)
def fuera(z): k(["delete", "-k", str(z.c), "--ignore-not-found"]); espera(lambda: not pods("app=web") and not pods("app=db"), 90)
def kube():
    z = Academia(); fuera(z); out = dict(**g5.VER()); t = time.time(); out["aplica"] = aplica(z); assert lista(), k("get pods")[0]; out["tarda"] = round(time.time() - t); out["pods"] = [{q: p[q] for q in ("nombre", "nodo", "veces")} for p in pods("app=web") + pods("app=db")]; out["tabla"] = k("get pods")[0]; out["inicio"] = texto(pide("http://localhost:8080/")); out["generados"] = [x.split()[0] for x in k("get configmap,secret --no-headers")[0].splitlines()]; out["otra_vez"] = aplica(z)
    out["quienes"] = sorted({una()[1] for _ in range(40)}); out["nota"] = [media(8080), texto(pide("http://localhost:8080/nota", "-d", "examen=1&alumno=7&nota=8")).split("\n")[0], media(8080)]; k("delete pod -l app=db"); lista(); out["tras_borrar_db"] = media(8080)
    (z.c / "clave.txt").write_text("verde-7-inventada\n"); out["clave_nueva"] = aplica(z); time.sleep(25); out["clave_nueva_pods"] = k("get pods")[0]; out["clave_nueva_pagina"] = una()[0]; fuera(z); guarda("kube", out)

def caidas():
    T = 5; out = dict(**g5.VER(), compose=d("compose version --short")[0], cuando=T, casos={}); solo = os.environ.get("CAIDAS", "").split(); viejo = SAL / "caidas.json"
    if solo: v = json.loads(viejo.read_text()); out["casos"] = v["casos"]; out["maquina"] = v.get("maquina", {})
    n, z = Academia(NORA, 8081), Academia(); [version(v, NORA) for v in (1, 2)]; nodo = lambda: pods("app=db")[0]["nodo"]
    def apaga(): corre(["sh", "-c", os.environ["NORA_APAGA"]]); time.sleep(20); corre(["sh", "-c", os.environ["NORA_ENCIENDE"]])
    def apaga_k(): x = nodo(); d(f"stop -t 1 {x}"); time.sleep(20); d(f"start {x}")
    def nueva_k(): w = z.c / "k8s/web.yaml"; b = w.read_text(); w.write_text(b.replace("academia:1", "academia:2")); aplica(z); w.write_text(b)
    H = {"compose": dict(prepara=lambda: (n.y.write_text(n.bien), n("down", "-v"), n("up", "-d", "--wait")), quita=lambda: n("down", "-v"), web=lambda: n("exec", "-T", "web", "sh", "-c", "kill 1"), base=lambda: n("exec", "-T", "db", "sh", "-c", "kill -INT 1"), version=lambda: (n.cambia("academia:1", "academia:2"), n("up", "-d")), apagar=apaga, p=8081),
         "kubernetes": dict(prepara=lambda: (fuera(z), aplica(z), lista()), quita=lambda: fuera(z), web=lambda: k(f"exec {pods('app=web')[0]['nombre']} -- sh -c 'kill 1'"), base=lambda: k("exec deployment/db -- sh -c 'kill -INT 1'"), version=nueva_k, apagar=apaga_k, p=8080)}
    for s, h in H.items():
        for q in ("web", "base", "version", "apagar"):
            if solo and f"{s}/{q}" not in solo: continue
            f = 90 if q == "apagar" else 40; van = []      # apagar una máquina se hace tres veces, y se enseña la de en medio
            for _ in range(3 if q == "apagar" else 1):
                h["quita"](); h["prepara"](); assert espera(lambda: una(puerto=h["p"])[0], 60), (s, q); pide(f"http://localhost:{h['p']}/nota", "-d", "examen=1&alumno=7&nota=8"); time.sleep(2); donde = [(p["nombre"][:3], p["nodo"]) for p in pods("app=web") + pods("app=db")] if s == "kubernetes" else []
                x = g5.Sonda(puerto=h["p"]); time.sleep(T); h[q](); r = x.acaba(f); espera(lambda: una(puerto=h["p"])[0], 60); tr = trozos(r, f); van.append(dict(trozos=tr, malas=malas(r), nota=media(h["p"]), donde=donde, seguido=g5.seguido(tr) - T if malas(r)["cuantas"] else 0)); print(s, q, van[-1]["malas"], van[-1]["nota"], van[-1]["seguido"], flush=True)
                if s == "kubernetes" and q == "apagar": assert espera(lambda: k("get nodes")[0].count(" Ready ") == 3, 120); time.sleep(10)
            van.sort(key=lambda x: x["seguido"]); out["casos"][f"{s}/{q}"] = van[len(van) // 2]
            if len(van) > 1: out.setdefault("maquina", {})[s] = [x["seguido"] for x in van]
        h["quita"]()
    guarda("caidas", out)

def ejercicios():
    """Lo que ve la gente cuando no hay base de datos, según qué pregunte la comprobación de preparado. Y cuánto aguanta la web sola."""
    z = Academia(); out = dict(**g5.VER()); w = z.c / "k8s/web.yaml"; b = w.read_text(); i = b.index("readinessProbe"); con = b[:i] + b[i:].replace("path: /viva", "path: /lista", 1)
    for n, t in (("viva", b), ("lista", con)):
        w.write_text(t); fuera(z); aplica(z); assert lista(); k("scale deployment/db --replicas=0"); time.sleep(15); out[n] = dict(pagina=texto(pide("http://localhost:8080/boletin/Nora")).split("\nVersión")[0], pods=k("get pods -l app=web")[0]); time.sleep(45); out[n]["reinicios"] = sum(p["veces"] for p in pods("app=web")); k("scale deployment/db --replicas=1"); t0 = time.time(); espera(lambda: una()[0], 60); out[n]["vuelve"] = round(time.time() - t0, 1)
    w.write_text(b); fuera(z); guarda("ejercicios", out)

def copia27():
    """La copia del capítulo 26, con kubectl: se guarda una nota, se copia, se quita todo con sus datos y se recupera."""
    z = Academia(); fuera(z); aplica(z); assert lista(); out = dict(**g5.VER()); out["antes"] = media(8080); pide("http://localhost:8080/nota", "-d", "examen=1&alumno=7&nota=8,0"); out["con_nota"] = media(8080); f = z.c / "copia.sql"
    s, e = k("exec deploy/db -- pg_dump -U postgres --clean --if-exists academia"); assert not e, s; f.write_text(s + "\n"); fuera(z); out["discos"] = k("get pvc")[0]; aplica(z); assert lista(); out["tras_perderlo"] = media(8080)
    s, e = k("exec -i deploy/db -- psql -q -U postgres academia", input=f.read_text()); out["recupera"] = dict(codigo=e, errores=s.count("ERROR")); out["despues"] = media(8080); fuera(z); guarda("copia27", out)

if __name__ == "__main__":
    for q in sys.argv[1:] or ["arranca", "lineas", "copia", "visita", "ejercicios26", "monta", "kube", "caidas", "ejercicios", "copia27"]: globals()[q]()
