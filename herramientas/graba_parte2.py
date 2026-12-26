#!/usr/bin/env python3
"""Ejecuta con Docker de verdad lo que cuentan los capítulos 5, 7 y 8 y lo guarda en datos/parte2/*.json.

    python3 herramientas/graba_parte2.py [receta] [pegatinas] [nombres] [pesos] [procesador] [ejercicios]      sin nada, todo

El capítulo 7 necesita dos ordenadores. Aquí son dos motores de Docker en el mismo: el de siempre y otro con su propio almacén, cuya dirección va
en la variable DOCKER_NORA (unix:///…). El registro es la imagen registry:3, en localhost:5000.
DOCKER_BUILD_MAS, como en graba.py. BASES_DE="python:3.14=limpia,…" dice de qué imagen medir una base, si aquí se ha construido con una retocada.
"""
import json, os, pathlib, re, shlex, subprocess, sys, tempfile, time, shutil, urllib.request
R = pathlib.Path(__file__).resolve().parent.parent; P = R / "programas"; SAL = R / "datos/parte2"; MAS = shlex.split(os.environ.get("DOCKER_BUILD_MAS", "")); NORA = os.environ.get("DOCKER_NORA", "")
BASES = dict(x.split("=") for x in os.environ.get("BASES_DE", "").split(",") if x)
def guarda(n, x): SAL.mkdir(parents=True, exist_ok=True); (SAL / f"{n}.json").write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", "utf-8"); print(n)
def corre(a, **k):
    r = subprocess.run(a, capture_output=True, text=True, **k); t = "\n".join(l.rstrip() for l in (r.stderr + r.stdout).splitlines() if not re.match(r"^[0-9a-f]{12}: ", l)); return t.strip("\n"), r.returncode
def d(o, motor="", **k): return corre(["docker", *(["-H", motor] if motor else []), *(shlex.split(o) if isinstance(o, str) else o)], **k)
def construye(carpeta, nombre, f="Dockerfile", *mas):
    t, c = d(["build", *MAS, *mas, "--progress=plain", "-t", nombre, "-f", str(pathlib.Path(carpeta) / f), str(carpeta)])
    return t, c
V = d("version --format '{{.Server.Version}}'")[0]
capas = lambda i: [(re.sub(r"\s*# buildkit$", "", x["CreatedBy"]), int(x["Size"])) for x in map(json.loads, subprocess.run(["docker", "history", "--no-trunc", "--human=false", "--format", "{{json .}}", i], capture_output=True, text=True, check=True).stdout.splitlines())][::-1]

def receta():
    out = dict(docker=V, pasos=[]); antes = []
    for i in (1, 2, 3, 4):
        L = (P / f"05/recetas/{i}.Dockerfile").read_text().splitlines(); t, c = construye(P / "05", "mv-academia", f"recetas/{i}.Dockerfile"); assert not c, t[-800:]
        s, c = d("run --rm mv-academia"); ls = d("run --rm mv-academia ls")[0].split(); out["pasos"].append(dict(receta=L, nueva=[l for l in L if l not in antes], sale=s, falla=bool(c), ls=ls, carpeta=d("run --rm mv-academia pwd")[0])); antes = L
    out["otra"] = {o: d(f"run --rm mv-academia {o}")[0] for o in ("python --version", "ls")}
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); (t / "caja").mkdir(); (t / "fuera.txt").write_text("x"); (t / "caja/notas.csv").write_text("x"); E = {}
        for k, l in (("errata", "COPY nota.csv ."), ("fuera", "COPY ../fuera.txt .")):
            (t / "caja/Dockerfile").write_text(f"FROM alpine\n{l}\n"); s, c = construye(t / "caja", "mv-mal"); assert c; E[k] = dict(linea=l, sale=s.splitlines()[-1])
        out["errores"] = E
        (t / "caja/Dockerfile").write_text('FROM alpine\nRUN echo "esto es RUN"\nCMD ["echo", "esto es CMD"]\n'); s, _ = construye(t / "caja", "mv-cuando", "Dockerfile", "--no-cache"); out["cuando"] = dict(construir=[l.split(" ", 2)[2] for l in s.splitlines() if re.match(r"#\d+ [\d.]+ esto es", l)], arrancar=[d("run --rm mv-cuando")[0] for _ in range(2)])
        shutil.copy(P / "05/turno.py", t / "caja/turno.py"); S = {}
        for k, l in (("lista", 'CMD ["python", "turno.py"]'), ("texto", "CMD python turno.py")):
            (t / "caja/Dockerfile").write_text(f"FROM python:3.14-slim\nCOPY turno.py .\n{l}\n"); s, c = construye(t / "caja", "mv-turno"); assert not c, s[-500:]
            d("run -d --name turno mv-turno"); time.sleep(1.5); uno = d(["exec", "turno", "sh", "-c", "tr '\\0' ' ' < /proc/1/cmdline"])[0]; a = time.time(); d("stop turno"); seg = round(time.time() - a, 1)
            S[k] = dict(linea=l, numero1=uno.strip(), seg=seg, dice=d("logs turno")[0].splitlines(), estado=re.search(r"Exited \(\d+\)", d("ps -a --filter name=turno --format '{{.Status}}'")[0])[0]); d("rm turno")
        out["parar"] = S
        (t / "caja/notas.py").write_text('print("las medias")\n'); (t / "caja/Dockerfile").write_text('FROM python:3.14-slim\nCOPY notas.py .\nENTRYPOINT ["python"]\nCMD ["notas.py"]\n'); construye(t / "caja", "mv-entra"); out["entrada"] = {"": d("run --rm mv-entra")[0], "--version": d("run --rm mv-entra --version")[0]}
    guarda("receta", out)

