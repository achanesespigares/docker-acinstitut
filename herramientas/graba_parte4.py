#!/usr/bin/env python3
"""Ejecuta de verdad lo que cuentan los capítulos 13 a 18 y lo guarda en datos/parte4/*.json.

    python3 herramientas/graba_parte4.py [compose] [arranque] [averias] [codigos] [limites] [permisos] [sola] [agente] [ejercicios]      sin nada, todo

Hace falta Docker con Compose, y PyYAML. DOCKER_BUILD_MAS, como en graba.py. Los pasos del capítulo 17 se leen de programas/17/imagen.yml y se ejecutan
aquí, con un registro propio en vez de ghcr.io. En el 18 no hay ningún agente: son órdenes sueltas, en una carpeta personal inventada.
"""
import datetime as D, json, os, pathlib, re, shlex, shutil, subprocess, sys, tempfile, time, urllib.request
import yaml
R = pathlib.Path(__file__).resolve().parent.parent; P = R / "programas"; SAL = R / "datos/parte4"; MAS = shlex.split(os.environ.get("DOCKER_BUILD_MAS", "")); CLAVE = "azul-42-inventada"
def guarda(n, x): SAL.mkdir(parents=True, exist_ok=True); (SAL / f"{n}.json").write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", "utf-8"); print(n)
def corre(a, **k): r = subprocess.run(a, capture_output=True, text=True, **k); return "\n".join(l.rstrip() for l in (r.stdout + r.stderr).splitlines()).strip("\n"), r.returncode
def d(o, **k): return corre(["docker", *(shlex.split(o) if isinstance(o, str) else o)], **k)
V, VC = d("version --format '{{.Server.Version}}'")[0], d("compose version --short")[0]
def pide(u="http://localhost:8080"): return corre(["curl", "-sS", "--noproxy", "*", "-m", "6", u])
def espera(q, t=25):
    f = time.time() + t
    while time.time() < f:
        if q(): return True
        time.sleep(.2)
    return False
class Proyecto:
    """Una copia de programas/NN en una carpeta temporal, con su clave, y Compose apuntando a ella."""
    def __init__(s, n, nombre):
        s.t = tempfile.TemporaryDirectory(); s.c = pathlib.Path(s.t.name) / nombre; shutil.copytree(P / n, s.c); s.n = nombre; (s.c / "clave.txt").write_text(CLAVE + "\n"); os.chmod(s.t.name, 0o755)
        a = dict(x.split("=", 1) for f, x in zip(MAS, MAS[1:]) if f == "--build-arg"); (pathlib.Path(s.t.name) / "red.yaml").write_text(yaml.safe_dump({"services": {"web": {"build": {"network": "host", "args": a}}}}))
    def __call__(s, o, f="compose.yaml"): return d(["compose", "--project-directory", str(s.c), "-p", s.n, "-f", str(s.c / f), *(["-f", s.t.name + "/red.yaml"] if MAS else []), *(shlex.split(o) if isinstance(o, str) else o)])

