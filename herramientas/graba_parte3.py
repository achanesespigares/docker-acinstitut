#!/usr/bin/env python3
"""Ejecuta con Docker de verdad lo que cuentan los capítulos 9 a 12 y lo guarda en datos/parte3/*.json.

    python3 herramientas/graba_parte3.py [sitios] [datos] [puertos] [redes] [claves]      sin nada, todo

El capítulo 10 necesita que alguien pregunte desde otro ordenador. Aquí es un segundo motor de Docker, cuya dirección va en DOCKER_NORA (unix:///…),
y NORA_VE dice con qué dirección ve él a este. DOCKER_BUILD_MAS, como en graba.py. Todas las contraseñas que salen son inventadas.
"""
import json, os, pathlib, re, shlex, shutil, subprocess, sys, tempfile, time
R = pathlib.Path(__file__).resolve().parent.parent; P = R / "programas"; SAL = R / "datos/parte3"; MAS = shlex.split(os.environ.get("DOCKER_BUILD_MAS", "")); NORA = os.environ.get("DOCKER_NORA", ""); VE = os.environ.get("NORA_VE", "")
PG = "postgres:19-alpine"; CLAVE = "azul-42-inventada"
def guarda(n, x): SAL.mkdir(parents=True, exist_ok=True); (SAL / f"{n}.json").write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", "utf-8"); print(n)
def corre(a, **k):
    r = subprocess.run(a, capture_output=True, text=True, **k); return "\n".join(l.rstrip() for l in (r.stderr + r.stdout).splitlines()).strip("\n"), r.returncode
def d(o, motor="", **k): return corre(["docker", *(["-H", motor] if motor else []), *(shlex.split(o) if isinstance(o, str) else o)], **k)
def hazla(carpeta, nombre, *mas, f=None):
    t, c = d(["build", *MAS, *mas, "--progress=plain", "-t", nombre, *(["-f", str(f)] if f else []), str(carpeta)]); assert not c, t[-900:]; return t
def limpia(*cs): [d(f"rm -f -v {c}") for c in cs]
V = d("version --format '{{.Server.Version}}'")[0]

def sitios():
    """La misma libreta, de tres maneras: sin nada, con un volumen y con una carpeta."""
    out = dict(docker=V, pasos=[]); M = {"nada": "", "volumen": "-v notas:/datos ", "carpeta": "-v ./notas:/datos "}; d("volume rm notas")
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t) / "libreta"; shutil.copytree(P / "09", t)
        def ve():
            v, c = d("run --rm -v notas:/d:ro alpine cat /d/notas.txt") if "notas" in d("volume ls -q")[0].split() else ("", 1); f = t / "notas/notas.txt"
            return dict(volumen=v.splitlines() if not c else [], carpeta=f.read_text().splitlines() if f.exists() else [])
        def paso(antes, quien):
            o = {}
            for m, x in M.items(): s, c = d(f"run --rm {x}libreta {quien}", cwd=t); assert not c, s; o[m] = dict(orden=f"docker run --rm {x}libreta {quien}", sale=s)
            out["pasos"].append(dict(antes=antes, quien=quien, maneras=o, quedan=ve()))
        hazla(t, "libreta"); out["pasos"].append(dict(antes="", quien="", maneras={}, quedan=dict(volumen=[], carpeta=[])))
        paso("", "Nora 9"); paso("", "Marc 7"); p = t / "apunta.py"; p.write_text(p.read_text().replace("en la libreta:", "notas:")); hazla(t, "libreta"); paso("docker build -t libreta .", "Aisha 10")
        d("volume rm notas"); paso("docker volume rm notas", "Pau 5"); d("volume rm notas"); hazla(P / "09", "libreta")
    guarda("sitios", out)

def espera(c, motor=""):
    for _ in range(80):
        if d(f"exec {c} pg_isready -h 127.0.0.1 -q", motor)[1] == 0: return
        time.sleep(.25)
    raise SystemExit("Postgres no arranca: " + d(f"logs {c}")[0][-600:])
