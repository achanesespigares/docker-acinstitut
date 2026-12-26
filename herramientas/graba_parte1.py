#!/usr/bin/env python3
"""Ejecuta con Docker de verdad lo que cuentan los capítulos 1 a 4 y guarda lo que contestó en datos/parte1/*.json.

    python3 herramientas/graba_parte1.py            todo, con Docker en marcha (borra los contenedores que haya)
    python3 herramientas/graba_parte1.py extras     solo lo que citan el texto y los ejercicios
    python3 herramientas/graba_parte1.py apagado    solo el mensaje que sale con el motor apagado (hay que apagarlo antes)

Necesita un Linux, y un usuario «nobody» que no pueda usar Docker. DOCKER_BUILD_MAS, como en graba.py.
"""
import json, os, pathlib, re, shlex, statistics, subprocess, sys, time
R = pathlib.Path(__file__).resolve().parent.parent; P = R / "programas/01"; SAL = R / "datos/parte1"; MAS = shlex.split(os.environ.get("DOCKER_BUILD_MAS", ""))
def guarda(n, x): SAL.mkdir(parents=True, exist_ok=True); (SAL / f"{n}.json").write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", "utf-8"); print(n)
def sh(orden, **k):
    """Ejecuta la orden tal cual y devuelve lo que se ve en la terminal: primero los avisos y luego la respuesta. Quita el progreso de las descargas."""
    r = subprocess.run(["bash", "-c", orden], capture_output=True, text=True, **k)
    t = "\n".join(l.rstrip() for l in (r.stderr + r.stdout).splitlines() if not re.match(r"^[0-9a-f]{12}: ", l)); return t.strip("\n"), r.returncode
d = lambda o: sh("docker " + o)[0]

if sys.argv[1:] == ["apagado"]:
    f = SAL / "averias.json"; x = json.loads(f.read_text("utf-8")); t, c = sh("docker ps"); assert c, "Docker sigue en marcha"; x["apagado"] = dict(orden="docker ps", sale=t); guarda("averias", x); sys.exit()

V = d("version --format '{{.Server.Version}}'"); sh("docker rm -f $(docker ps -aq)")

def ordenadores():
    subprocess.run(["docker", "build", "-q", *MAS, "-t", "mv-pandas", str(P)], check=True, capture_output=True)
    O = {"tuyo": ("El tuyo", "mv-pandas", "Europe/Madrid", ["Python 3.14", "con pandas", "hora de Madrid"]), "nora": ("El de Nora", "python:3.14-slim", "Europe/Madrid", ["Python 3.14", "sin pandas", "hora de Madrid"]),
         "aula": ("El del aula", "python:3.9-slim", "Europe/Madrid", ["Python 3.9", "sin pandas", "hora de Madrid"]), "servidor": ("Un servidor viejo", "python:2.7-slim", "UTC", ["Python 2.7", "sin pandas", "hora UTC"])}
    out = dict(docker=V, ordenadores={k: dict(nombre=n, tiene=t, imagen=i) for k, (n, i, z, t) in O.items()}, programas={})
    for f in ("media", "tabla", "dia", "hora"):
        while True:
            m = time.strftime("%H:%M"); s = {}
            for k, (_, img, zona, _) in O.items():
                t, c = sh(f"docker run --rm -e TZ={zona} -v {P}/{f}.py:/clase/{f}.py:ro -w /clase {img} python {f}.py"); s[k] = dict(sale=t, falla=bool(c))
            if f != "hora" or m == time.strftime("%H:%M"): break
        out["programas"][f] = dict(codigo=(P / f"{f}.py").read_text("utf-8").rstrip("\n"), sale=s)
    guarda("ordenadores", out)

def averias():
    f = SAL / "averias.json"; x = json.loads(f.read_text("utf-8")) if f.exists() else {}
    x["docker"] = V; x["sin"] = dict(orden="docker ps", sale=sh("PATH=/nada; docker ps")[0].replace("bash: line 1: ", "bash: "))
    x["permiso"] = dict(orden="docker ps", sale=subprocess.run(["su", "-s", "/bin/bash", "nobody", "-c", "docker ps"], capture_output=True, text=True).stderr.strip())
    x["nombre"] = dict(orden="docker run pyton", sale=d("run pyton")); x["bien"] = dict(orden="docker ps", sale=d("ps")); guarda("averias", x)

def estado():
    im = [i.split(":")[0] for i in d("images --format '{{.Repository}}:{{.Tag}}'").splitlines() if i in ("hello-world:latest", "alpine:latest")]
    cs = []
    for l in d("ps -a --format '{{.Names}}|{{.Image}}|{{.State}}'").splitlines()[::-1]:
        n, i, e = l.split("|"); nuevos = [x[3:] for x in d(f"diff {n}").splitlines() if x.startswith("A ") and x.endswith(".txt")]; cs.append(dict(nombre=n, imagen=i, marcha=e == "running", archivos=nuevos))
    return dict(imagenes=sorted(set(im)), contenedores=cs)