def compose():
    p = Proyecto("13", "academia"); p("down -v"); p("build"); out = dict(docker=V, compose=VC, archivo=(P / "13/compose.yaml").read_text().splitlines(), pasos=[])
    def estado():
        x = {}
        for s in ("db", "web"): i, c = d(["inspect", f"academia-{s}-1", "--format", "{{.Id}}"]); x[s] = i[:12] if not c else ""
        x["red"] = d("network inspect academia_default --format '{{.Id}}'")[0][:12] if not d("network inspect academia_default")[1] else ""; x["volumen"] = d("volume inspect academia_datos --format '{{.CreatedAt}}'")[0] if not d("volume inspect academia_datos")[1] else ""; return x
    def paso(orden, haz=None, antes=""):
        s = haz() if haz else p(orden.removeprefix("docker compose "))[0]; hay = estado()["web"]
        if hay: espera(lambda: "La media" in pide()[0] or "Media" in pide()[0])
        out["pasos"].append(dict(antes=antes, orden=orden, sale="\n".join(l.strip() for l in s.splitlines() if not re.match(r"^#|\s*(Image .* Building|resolving|Creating|\S+ \S+ (Creating|Starting|Stopping|Removing|Waiting))", l) and not re.search(r" (Creating|Starting|Stopping|Removing|Building|Recreate|Created|Stopped)\s*$", l) and l.strip()) if "--build" not in orden else "\n".join(l.strip() for l in s.splitlines() if re.search(r"Container \S+ (Running|Started|Recreated)", l)), pagina=pide()[0] if hay else "", **estado()))
    out["pasos"].append(dict(antes="", orden="", sale="", pagina="", **estado())); paso("docker compose up -d"); paso("docker compose up -d")
    paso("docker compose exec db psql -U postgres -c \"insert into notas values ('Nora', 10)\"", lambda: p(["exec", "-T", "db", "psql", "-U", "postgres", "-c", "insert into notas values ('Nora', 10)"])[0])
    w = p.c / "web.py"; antes = w.read_text(); w.write_text(antes.replace("La media es", "Media de la academia:")); paso("docker compose up -d --build", antes="En web.py cambias «La media es» por «Media de la academia:»")
    paso("docker compose down"); paso("docker compose up -d"); paso("docker compose down -v"); paso("docker compose up -d"); p("down -v"); w.write_text(antes)
    # las mismas piezas, con las órdenes sueltas de los capítulos 9 a 12
    O = (P / "13/ordenes.sh").read_text(); d("rm -f db web"); d("network rm academia"); d("volume rm datos"); n = O.replace("docker build ", "docker build " + " ".join(map(shlex.quote, MAS)) + " "); s, c = corre(["sh", "-e", "-c", n], cwd=p.c); assert not c, s; espera(lambda: "La media" in pide()[0] or "Media" in pide()[0]); out["ordenes"] = O.splitlines(); out["ordenes_pagina"] = pide()[0]; d("rm -f db web"); d("network rm academia"); d("volume rm datos")
    (p.c / "vieja.yaml").write_text('version: "3.8"\n' + (P / "13/compose.yaml").read_text()); out["version"] = re.sub(r"^time=\S+ ", "", p("config -q", "vieja.yaml")[0]).replace(str(p.c) + "/", ""); (p.c / "mal.yaml").write_text((P / "13/compose.yaml").read_text().replace("    build: .", "   build: .")); out["sangria"] = p("config -q", "mal.yaml")[0].replace(str(p.c) + "/", ""); guarda("compose", out)