psql = lambda c, q: d(["exec", c, "psql", "-U", "postgres", "-At", "-c", q])[0]

def datos():
    out = dict(docker=V, postgres=d(f"run --rm {PG} postgres --version")[0]); hazla(P / "09", "libreta"); limpia("siesta", "db")
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); (t / "vacia").mkdir(); (t / "notas").mkdir(); (t / "notas/notas.txt").write_text("Nora 9\n"); os.chmod(t, 0o755)
        d("run -d --name siesta alpine sleep 1000"); d(["exec", "siesta", "sh", "-c", "echo Nora 9 > /nota.txt"]); d("stop -t 0 siesta"); d("start siesta"); a = d("exec siesta cat /nota.txt")[0]; d("rm -f siesta"); d("run -d --name siesta alpine sleep 1000"); b = d("exec siesta cat /nota.txt")[0]; d("rm -f siesta"); out["parar"] = dict(arrancar_otra_vez=a, crear_otro=b)
        d("volume rm nuevo"); out["tapar"] = dict(carpeta=d("run --rm -v ./vacia:/app libreta Nora 9", cwd=t)[0], volumen=d("run --rm -v nuevo:/app libreta Nora 9", cwd=t)[0], dentro=d("run --rm -v nuevo:/v alpine ls /v")[0]); d("volume rm nuevo")
        out["lectura"] = d("run --rm -v ./notas:/datos:ro libreta Marc 7", cwd=t)[0].splitlines()[-1]
        # de quién es lo que escribe: con una carpeta de la usuaria 1000
        (t / "suya").mkdir(); os.chown(t / "suya", 1000, 1000); ls = lambda: [(x.name, x.stat().st_uid) for x in (t / "suya").iterdir()]
        d("run --rm -v ./suya:/datos libreta Nora 9", cwd=t); x = ls(); y, c = corre(["setpriv", "--reuid=1000", "--regid=1000", "--clear-groups", "sh", "-c", "echo Marc 7 >> suya/notas.txt"], cwd=t); (t / "suya/notas.txt").unlink(); d("run --rm --user 1000:1000 -v ./suya:/datos libreta Nora 9", cwd=t); out["duenos"] = dict(sin=x, falla=y, codigo=c, con=ls())
        # Postgres: se borra el contenedor y los datos siguen
        d("volume rm datos-db"); O = f"run -d --name db -e POSTGRES_PASSWORD={CLAVE} -v datos-db:/var/lib/postgresql {PG}"; d(O); espera("db"); time.sleep(.5); psql("db", (P / "11/notas.sql").read_text()); m1 = psql("db", "select round(avg(nota), 2) from notas"); d("rm -f db"); sin = d("ps -aq --filter name=db")[0]; d(O); espera("db"); time.sleep(.3); out["postgres_vuelve"] = dict(antes=m1, borrado=sin, despues=psql("db", "select round(avg(nota), 2) from notas"), filas=psql("db", "select count(*) from notas")); limpia("db")
        d(f"run -d --name db -e POSTGRES_PASSWORD={CLAVE} {PG}"); espera("db"); time.sleep(.3); psql("db", "create table notas (n int)"); mio = d("inspect db --format '{{(index .Mounts 0).Name}}'")[0]; d("rm -f db"); d(f"run -d --name db -e POSTGRES_PASSWORD={CLAVE} {PG}"); espera("db"); time.sleep(.3); out["postgres_sin_nombre"] = dict(largo=len(mio), sigue=mio in d("volume ls -q")[0].split(), otra_vez=psql("db", "select * from notas")); limpia("db"); d(f"volume rm {mio}")
        d("volume rm viejo"); d(f"run -d --name db -e POSTGRES_PASSWORD={CLAVE} -v viejo:/var/lib/postgresql/data {PG}"); time.sleep(4); out["postgres_ruta_vieja"] = dict(estado=d("ps -a --filter name=db --format '{{.Status}}'")[0], dice=d("logs db")[0]); limpia("db"); d("volume rm viejo")
        # copia de seguridad de un volumen, y vuelta
        d("volume rm notas otras"); d("run --rm -v notas:/datos libreta Nora 9"); d("run --rm -v notas:/datos libreta Marc 7"); a = d("run --rm -v notas:/datos:ro -v .:/copia alpine tar czf /copia/notas.tgz -C /datos .", cwd=t); b = d("run --rm -v otras:/datos -v .:/copia:ro alpine tar xzf /copia/notas.tgz -C /datos", cwd=t); out["copia"] = dict(codigos=[a[1], b[1]], bytes=(t / "notas.tgz").stat().st_size, vuelve=d("run --rm -v otras:/datos libreta Aisha 10")[0]); d("volume rm notas otras")
        out["limpiar"] = d("volume prune --help")[0]
    guarda("datos", out)