def pegatinas():
    assert NORA, "falta DOCKER_NORA"; N = "localhost:5000/academia"; H = ["-H", NORA]
    for m in ("", NORA):
        for i in set(d(f"images --no-trunc --filter reference={N} --format '{{{{.ID}}}}'", m)[0].split()): d(f"rmi -f {i}", m)
    d("rm -f registro"); d("run -d --name registro -p 5000:5000 registry:3"); time.sleep(2); letra = {}
    def hub():
        try: T = json.load(urllib.request.urlopen(f"http://{N.split('/')[0]}/v2/academia/tags/list")).get("tags") or []
        except urllib.error.HTTPError: return {}
        def h(t): q = urllib.request.Request(f"http://localhost:5000/v2/academia/manifests/{t}", method="HEAD", headers={"Accept": "application/vnd.oci.image.index.v1+json, application/vnd.oci.image.manifest.v1+json"}); return urllib.request.urlopen(q).headers["Docker-Content-Digest"]
        return {t: h(t) for t in T}
    vistas = {"": set(), NORA: set()}
    def casa(m):
        x = {t: i for t, i in (l.split() for l in d(f"images --no-trunc --filter reference={N} --format '{{{{.Tag}}}} {{{{.ID}}}}'", m)[0].splitlines())}; vistas[m] |= set(x.values())
        quedan = [i for i in vistas[m] if d(f"image inspect {i} --format ok", m)[1] == 0]; return x, quedan
    def estado():
        E = {}
        for n, (tags, ids) in (("tuyo", casa("")), ("registro", (hub(), None)), ("nora", casa(NORA))):
            ids = ids if ids is not None else list(dict.fromkeys(tags.values()))
            for i in ids: letra.setdefault(i, "ABCDEF"[len(letra)])
            E[n] = sorted((dict(letra=letra[i], huella=i.split(":")[1][:12], pegatinas=sorted(t for t, y in tags.items() if y == i)) for i in ids), key=lambda x: x["letra"])
        return E
    with tempfile.TemporaryDirectory() as t:
        c = pathlib.Path(t) / "academia"; shutil.copytree(P / "07", c); pasos = [dict(quien="", orden="", sale="", **estado())]
        def paso(quien, orden, antes=None):
            if antes: antes()
            m = NORA if quien == "nora" else ""; a = shlex.split(orden)[1:]
            if a[0] == "build": s, k = d(["build", *MAS, "-q", *a[1:-1], str(c)]); assert not k, s; s = ""
            else: s, k = d(a, m); s = "" if a[0] == "tag" else s
            s = "\n".join(l for l in s.splitlines() if not re.match(r"^(\s|The push refers|[0-9a-f]{12}: |\s*Info)", l) and l.strip()); pasos.append(dict(quien=quien, orden=orden, sale=s, **estado()))
        arregla = lambda: (c / "media.py").write_text((c / "media.py").read_text().replace("//", "/"))
        paso("tuyo", f"docker build -t {N} ."); paso("tuyo", f"docker push {N}"); paso("nora", f"docker run --rm {N}"); paso("tuyo", f"docker build -t {N} .", arregla); paso("tuyo", f"docker push {N}")
        paso("nora", f"docker run --rm {N}"); paso("nora", f"docker pull {N}"); paso("nora", f"docker run --rm {N}"); paso("tuyo", f"docker tag {N} {N}:1.1"); paso("tuyo", f"docker push {N}:1.1")
    d("rm -f registro"); guarda("pegatinas", dict(docker=V, pasos=pasos))