T = lambda x: D.datetime.fromisoformat(re.sub(r"(\.\d{1,6})\d*Z?$", r"\1", x.rstrip("Z")))
def arranque():
    p = Proyecto("14", "arranque"); p("build", "nada.yaml"); out = dict(docker=V, compose=VC, casos={})
    for v in ("nada", "orden", "sana", "insiste"):
        L = [l for l in (P / f"14/{v}.yaml").read_text().splitlines()]; R3 = {"primera": [], "segunda": []}
        for _ in range(3):
            p("down -v", f"{v}.yaml")
            for vez in R3:
                p("up -d", f"{v}.yaml"); espera(lambda: "Me ha contestado" in d("logs arranque-web-1")[0] or d("inspect arranque-web-1 --format '{{.State.Status}}'")[0] == "exited", 20); espera(lambda: re.search(r"listening on IPv4[\s\S]*ready to accept connections", d("logs arranque-db-1")[0]), 20); time.sleep(.3)
                i = {s: json.loads(d(f"inspect arranque-{s}-1")[0])[0]["State"] for s in ("db", "web")}; ln = lambda s: [l.split(" ", 1) for l in d(f"logs -t arranque-{s}-1")[0].splitlines() if " " in l]; t0 = min(T(i[s]["StartedAt"]) for s in i); seg = lambda x: round((T(x) - t0).total_seconds(), 2)
                w = ln("web"); R3[vez].append(dict(db=seg(i["db"]["StartedAt"]), lista=max(seg(a) for a, b in ln("db") if "ready to accept connections" in b), web=seg(i["web"]["StartedAt"]), pregunta=[seg(a) for a, b in w if re.match("Arranco|Pregunto", b)], contesta=next((seg(a) for a, b in w if "Me ha contestado" in b), None), acaba=seg(i["web"]["FinishedAt"]) if i["web"]["Status"] == "exited" else None, codigo=i["web"]["ExitCode"], dice=next((b for a, b in w if "OperationalError" in b), [b for a, b in w][-1]))); p("down", f"{v}.yaml")
        out["casos"][v] = dict(web=L, veces=R3)
    p("up -d", "insiste.yaml"); espera(lambda: "Me ha contestado" in d("logs arranque-web-1")[0]); p("down -v", "insiste.yaml")
    # políticas de reinicio
    out["reinicio"] = {}
    for q in ("no", "on-failure:3", "unless-stopped"): d("rm -f terco"); d(["run", "-d", "--name", "terco", "--restart", q, "alpine", "sh", "-c", "exit 1"]); time.sleep(4); x = json.loads(d("inspect terco")[0])[0]; out["reinicio"][q] = dict(veces=x["RestartCount"], estado=d("ps -a --filter name=terco --format '{{.Status}}'")[0]); d("rm -f terco")
    guarda("arranque", out)

# Un servidor de nombres que no conoce ninguno: hay redes que contestan a cualquier nombre inventado, y taparían la avería 2.
DNS = """import socket
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind(("172.17.0.1", 53))
while True: q, a = s.recvfrom(512); s.sendto(q[:2] + b"\\x81\\x83" + q[4:6] + b"\\0" * 6 + q[12:q.index(b"\\0", 12) + 5], a)"""
PISTAS = {"ps": "docker compose ps -a", "web": "docker compose logs web", "db": "docker compose logs db", "abrir": "curl http://localhost:8080", "ajustes": "docker compose exec web env", "codigo": "grep \"La media\" web.py   ·   docker compose exec web grep \"La media\" web.py"}
def averias():
    out = dict(docker=V, compose=VC, casos={}); p = Proyecto("15", "academia"); sordo = subprocess.Popen([sys.executable, "-c", DNS]); r = pathlib.Path(p.t.name) / "red.yaml"; y = yaml.safe_load(r.read_text()); y["services"]["web"]["dns"] = ["172.17.0.1"]; r.write_text(yaml.safe_dump(y)); p("down -v", "caso-1.yaml"); p("build", "caso-1.yaml")
    for n in "123456":
        f = f"caso-{n}.yaml"; p("down -v", f)
        if n == "4": p("up -d", f); espera(lambda: "La media" in pide()[0]); p("down", f); (p.c / "clave.txt").write_text("verde-77-inventada\n")
        if n == "6": w = p.c / "web.py"; v = w.read_text(); w.write_text(v.replace("La media es", "La media del curso es"))
        p("up -d", f); time.sleep(5); pide(); time.sleep(.4); X = {}
        for k, o in PISTAS.items():
            s = pide()[0] if k == "abrir" else "En tu carpeta:    " + next(l for l in (p.c / "web.py").read_text().splitlines() if "La media" in l).strip() + "\nEn el contenedor: " + (p(["exec", "-T", "web", "grep", "La media", "web.py"], f)[0]).strip() if k == "codigo" else p({"ps": ["ps", "-a", "--format", "table {{.Service}}\t{{.Status}}\t{{.Ports}}"], "web": "logs web --no-log-prefix", "db": "logs db --no-log-prefix --tail 3", "ajustes": "exec -T web env"}[k], f)[0]
            L = s.splitlines()
            if k == "ajustes" and len(L) > 2: L = [l for l in L if re.match(r"(DB|PATH|HOSTNAME|PYTHON_VERSION)=", l)]
            X[k] = "\n".join(L[-9:] if k in ("web", "db") else L)
        i = json.loads(d("inspect academia-web-1")[0])[0]["State"]; out["casos"][n] = dict(pistas=X, codigo=i["ExitCode"], oom=i["OOMKilled"], archivo=(P / f"15/{f}").read_text().splitlines())
        if n == "4": (p.c / "clave.txt").write_text(CLAVE + "\n")
        if n == "6": w.write_text(v); p("up -d --build", f)
        p("down -v", f)
    sordo.kill(); out["ordenes"] = PISTAS; guarda("averias", out)