def puertos():
    assert NORA and VE, "faltan DOCKER_NORA y NORA_VE"; hazla(P / "10", "medias-web"); out = dict(docker=V, ve=VE, casos={}); limpia("web", "web2")
    if d("image inspect alpine", NORA)[1]: d("pull -q alpine", NORA)
    PUB = {"nada": "", "bien": "-p 8080:8000 ", "reves": "-p 8000:8080 ", "solo": "-p 127.0.0.1:8080:8000 "}; ESC = {"todos": "", "dentro": " python web.py 127.0.0.1"}
    for p, x in PUB.items():
        for e, y in ESC.items():
            o = f"docker run -d --name web {x}medias-web{y}"; s, c = d(o[7:]); assert not c, s; time.sleep(.8); dice = d("logs web")[0]; ps = d("ps --filter name=web --format '{{.Ports}}'")[0]
            for q in ("tu", "nora"):
                u = "http://localhost:8080" if q == "tu" else f"http://{VE}:8080"; s, c = corre(["curl", "-sS", "--noproxy", "*", "-m", "4", u]) if q == "tu" else d(["run", "--rm", "alpine", "wget", "-T", "4", "-qO-", u], NORA)
                out["casos"][f"{p}/{e}/{q}"] = dict(orden=o, pide=(f"curl {u}" if q == "tu" else f"wget -qO- {u}"), sale=s, abre=not c, dice=dice, ps=ps)
            d("rm -f web")
    d("run -d --name web -p 8080:8000 medias-web"); s, c = d("run -d --name web2 -p 8080:8000 medias-web"); d("rm -f web2"); d("run -d --name web2 -p 8081:8000 medias-web"); time.sleep(.8)
    out["dos"] = dict(choca=s.splitlines()[0], codigo=c, tabla=d(["ps", "--format", "table {{.Names}}\t{{.Ports}}"])[0], uno=corre(["curl", "-sS", "--noproxy", "*", "http://localhost:8080"])[0], otro=corre(["curl", "-sS", "--noproxy", "*", "http://localhost:8081"])[0]); d("rm -f web2")
    out["ip"] = d("inspect web --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}'")[0]; out["regla"] = [l for l in corre(["iptables", "-t", "nat", "-S", "DOCKER"])[0].splitlines() if "8080" in l]; out["port"] = d("port web")[0]; d("rm -f web")
    h = subprocess.Popen([sys.executable, "-m", "http.server", "8080"], cwd="/tmp", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1); out["ocupado"] = d("run --rm -p 8080:8000 medias-web")[0].splitlines()[0]; h.kill(); guarda("puertos", out)