def nombres():
    T = ["latest", "3", "3.14", "3.14.11", "slim", "3-slim", "3.14-slim", "3.14.11-slim", "alpine"]; out = dict(docker=V, dia=time.strftime("%Y-%m-%d"), python={})
    for t in T: out["python"][t] = d(f"buildx imagetools inspect python:{t} --format '{{{{.Manifest.Digest}}}}'")[0]
    x = json.loads(d("buildx imagetools inspect python:3.14-slim --raw")[0]); out["procesadores"] = ["/".join(y for y in (m["platform"]["os"], m["platform"]["architecture"], m["platform"].get("variant")) if y) for m in x["manifests"] if m["platform"]["os"] != "unknown"]
    out["otro"] = dict(orden="docker run --rm --platform linux/arm64 alpine uname -m", sale=d("run --rm --platform linux/arm64 alpine uname -m")[0].splitlines()[-1]); d("pull -q --platform linux/amd64 alpine"); out["mio"] = d("run --rm alpine uname -m")[0]; out["versiones"] = {t: d(f"run --rm python:{t} python --version")[0].splitlines()[-1] for t in ("slim", "3.14-slim")}; guarda("nombres", out)

def pesos():
    out = dict(docker=V, imagenes={}); D = P / "08"; base = {b: sum(x for _, x in capas(BASES.get(b, b))) for b in ("python:3.14", "python:3.14-slim", "python:3.14-alpine")}; out["bases"] = base
    for n, f, b in (("llena", "pandas", "python:3.14"), ("slim", "pandas-slim", "python:3.14-slim"), ("slim-sin", "pandas-slim-sin", "python:3.14-slim"), ("alpina", "pandas-alpine", "python:3.14-alpine")):
        s, c = construye(D, f"mv-{n}", f"{f}.Dockerfile"); assert not c, s[-900:]; out["imagenes"][n] = dict(receta=(D / f"{f}.Dockerfile").read_text().splitlines(), base=base[b], anade=capas(f"mv-{n}")[-1][1], funciona=d(["run", "--rm", f"mv-{n}", "python", "-c", "import pandas; print(pandas.Series([7, 8]).mean())"])[0])
    du = d(["run", "--rm", "mv-slim-sin", "sh", "-c", "du -sk /usr/local/lib/python3.14/site-packages/* | sort -rn | head -6"])[0]; out["dentro"] = [(l.split("\t")[1].split("/")[-1], int(l.split("\t")[0]) * 1024) for l in du.splitlines()]
    for n in ("una", "dos"):
        s, c = construye(D, f"mv-c-{n}", f"{n}.Dockerfile"); assert not c, s[-900:]; h = capas(f"mv-c-{n}"); out["imagenes"][n] = dict(receta=(D / f"{n}.Dockerfile").read_text().splitlines(), total=sum(x for _, x in h), capas=[x for x in h if x[1]][-3:], sale=d(f"run --rm mv-c-{n}")[0])
    out["sin_terminal"] = d("run --rm mv-c-dos sh")[0]; guarda("pesos", out)

def procesador():
    """Una imagen hecha solo para arm64 llega a un ordenador amd64: por el registro, en un archivo, y hecha para los dos."""
    assert NORA, "falta DOCKER_NORA"; N = "localhost:5000/delmac"; out = dict(docker=V); d("rm -f registro"); d("run -d --name registro -p 5000:5000 registry:3"); time.sleep(2)
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); (t / "Dockerfile").write_text('FROM alpine\nCMD ["uname", "-m"]\n'); prueba = lambda: [l for l in d(f"run --rm {N}", NORA)[0].splitlines() if l.strip()]
        for i in (N, N + ":dos"): d(f"rmi -f {i}", NORA)
        d(["build", "-q", "--platform", "linux/arm64", "-t", N, str(t)]); d(f"push -q {N}"); out["registro"] = next(l for l in prueba() if "manifest" in l)
        d(["save", N, "-o", str(t / "x.tar")]); d(["load", "-i", str(t / "x.tar")], NORA); out["archivo"] = prueba()[-1]; d(f"rmi -f {N}", NORA)
        d(["buildx", "build", "-q", "--platform", "linux/amd64,linux/arm64", "-t", N, "--push", str(t)]); out["los_dos"] = prueba()[-1]; d(f"rmi -f {N}", NORA)
    d("rm -f registro"); guarda("procesador", out)