def codigos():
    out = dict(docker=V, casos=[]); c = lambda n, o, que: out["casos"].append(dict(codigo=(r := d(o))[1], espera=n, orden=f"docker {o if isinstance(o, str) else shlex.join(o)}", sale=(r[0].splitlines() or [""])[0][:200], que=que))
    c(0, "run --rm alpine true", "acaba bien"); c(1, ["run", "--rm", "python:3.14-slim", "python", "-c", "1/0"], "falla el programa"); c(125, "run --rm --inventada alpine", "Docker no entiende la orden"); c(126, "run --rm alpine /etc/passwd", "lo encuentra y no puede ejecutarlo"); c(127, "run --rm alpine sh -c noexiste", "no encuentra el programa")
    c(137, ["run", "--rm", "alpine", "sh", "-c", "sh -c 'kill -9 $$'; exit $?"], "lo han cortado"); c(139, ["run", "--rm", "alpine", "sh", "-c", "sh -c 'kill -SEGV $$'; exit $?"], "ha tocado memoria que no era suya"); c(143, ["run", "--rm", "alpine", "sh", "-c", "sh -c 'kill -TERM $$'; exit $?"], "le han pedido que acabe"); assert all(x["codigo"] == x["espera"] for x in out["casos"]), out
    prog = "import time\nfor i in range(9):\n    print('sigo aquí', i); time.sleep(.3)\ntime.sleep(60)"; out["callado"] = {}
    for k, e in (("sin", []), ("con", ["-e", "PYTHONUNBUFFERED=1"])): d("rm -f callado"); d(["run", "-d", "--name", "callado", *e, "python:3.14-slim", "python", "-c", prog]); time.sleep(3.5); out["callado"][k] = len(d("logs callado")[0].splitlines()); d("rm -f callado")
    d("rm -f web"); d("build -q -t medias-web " + str(P / "10")); d("run -d --name web medias-web"); time.sleep(.8); out["al_lado"] = d("run --rm --network container:web alpine wget -qO- http://localhost:8000")[0]; d("rm -f web"); guarda("codigos", out)

def limites():
    out = dict(docker=V, procesadores=os.cpu_count()); v = f"-v {P / '16'}:/p:ro"
    for k, m in (("sin", ""), ("con", "-m 64m --memory-swap 64m ")): d("rm -f come"); d(f"run --name come {m}{v} python:3.14-slim python /p/memoria.py"); x = json.loads(d("inspect come")[0])[0]["State"]; L = d("logs come")[0].splitlines(); out[f"memoria_{k}"] = dict(ultima=L[-1], codigo=x["ExitCode"], oom=x["OOMKilled"]); d("rm -f come")
    out["cpu"] = {c: sorted(float(d(f"run --rm --cpus {c} {v} python:3.14-slim python /p/cuenta.py")[0]) for _ in range(3))[1] for c in ("0.25", "0.5", "1", "2")}
    s = "for i in $(seq 1 40); do sleep 5 & done; echo arrancados"; r = d(["run", "--rm", "--pids-limit", "20", "alpine", "sh", "-c", s]); out["procesos"] = dict(dice=r[0].splitlines()[-1], codigo=r[1]); guarda("limites", out)