def redes():
    out = dict(docker=V, casos={}); [d(f"rm -f -v {c}") for c in ("db", "otro", "web", "una", "otra")]; [d(f"network rm {n}") for n in ("academia", "otra")]
    q = "select round(avg(nota), 2) from notas"
    def base(red): d(f"run -d --name db {red}-e POSTGRES_PASSWORD={CLAVE} {PG}"); espera("db"); time.sleep(.5); psql("db", (P / "11/notas.sql").read_text()); return d("inspect db --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}'")[0]
    pide = lambda red, h: d(["run", "--rm", *shlex.split(red), "-e", f"PGPASSWORD={CLAVE}", "-e", "PGCONNECT_TIMEOUT=3", PG, "psql", "-h", h, "-U", "postgres", "-At", "-c", q])
    d("network create academia"); d("network create otra")
    for r, (a, b) in {"defecto": ("", ""), "misma": ("--network academia ", "--network academia "), "distinta": ("--network academia ", "--network otra ")}.items():
        ip = base(a)
        for k, h in (("aqui", "localhost"), ("nombre", "db"), ("numero", ip)): s, c = pide(b, h); out["casos"][f"{r}/{k}"] = dict(orden=f"docker run --rm {b}… psql -h {h}", sale=s, contesta=not c, ip=ip)
        limpia("db")
    uno = base("--network academia "); fuera = corre(["curl", "-sS", "--noproxy", "*", "-m", "3", "http://localhost:5432"])[0]; limpia("db"); d("run -d --name otro --network academia alpine sleep 1000"); dos = base("--network academia "); out["cambia"] = dict(antes=uno, despues=dos, por_nombre=pide("--network academia", "db")[0], desde_fuera=fuera); limpia("otro")
    out["quien"] = dict(resolv=[l for l in d("run --rm --network academia alpine cat /etc/resolv.conf")[0].splitlines() if l.startswith("nameserver")], db=d("run --rm --network academia alpine nslookup db")[0])
    for c in ("una", "otra"): d(f"run -d --name {c} --network academia --network-alias web alpine sleep 1000")
    out["alias"] = dict(ips=sorted(d(f"inspect {c} --format '{{{{range .NetworkSettings.Networks}}}}{{{{.IPAddress}}}}{{{{end}}}}'")[0] for c in ("una", "otra")), dice=d("run --rm --network academia alpine nslookup web")[0]); limpia("una", "otra")
    d("network connect otra db"); out["dos_redes"] = [pide(f"--network {n}", "db")[0] for n in ("academia", "otra")]; limpia("db")
    h = subprocess.Popen([sys.executable, "-c", "import http.server as h\nclass P(h.BaseHTTPRequestHandler):\n def do_GET(s): s.send_response(200); s.end_headers(); s.wfile.write(b'hola desde tu ordenador')\n def log_message(s, *a): pass\nh.HTTPServer(('0.0.0.0', 8090), P).serve_forever()"]); time.sleep(1); w = "alpine wget -T 3 -qO- http://host.docker.internal:8090"
    out["ordenador"] = dict(sin=d(f"run --rm {w}")[0], con=d(f"run --rm --add-host=host.docker.internal:host-gateway {w}")[0]); h.kill(); [d(f"network rm {n}") for n in ("academia", "otra")]; guarda("redes", out)

