#!/usr/bin/env python3
"""Construye las imágenes del capítulo 6 con Docker de verdad y guarda lo que pasó en datos/capas/*.json.

    python3 herramientas/graba.py

Vacía antes la caché de construcción (docker builder prune), para que nada venga de una vez anterior.
Si hace falta pasar algo más a «docker build» (un proxy, por ejemplo), va en la variable DOCKER_BUILD_MAS.
"""
import json, os, pathlib, re, shlex, shutil, subprocess, tarfile, tempfile, time
R = pathlib.Path(__file__).resolve().parent.parent; P = R / "programas/06"; SAL = R / "datos/capas"; MAS = shlex.split(os.environ.get("DOCKER_BUILD_MAS", ""))
def d(*a, **k): return subprocess.run(["docker", *a], capture_output=True, text=True, check=True, **k).stdout
def construye(carpeta, nombre):
    t = time.time(); r = subprocess.run(["docker", "build", *MAS, "--progress=plain", "-t", nombre, str(carpeta)], capture_output=True, text=True); seg = time.time() - t
    if r.returncode: raise SystemExit(r.stderr[-2000:])
    pasos, guarda = {}, 0.0
    for l in r.stderr.splitlines():
        if m := re.match(r"#(\d+) \[(?:stage-\d+ )?\s*(\d+)/(\d+)\] (.+)", l): pasos[m[1]] = (int(m[2]), dict(orden=m[4].split("@sha256")[0].replace("docker.io/library/", ""), estado=None, seg=None))
        elif m := re.match(r"#(\d+) exporting to image", l): guarda = m[1]
        elif (m := re.match(r"#(\d+) CACHED", l)) and m[1] in pasos: pasos[m[1]][1].update(estado="guardada", seg=0)
        elif m := re.match(r"#(\d+) DONE ([\d.]+)s", l):
            if m[1] in pasos:
                x = pasos[m[1]][1]
                if x["estado"] != "guardada": x.update(estado="hecha", seg=float(m[2]))
            elif m[1] == guarda: guarda = float(m[2])
    ps = [x for _, x in sorted(pasos.values(), key=lambda y: y[0])]
    if ps[0]["orden"].startswith("FROM"): ps[0].update(estado="guardada", seg=0)      # la base ya está en el ordenador
    return dict(pasos=ps, guardar=guarda if isinstance(guarda, float) else 0.0, total=round(seg, 1))
def historia(img):
    f = [json.loads(l) for l in d("history", "--no-trunc", "--human=false", "--format", "{{json .}}", img).splitlines()][::-1]
    return [dict(orden=re.sub(r"^RUN /bin/sh -c ", "RUN ", re.sub(r"\s*# buildkit$", "", x["CreatedBy"])), bytes=int(x["Size"])) for x in f]
def guarda(n, x): SAL.mkdir(parents=True, exist_ok=True); (SAL / f"{n}.json").write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", "utf-8"); print(n)