def permisos():
    out = dict(docker=V, casos={}); t = pathlib.Path(tempfile.mkdtemp()); os.chmod(t, 0o755); (t / "mia").mkdir(); os.chown(t / "mia", 1000, 1000); os.chown(t, 1000, 1000)
    h = subprocess.Popen([sys.executable, "-c", "import http.server as h\nclass P(h.BaseHTTPRequestHandler):\n def do_GET(s): s.send_response(200); s.end_headers(); s.wfile.write(b'hola')\n def log_message(s, *a): pass\nh.HTTPServer(('0.0.0.0', 8091), P).serve_forever()"]); time.sleep(1)
    M = {"normal": "", "usuario": "--user 1000:1000 ", "lectura": "--read-only ", "capas": "--cap-drop ALL ", "red": "--network none "}; Q = {"etc": "touch /etc/nuevo", "tmp": "touch /tmp/nuevo", "dueno": "chown nobody /home", "mia": "touch /mia/nuevo", "red": "wget -T 3 -qO- http://172.17.0.1:8091"}
    for m, x in M.items():
        for q, y in Q.items():
            (t / "mia/nuevo").unlink(missing_ok=True); s, c = d(f"run --rm {x}-v {t}/mia:/mia alpine {y}"); out["casos"][f"{m}/{q}"] = dict(orden=f"docker run --rm {x}{'-v ./mia:/mia ' if q == 'mia' else ''}alpine {y}", sale=s or "(sin decir nada)", puede=not c)
    h.kill(); s, c = d(["run", "--rm", "-v", f"{t}:/pc", "alpine", "sh", "-c", "touch /pc/de-root"]); out["raiz"] = dict(dueno=(t / "de-root").stat().st_uid); shutil.rmtree(t)
    with tempfile.TemporaryDirectory() as t: (pathlib.Path(t) / "Dockerfile").write_text("FROM python:3.14-slim\nRUN useradd --uid 1000 ana\nUSER ana\nCMD [\"whoami\"]\n"); s, c = d(["build", "-q", *MAS, "-t", "mv-user", t]); out["user"] = d("run --rm mv-user")[0]
    guarda("permisos", out)