def claves():
    out = dict(docker=V, clave=CLAVE, maneras={}); limpia("caja", "db")
    hazla(P / "12", "aprobados"); r = lambda *a: d(["run", "--rm", *a, "aprobados"], cwd=P / "12")[0]; out["corte"] = {"": r(), "-e CORTE=7": r("-e", "CORTE=7"), "--env-file examen.env": r("--env-file", "examen.env"), "--env-file examen.env -e CORTE=7": r("--env-file", "examen.env", "-e", "CORTE=7"), "-e CORTE=mucho": r("-e", "CORTE=mucho").splitlines()[-1]}
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); (t / "clave.txt").write_text(CLAVE); (t / ".env").write_text(f"CLAVE={CLAVE}\n"); (t / "limpio").write_text('FROM alpine\nCMD ["sleep", "1000"]\n')
        (t / "env").write_text(f'FROM alpine\nENV CLAVE={CLAVE}\nCMD ["sleep", "1000"]\n'); (t / "arg").write_text('FROM alpine\nARG CLAVE\nRUN test -n "$CLAVE"\nCMD ["sleep", "1000"]\n')
        W = {"env": ("env", [], []), "arg": ("arg", ["--build-arg", f"CLAVE={CLAVE}"], []), "e": ("limpio", [], ["-e", f"CLAVE={CLAVE}"]), "envfile": ("limpio", [], ["--env-file", ".env"]), "archivo": ("limpio", [], ["-v", "./clave.txt:/run/secrets/clave:ro"])}
        for k, (f, b, a) in W.items():
            hazla(t, "mv-caja", "--no-cache", *b, f=t / f); s, c = d(["run", "-d", "--name", "caja", *a, "mv-caja"], cwd=t); assert not c, s
            busca = lambda x: [l.strip().rstrip(",") for l in x.splitlines() if CLAVE in l]; im = [re.sub(r"\s*# buildkit$", "", l) for l in busca(d(["history", "--no-trunc", "--format", "{{.CreatedBy}}", "mv-caja"])[0])]
            escrito = " ".join(["docker build", *b, "-t caja ."]) if b else " ".join(["docker run -d", *a, "caja"])
            out["maneras"][k] = dict(receta=(t / f).read_text().splitlines(), escrito=escrito, ve=dict(imagen=im or busca(d("image inspect mv-caja")[0]), inspect=busca(d("inspect caja")[0]), env=busca(d("exec caja env")[0]), historial=[escrito] if CLAVE in escrito else []), lee=d("exec caja cat /run/secrets/clave")[0] if k == "archivo" else ""); limpia("caja")
        # Postgres lee la clave de un archivo
        d("network create academia"); d(f"run -d --name db --network academia -v ./clave.txt:/run/secrets/clave:ro -e POSTGRES_PASSWORD_FILE=/run/secrets/clave {PG}", cwd=t); espera("db"); time.sleep(.5); en = lambda c: d(["run", "--rm", "--network", "academia", "-e", f"PGPASSWORD={c}", PG, "psql", "-h", "db", "-U", "postgres", "-At", "-c", "select 'dentro'"])[0]
        out["postgres"] = dict(buena=en(CLAVE), mala=en("otra"), inspect=CLAVE in d("inspect db")[0], env=[l for l in d("exec db env")[0].splitlines() if "PASSWORD" in l]); limpia("db"); out["postgres"]["sin_clave"] = d(f"run --rm {PG}")[0]; d("network rm academia")
        # una clave solo mientras se construye
        (t / "sec").write_text('FROM alpine\nRUN --mount=type=secret,id=clave wc -c < /run/secrets/clave\nRUN ls /run/secrets 2>&1 || true\nCMD ["sleep", "1000"]\n'); s = hazla(t, "mv-sec", "--no-cache", "--secret", "id=clave,src=" + str(t / "clave.txt"), f=t / "sec"); d(["save", "mv-sec", "-o", str(t / "x.tar")]); corre(["sh", "-c", "mkdir x && tar xf x.tar -C x && find x -type f | while read f; do zcat -f \"$f\" 2>/dev/null; done > todo"], cwd=t)
        out["construir"] = dict(dice=[m[1] for l in s.splitlines() if (m := re.match(r"^#\d+ [\d.]+ (.*)", l))], en_imagen=CLAVE.encode() in (t / "todo").read_bytes(), historia=d(["history", "--no-trunc", "--format", "{{.CreatedBy}}", "mv-sec"])[0].count(CLAVE), largo=len(CLAVE))
    guarda("claves", out)

for q in sys.argv[1:] or ["sitios", "datos", "puertos", "redes", "claves"]: globals()[q]()