V = d("version", "--format", "{{.Server.Version}}").strip(); BASE = "python:3.14-slim"
PESA = os.environ.get("BASE_DE", BASE)      # de qué imagen se mide la base, si aquí se ha construido con una retocada (certificados de una red)
CAMBIOS = {
    "nada": ("Nada", None),
    "programa": ("Una palabra de notas.py", lambda c: (c / "notas.py").write_text((c / "notas.py").read_text().replace("Notas de la academia", "Notas del trimestre"))),
    "datos": ("Una nota de notas.csv", lambda c: (c / "notas.csv").write_text((c / "notas.csv").read_text().replace("4.8", "5.0"))),
    "lista": ("Una librería más en requirements.txt", lambda c: (c / "requirements.txt").write_text("pandas==3.1.2\nopenpyxl==3.1.5\n")),
    "apuntes": ("apuntes.txt, que el programa no usa", lambda c: (c / "apuntes.txt").write_text("Llamar a la academia el martes.\n")),
    "tocar": ("Solo la fecha de notas.py", lambda c: os.utime(c / "notas.py", (1.7e9, 1.7e9))),
}
def recetas():
    out = {}
    for rec in ("receta-1", "receta-2"):
        with tempfile.TemporaryDirectory() as t:
            c = pathlib.Path(t) / rec; shutil.copytree(P / rec, c); original = {f.name: f.read_bytes() for f in c.iterdir()}
            x = dict(receta=(c / "Dockerfile").read_text().splitlines(), primera=construye(c, f"mv-{rec}"), cambios={})
            x["sale"] = d("run", "--rm", f"mv-{rec}"); x["capas"] = historia(f"mv-{rec}")[len(historia(BASE)):]
            for k, (n, f) in CAMBIOS.items():
                if f: f(c)
                x["cambios"][k] = dict(nombre=n, **construye(c, f"mv-{rec}"))
                for a, b in original.items(): (c / a).write_bytes(b)
                construye(c, f"mv-{rec}")                                            # vuelve al punto de partida
            if rec == "receta-1":                                                    # con .dockerignore, los apuntes no entran
                (c / ".dockerignore").write_text("apuntes.txt\n"); construye(c, "mv-ignora"); CAMBIOS["apuntes"][1](c)
                x["ignora"] = dict(nombre="apuntes.txt, con .dockerignore", **construye(c, "mv-ignora"))
            out[rec] = x; print(rec, {k: v["total"] for k, v in x["cambios"].items()})
    return out
def comunes():
    """Cuántas láminas tienen en común las dos imágenes, comparando sus huellas."""
    a, b, base = ([*json.loads(d("image", "inspect", "--format", "{{json .RootFS.Layers}}", n))] for n in ("mv-receta-1", "mv-receta-2", BASE))
    iguales = [x for x, y in zip(a, b) if x == y]
    return dict(una=len(a), otra=len(b), iguales=len(iguales), base=len(base), workdir=len(iguales) == len(base) + 1)
def borra():
    out = {}
    base = sum(c["bytes"] for c in historia(PESA))
    for n in ("borrar-2", "borrar-1"):
        construye(P / n, f"mv-{n}"); h = historia(f"mv-{n}"); k = len(historia(BASE))
        out[n] = dict(receta=(P / n / "Dockerfile").read_text().splitlines(), base=base, capas=h[k:], total=base + sum(c["bytes"] for c in h[k:]), esta=d("run", "--rm", f"mv-{n}", "sh", "-c", "ls datos.zip 2>&1 || true").strip())
    construye(P / "clave", "mv-clave"); dentro = subprocess.run(["docker", "run", "--rm", "mv-clave", "cat", "clave.txt"], capture_output=True, text=True).stderr.strip()
    with tempfile.TemporaryDirectory() as t:
        d("save", "mv-clave", "-o", f"{t}/i.tar"); hallada = None
        with tarfile.open(f"{t}/i.tar") as T:
            for m in T.getmembers():
                if m.isfile() and m.size > 100:
                    try:
                        with tarfile.open(fileobj=T.extractfile(m)) as L:
                            for q in L.getmembers():
                                if q.name.endswith("clave.txt") and q.isfile() and q.size: hallada = L.extractfile(q).read().decode().strip()
                    except tarfile.ReadError: pass
    out["clave"] = dict(receta=(P / "clave/Dockerfile").read_text().splitlines(), dentro=dentro, capa=hallada)
    construye(P / "fecha", "mv-fecha"); a = d("run", "--rm", "mv-fecha", "cat", "construida.txt").strip(); time.sleep(3); construye(P / "fecha", "mv-fecha"); b = d("run", "--rm", "mv-fecha", "cat", "construida.txt").strip()
    out["fecha"] = dict(primera=a, segunda=b); return out
if __name__ == "__main__":
    d("builder", "prune", "-af")
    guarda("recetas", dict(docker=V, base=sum(c["bytes"] for c in historia(PESA)), **recetas(), comunes=comunes()))
    guarda("borrar", dict(docker=V, **borra()))