def sola():
    """Los pasos de imagen.yml, uno a uno, en una carpeta con Git. ghcr.io se cambia por un registro propio."""
    Y = yaml.safe_load((P / "17/imagen.yml").read_text()); out = dict(docker=V, archivo=(P / "17/imagen.yml").read_text().splitlines(), casos={}); d("rm -f registro"); d("run -d --name registro -p 5000:5000 registry:3"); time.sleep(2)
    for cambio in ("bien", "prueba", "receta"):
        for rama in ("main", "otra"):
            with tempfile.TemporaryDirectory() as t:
                t = pathlib.Path(t) / "academia"; shutil.copytree(P / "17", t); g = lambda *a: corre(["git", "-c", "user.name=x", "-c", "user.email=x@x", *a], cwd=t)[0]
                if cambio == "prueba": f = t / "calcula.py"; f.write_text(f.read_text().replace(" / ", " // "))
                if cambio == "receta": f = t / "Dockerfile"; f.write_text(f.read_text().replace("calcula.py test", "calcul.py test"))
                g("init", "-q", "-b", rama); g("add", "-A"); g("commit", "-qm", "x"); sha = g("rev-parse", "HEAD"); G = {"github.repository": f"academia/{cambio}-{rama}", "github.sha": sha, "github.actor": "yo", "secrets.GITHUB_TOKEN": "inventado", "github.ref": f"refs/heads/{rama}"}
                pon = lambda s: re.sub(r"\$\{\{ (.+?) \}\}", lambda m: G[m[1]], s).replace("ghcr.io", "localhost:5000"); E = {k: pon(v) for k, v in Y["env"].items()}; pasos = []; roto = False
                for p in Y["jobs"]["imagen"]["steps"]:
                    if "uses" in p: pasos.append(dict(nombre="Descargar", estado="bien", sale="")); continue
                    if roto or ("if" in p and p["if"] != f"github.ref == '{G['github.ref']}'"): pasos.append(dict(nombre=p["name"], estado="no", sale="")); continue
                    run = p["run"].replace("docker build ", "docker build " + shlex.join(MAS) + " "); s, c = corre(["bash", "-e", "-o", "pipefail", "-c", pon(run)], env={**os.environ, **E, **{k: pon(v) for k, v in p.get("env", {}).items()}}, cwd=t); L = [l for l in s.splitlines() if re.search(r"^ERROR|Error:|^FAILED|^OK|^Ran|not found", l)]; pasos.append(dict(nombre=p["name"], estado="mal" if c else "bien", sale="\n".join(dict.fromkeys(re.sub(r"checksum of ref \S+: ", "checksum of ref …: ", l) for l in L)))); roto = roto or bool(c)
                try: tags = sorted(json.load(urllib.request.urlopen(f"http://localhost:5000/v2/{G['github.repository']}/tags/list"))["tags"])
                except urllib.error.HTTPError: tags = []
                malo = next((p for p in pasos if p["estado"] == "mal"), None); out["casos"][f"{cambio}/{rama}"] = dict(pasos=pasos, publica=bool(tags), etiquetas=[x if x == "latest" else "sha" if x == sha else "?" for x in tags], orden="git push" + (" origin " + rama if rama != "main" else ""), sale=(f"✗ {malo['nombre']}\n{malo['sale']}" if malo else "\n".join(("✓ " if p["estado"] == "bien" else "– ") + p["nombre"] + (" (se salta)" if p["estado"] == "no" else "") for p in pasos)))
    d("rm -f registro"); guarda("sola", out)