def historia(nombre, ordenes, antes=""):
    sh("docker rm -f $(docker ps -aq)"); sh("docker rmi -f hello-world alpine"); sh(antes) if antes else None
    pasos = [dict(orden="", sale="", seg=0, **estado())]
    for o in ordenes:
        t = time.time(); s, c = sh(o); seg = round(time.time() - t, 1)
        if "Hello from Docker!" in s: s = s[:s.index("This message")].rstrip() + "\n…"
        pasos.append(dict(orden=o, sale=s, seg=seg, mal=bool(c), **estado()))
    guarda(nombre, dict(docker=V, pasos=pasos))

def dentro():
    sh("docker pull -q alpine"); Q = {"nombre": "hostname", "sistema": "grep PRETTY_NAME /etc/os-release", "nucleo": "uname -r", "programas": "ls -d /proc/[0-9]* | wc -l", "archivos": "ls /home", "procesadores": "nproc", "memoria": "grep MemTotal /proc/meminfo"}
    out = dict(docker=V, preguntas={k: dict(orden=o, fuera=sh(o)[0], dentro=sh(f"docker run --rm alpine sh -c '{o}'")[0]) for k, o in Q.items()})
    sh("docker run -d --name siesta alpine sleep 300"); p = dict(dentro=d("exec siesta ps"), fuera=sh("ps -C sleep -o pid,user,args")[0], orden="ps -C sleep -o pid,user,args"); pid = re.search(r"(\d+) root\s+sleep 300", p["fuera"])[1]
    sh(f"kill -9 {pid}"); time.sleep(1); p.update(pid=int(pid), mata=f"kill -9 {pid}", despues=d("ps -a --format 'table {{.Names}}\\t{{.Status}}'")); d("rm siesta"); out["proceso"] = p
    f = lambda q: {k: sh(f"docker run --rm alpine readlink /proc/self/ns/{k}")[0] if q else os.readlink(f"/proc/self/ns/{k}") for k in ("pid", "mnt", "net", "uts", "user")}; out["espacios"] = dict(fuera=f(0), dentro=f(1))
    t = []
    for _ in range(11): a = time.time(); d("run --rm alpine true"); t.append(time.time() - a)
    out["arranque"] = dict(veces=11, mediana=round(statistics.median(t), 2), peor=round(max(t), 2)); out["quien"] = d("run --rm alpine whoami"); a = time.time(); sh("docker run -d --name siesta alpine sleep 300"); a = time.time(); d("stop siesta"); out["parar"] = dict(seg=round(time.time() - a, 1), estado=d("ps -a --format '{{.Status}}'")); d("rm siesta"); guarda("dentro", out)

def extras():
    """Lo que citan el texto y los ejercicios, fuera de los visualizadores."""
    sh("docker rm -f $(docker ps -aq)"); x = dict(docker=V);
    x["media_arreglada"] = {i: sh(f"docker run --rm {i} python -c 'notas = [7, 8]\nprint(sum(notas) / float(len(notas)))'")[0] for i in ("python:3.14-slim", "python:3.9-slim", "python:2.7-slim")}
    x["mal_puesto"] = d("run alpine --name prueba"); sh("docker rm $(docker ps -aq)"); d("run --name reloj alpine date"); x["repetido"] = d("run --name reloj alpine date"); d("rm reloj")
    d("run --name tres alpine sh -c 'exit 3'"); x["sale3"] = d("ps -a --format '{{.Names}} {{.Status}}'"); d("rm tres")
    sh("for i in 1 2 3; do docker run hello-world; done; for i in 1 2; do docker run --rm hello-world; done"); x["cuenta"] = [len(d("ps -q").split()), len(d("ps -aq").split())]; sh("docker rm $(docker ps -aq)")
    def para(op, stop): sh(f"docker run -d {op} --name siesta alpine sleep 300"); a = time.time(); d(f"stop {stop} siesta"); s = round(time.time() - a, 1); e = d("ps -a --format '{{.Status}}'"); d("rm siesta"); return dict(seg=s, estado=e)
    x["parar"] = dict(normal=para("", ""), t1=para("", "-t 1"), init=para("--init", "")); x["reloj"] = d("run --rm --name reloj alpine date")
    x["sistemas"] = {i: d(f"run --rm {i} sh -c 'uname -r; grep PRETTY_NAME /etc/os-release'").splitlines() for i in ("alpine", "debian:13-slim")}; x["version"] = d("--version"); guarda("extras", x)

if sys.argv[1:] == ["extras"]: extras(); sys.exit()
ordenadores(); averias()
historia("primero", ["docker run hello-world", "docker ps", "docker ps -a", "docker run hello-world", "docker run -d --name siesta alpine sleep 300", "docker ps", "docker stop siesta", "docker start siesta", "docker rm -f siesta", "docker container prune -f"])
historia("hermanos", ['docker run --name uno alpine sh -c "echo hola > nota.txt; cat nota.txt"', "docker run --name dos alpine cat nota.txt", "docker diff uno", "docker rm uno dos"], "docker pull -q alpine")
dentro(); extras()