def ejercicios():
    """Las recetas que salen en los ejercicios y en sus soluciones."""
    out = dict(docker=V)
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); shutil.copytree(P / "05", t, dirs_exist_ok=True); (t / "hola.js").write_text('console.log("Hola")\n'); (t / "hola.go").write_text('package main\n\nimport "fmt"\n\nfunc main() { fmt.Println("Hola") }\n')
        def f(n, x): (t / n).write_text(x); return construye(t, "mv-ej-" + n, n)
        out["node"] = [f("node", 'FROM node:24-alpine\nWORKDIR /app\nCOPY hola.js .\nCMD ["node", "hola.js"]\n')[1], d("run --rm mv-ej-node")[0]]
        out["orden"] = [re.sub(r"^[\d.]+ ", "", l) for l in f("orden", 'FROM python:3.14-slim\nWORKDIR /app\nRUN pip install -r requirements.txt\nCOPY . .\nCMD ["python", "notas.py"]\n')[0].splitlines() if "Could not open" in l][-1]
        f("go", 'FROM golang:1.26 AS taller\nWORKDIR /taller\nCOPY hola.go .\nRUN CGO_ENABLED=0 go build -o hola hola.go\n\nFROM scratch\nCOPY --from=taller /taller/hola /hola\nCMD ["/hola"]\n'); out["go"] = [sum(x for _, x in capas("mv-ej-go")), d("run --rm mv-ej-go")[0]]
        f("purga", "FROM python:3.14-slim\nRUN pip install pandas==3.1.2\nRUN pip cache purge\n"); out["purga"] = [x for _, x in capas("mv-ej-purga")][-2:]
        P5 = "FROM python:3.14-slim\nWORKDIR /app\n"; dice = lambda s: [m[1] for l in s.splitlines() if (m := re.match(r"^#\d+ [\d.]+ (.*)", l))]
        s, c = f("medias", P5 + "COPY . .\nRUN pip install -r requirements.txt\nRUN python notas.py\n"); out["medias_en_run"] = dict(construir=[l for l in dice(s) if re.match(r"(Notas de|2A|2B)", l)], ejecutar=list(d("run --rm mv-ej-medias")))
        f("doscmd", 'FROM alpine\nCMD ["echo", "uno"]\nCMD ["echo", "dos"]\n'); out["dos_cmd"] = d("run --rm mv-ej-doscmd")[0]
        out["cd"] = dice(f("cd", "FROM alpine\nRUN mkdir /app && cd /app && pwd\nRUN pwd\n")[0]); f("sincopiar", P5 + 'CMD ["python", "notas.py"]\n'); out["sin_copiar"] = d("run --rm mv-ej-sincopiar")[0]
        (t / "vacia").mkdir(); out["sin_receta"] = construye(t / "vacia", "mv-ej-vacia")[0].splitlines()[-1].replace(str(t), "")
        shutil.copy(P / "08/sin_pandas.py", t); f("ligera", P5 + 'COPY sin_pandas.py notas.csv ./\nCMD ["python", "sin_pandas.py"]\n'); out["sin_pandas"] = dict(sale=d("run --rm mv-ej-ligera")[0], anade=sum(x for _, x in capas("mv-ej-ligera")[-4:] if x < 1e6))
        s, c = construye(P / "08", "mv-ej-taller", "dos.Dockerfile", "--target", "taller"); out["taller"] = [c, d("run --rm mv-ej-taller ls")[0]]
    out["python"] = {b: d(f"run --rm python:{b} python --version")[0] for b in ("3.14", "3.14-slim", "3.14-alpine")}; out["entero"] = d("run --rm docker.io/library/alpine:latest echo sí")[0]
    out["trae"] = {"llena": d("run --rm python:3.14 which git gcc curl")[0].split(), "slim": d("run --rm python:3.14-slim which git gcc curl")[0].split()}; guarda("ejercicios", out)

quiere = sys.argv[1:] or ["receta", "pegatinas", "nombres", "pesos", "procesador", "ejercicios"]
for q in quiere: globals()[q]()