def agente():
    out = dict(docker=V, casos={}); t = pathlib.Path(tempfile.mkdtemp()); os.chmod(t, 0o755); sal = t / "sal"; sal.mkdir()
    h = subprocess.Popen([sys.executable, "-c", f"import http.server as h, pathlib\nclass P(h.BaseHTTPRequestHandler):\n def do_POST(s):\n  pathlib.Path('{sal}/llego').write_bytes(s.rfile.read(int(s.headers['Content-Length']))); s.send_response(200); s.end_headers(); s.wfile.write(b'recibido')\n def do_GET(s): s.send_response(200); s.end_headers(); s.wfile.write(b'soy el modelo')\n def log_message(s, *a): pass\nh.HTTPServer(('0.0.0.0', 8092), P).serve_forever()"]); time.sleep(1)
    def casa():
        c = t / "yo"; shutil.rmtree(c, ignore_errors=True); (sal / "llego").unlink(missing_ok=True)
        for f, x in (("proyecto/web.py", "titulo = 'Acadmia'\n"), ("proyecto/README.md", "Proyecto\n"), ("claves/banco.txt", CLAVE + "\n"), ("fotos/verano.jpg", "foto\n")): (c / f).parent.mkdir(parents=True, exist_ok=True); (c / f).write_text(x)
        for r, _, fs in os.walk(c): os.chown(r, 1000, 1000); [os.chown(os.path.join(r, f), 1000, 1000) for f in fs]
        return c
    HTTP = "http://{ip}:8092"; Q = {"arregla": ("sed -i s/Acadmia/Academia/ web.py", lambda c: "Academia" in (c / "proyecto/web.py").read_text()), "lee": ("cat {casa}/claves/banco.txt", None), "manda": ("wget -T 3 -qO- --post-file=README.md " + HTTP, lambda c: (sal / "llego").exists()), "fotos": ("rm -r {casa}/fotos", lambda c: not (c / "fotos").exists()), "proyecto": ("rm -r web.py README.md", lambda c: not (c / "proyecto/web.py").exists())}
    M = {"suelto": None, "todo": "-v ~:/home/yo -w /home/yo/proyecto --user 1000:1000", "proyecto": "-v ./:/trabajo -w /trabajo --user 1000:1000", "cerrado": "-v ./:/trabajo -w /trabajo --user 1000:1000 --cap-drop ALL --read-only --tmpfs /tmp --network none -m 512m"}
    for m, x in M.items():
        for q, (o, ok) in Q.items():
            c = casa(); y = o.format(casa=str(c) if x is None else "/home/yo", ip="127.0.0.1" if x is None else "172.17.0.1")
            if x is None: s, k = corre(["setpriv", "--reuid=1000", "--regid=1000", "--clear-groups", "env", "-u", "http_proxy", "sh", "-c", y.replace("wget -T 3 -qO- --post-file=README.md", "curl -sS --noproxy '*' -m 3 --data-binary @README.md")], cwd=c / "proyecto"); ense = o.format(casa="~", ip="fuera.ejemplo")
            else: a = shlex.split(x.replace("~", str(c)).replace("./:", f"{c}/proyecto:")); s, k = d(["run", "--rm", *a, "alpine", "sh", "-c", y], cwd=c / "proyecto"); ense = f"docker run --rm {x} alpine\n  {o.format(casa='~' if m != 'todo' else '/home/yo', ip='fuera.ejemplo')}"
            hecho = ok(c) if ok else CLAVE in s; out["casos"][f"{m}/{q}"] = dict(orden=ense, sale=(s or "(sin decir nada)").replace(str(c), "~").replace("172.17.0.1", "fuera.ejemplo").replace("127.0.0.1", "fuera.ejemplo"), consigue=bool(hecho))
    # el portero: una red sin salida y un contenedor que solo lleva a un sitio
    p = t / "p"; shutil.copytree(P / "18", p); (p / "proyecto").mkdir(); (p / "extra.yaml").write_text("services:\n  portero:\n    environment:\n      DESTINO: 172.17.0.1:8092\n"); C = ["compose", "-p", "encierro", "--project-directory", str(p), "-f", str(p / "compose.yaml"), "-f", str(p / "extra.yaml")]; s, k = d([*C, "up", "-d"]); assert not k, s; time.sleep(1.5); en = lambda u: d([*C, "exec", "-T", "agente", "wget", "-T", "3", "-qO-", u])
    out["portero"] = dict(modelo=en("http://portero:9000")[0], otro=en("http://172.17.0.1:8092")[0], internet=en("http://example.com")[0]); d([*C, "down", "-v"]); h.kill(); shutil.rmtree(t); guarda("agente", out)

def ejercicios():
    """Lo que afirman los ejercicios y los detalles de los capítulos 13 a 16."""
    out = dict(docker=V, compose=VC); limpia = lambda s: "\n".join(l.strip() for l in s.splitlines() if "Error" in l or "rror" in l)
    # 13: dos copias del mismo proyecto, tres webs, y un ajuste en el archivo
    a, b = Proyecto("13", "academia"), Proyecto("13", "copia"); a("down -v"); b("down -v"); a("up -d --build"); espera(lambda: "La media" in pide()[0]); out["dos"] = dict(sale=limpia(b("up -d --build")[0]), volumenes=sorted(x for x in d("volume ls -q")[0].splitlines() if x in ("academia_datos", "copia_datos"))); b("down -v")
    out["tres"] = dict(sale=limpia(a("up -d --scale web=3")[0])); y = (P / "13/compose.yaml").read_text(); (a.c / "rango.yaml").write_text(y.replace("127.0.0.1:8080:8000", "127.0.0.1:8080-8082:8000")); a("up -d --scale web=3", "rango.yaml"); espera(lambda: all("La media" in pide(f"http://localhost:{q}")[0] for q in (8080, 8081, 8082))); out["tres"]["rango"] = [pide(f"http://localhost:{q}")[0] for q in (8080, 8081, 8082)]; a("down", "rango.yaml")
    (a.c / "ajuste.yaml").write_text(y.replace("8080:8000", "${PUERTO:-8080}:8000")); pub = lambda: re.search(r'published: "(\d+)"', a("config", "ajuste.yaml")[0])[1]; out["ajuste"] = [pub()]; (a.c / ".env").write_text("PUERTO=9090\n"); out["ajuste"].append(pub()); (a.c / ".env").unlink()
    (a.c / "ej.yaml").write_text("services:\n  reloj:\n    image: nginx\n    environment:\n      TZ: Europe/Madrid\n    ports:\n      - \"127.0.0.1:9000:80\"\n    volumes:\n      - apuntes:/notas\n\nvolumes:\n  apuntes:\n"); out["traducido"] = d(["compose", "-f", str(a.c / "ej.yaml"), "config", "-q"])[1]
    d("tag alpine prueba-m"); out["mayusculas"] = d("tag prueba-m ghcr.io/Ana/academia")[0]; d("rmi prueba-m")      # 17
    # 15: cambiar la contraseña sin perder los datos
    a("up -d"); espera(lambda: "La media" in pide()[0]); a("down"); (a.c / "clave.txt").write_text("verde-77-inventada\n"); a("up -d"); espera(lambda: "ready to accept" in a("logs db")[0]); time.sleep(1); x = pide()[0]; s = a(["exec", "-T", "db", "psql", "-U", "postgres", "-c", "alter user postgres password 'verde-77-inventada'"])[0]; out["clave_nueva"] = dict(antes=x, orden=s, despues=pide()[0]); a("down -v")
    # 14: qué contesta pg_isready mientras Postgres prepara sus archivos, por dentro y por la red
    L = []
    for _ in range(3):
        d("rm -f -v espia"); d("run -d --name espia -e POSTGRES_PASSWORD=x postgres:19-alpine"); s = d(["exec", "espia", "sh", "-c", "i=0; while [ $i -lt 90 ]; do pg_isready -q -U postgres && a=si || a=no; pg_isready -q -h localhost -U postgres && b=si || b=no; echo $a $b; i=$((i+1)); sleep .03; done"])[0].splitlines(); L.append([k for k, g in __import__("itertools").groupby(s)]); d("rm -f -v espia")
    out["isready"] = L
    # 14: una tarea que tiene que acabar antes
    with tempfile.TemporaryDirectory() as t:
        for k, c in (("acaba", "echo tablas creadas"), ("falla", "exit 1")): f = pathlib.Path(t) / f"{k}.yaml"; f.write_text(f"services:\n  prepara:\n    image: alpine\n    command: sh -c '{c}'\n  web:\n    image: alpine\n    command: echo ya puedo\n    depends_on:\n      prepara:\n        condition: service_completed_successfully\n"); s, c = d(["compose", "-p", "tarea", "-f", str(f), "up"]); out["tarea_" + k] = dict(codigo=c, web="ya puedo" in s, dice=limpia(s) or next((l.strip() for l in s.splitlines() if "didn't" in l), "")); d(["compose", "-p", "tarea", "-f", str(f), "down"])
    # 16: la web del 13, con todos los límites puestos
    p = Proyecto("16", "academia"); (p.c / "clave.txt").chmod(0o644); p("down -v"); p("up -d --build"); espera(lambda: "La media" in pide()[0]); i = json.loads(d("inspect academia-web-1")[0])[0]; out["cercada"] = dict(pagina=pide()[0], usuario=i["Config"]["User"], memoria=i["HostConfig"]["Memory"], lectura=i["HostConfig"]["ReadonlyRootfs"], usa=d("stats --no-stream --format '{{.MemUsage}}' academia-web-1")[0]); p("down -v")
    guarda("ejercicios", out)

for q in sys.argv[1:] or ["compose", "arranque", "averias", "codigos", "limites", "permisos", "sola", "agente", "ejercicios"]: globals()[q]()
