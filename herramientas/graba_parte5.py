#!/usr/bin/env python3
"""Ejecuta de verdad lo que cuentan los capítulos 19 a 25 y lo guarda en datos/parte5/*.json.

    DOCKER_NORA=unix:///ruta/al/otro.sock python3 herramientas/graba_parte5.py [monta] [caidas] [piezas] [copias] [noarranca] [direccion] [relevo] [guardado] [puerta] [ejercicios]

Hacen falta Docker con Compose, kind, kubectl y PyYAML. «monta» crea el clúster de programas/20/tres.yaml y mete las imágenes; las demás lo usan.
PUERTA_FUERA es la orden para ejecutar cloud-provider-kind sin contenedor, por si la máquina de grabar no tiene IPv6.
DOCKER_NORA es un segundo motor de Docker, que se apaga y se enciende en «caidas»: NORA_APAGA y NORA_ENCIENDE son las órdenes para hacerlo.
KIND_MAS es un YAML con ajustes para la máquina en la que se graba (aquí, cgroup v1); no cambia nada de lo que se cuenta.
Las cuatro versiones de la web salen de programas/19: la 2 es buena, la 3 no arranca (una errata en un import) y la 4 arranca y no contesta (una errata al responder).
"""
import base64, collections, http.client, json, os, pathlib, re, shlex, shutil, subprocess, sys, tempfile, threading, time
import yaml
R = pathlib.Path(__file__).resolve().parent.parent; P = R / "programas"; SAL = R / "datos/parte5"; NORA = os.environ.get("DOCKER_NORA", ""); C = "academia"
def guarda(n, x): SAL.mkdir(parents=True, exist_ok=True); (SAL / f"{n}.json").write_text(json.dumps(x, ensure_ascii=False, indent=1) + "\n", "utf-8"); print(n, flush=True)
def corre(a, **k): r = subprocess.run(a, capture_output=True, text=True, errors="replace", **k); return "\n".join(l.rstrip() for l in (r.stdout + r.stderr).splitlines()).strip("\n"), r.returncode
def d(o, h="", **k): return corre(["docker", *(["-H", h] if h else []), *(shlex.split(o) if isinstance(o, str) else o)], **k)
def k(o, **x): return corre(["kubectl", "--context", f"kind-{C}", *(shlex.split(o) if isinstance(o, str) else o)], **x)
def kj(o): return json.loads(k(o + " -o json")[0])
def espera(q, t=60, cada=.2):
    f = time.time() + t
    while time.time() < f:
        if q(): return True
        time.sleep(cada)
    return False
VER = lambda: dict(docker=d("version --format '{{.Server.Version}}'")[0], kubernetes=json.loads(k("version -o json")[0])["serverVersion"]["gitVersion"].lstrip("v"), kind=corre(["kind", "version"])[0].split()[1].lstrip("v"))
def visto(o, r, t=120):
    """Repite la orden hasta que aparece algo, y devuelve justo esa salida."""
    f = time.time() + t
    while True:
        s = k(o)[0]
        if re.search(r, s) or time.time() > f: return s
        time.sleep(.3)
def pods(sel="app=web"): return [dict(nombre=p["metadata"]["name"], nodo=p["spec"].get("nodeName", ""), ip=p["status"].get("podIP", ""), listo=all(c["ready"] for c in p["status"].get("containerStatuses") or [{"ready": False}]), veces=sum(c["restartCount"] for c in p["status"].get("containerStatuses") or []), yendose="deletionTimestamp" in p["metadata"], estado=next((w["reason"] for c in p["status"].get("containerStatuses") or [] for q, w in c["state"].items() if q == "waiting"), p["status"]["phase"])) for p in kj(f"get pods -l {sel}")["items"]]
def quietos(n, sel="app=web", t=90): return espera(lambda: (lambda l: len(l) == n and all(x["listo"] and not x["yendose"] for x in l))(pods(sel)), t)
def una(host="127.0.0.1", puerto=8080, ruta="/", tope=2, cab={}):
    """Una petición, con conexión nueva. Devuelve (versión, quién) o (None, por qué no)."""
    try: c = http.client.HTTPConnection(host, puerto, timeout=tope); c.request("GET", ruta, headers=cab); r = c.getresponse(); t = r.read().decode(); m = re.match(r"Versión (\d+), desde (\S+)", t); return (int(m[1]), m[2]) if m else (None, f"{r.status} {t.strip()[:80]}")
    except TimeoutError: return None, "tarda"
    except (http.client.RemoteDisconnected, ConnectionResetError): return None, "corta"
    except OSError: return None, "nadie"
class Sonda:
    """Pregunta cada «cada» segundos, sin esperar a la anterior, y apunta qué le contestan."""
    def __init__(s, cada=.1, **a): s.cada, s.a, s.r, s.sigue = cada, a, [], True; s.t0 = time.time(); s.h = threading.Thread(target=s.va, daemon=True); s.h.start()
    def va(s):
        i = 0
        while s.sigue: threading.Thread(target=s.p, args=(i * s.cada,), daemon=True).start(); i += 1; time.sleep(max(0, s.t0 + i * s.cada - time.time()))
    def p(s, t): v, q = una(**s.a); s.r.append((round(t, 2), v, q))
    def acaba(s, hasta): time.sleep(max(0, s.t0 + hasta - time.time())); s.sigue = False; time.sleep(2.3); return sorted(x for x in s.r if x[0] < hasta)
def trozos(r, hasta, paso=.5):      # cuántas han ido bien, por versión, y cuántas no, en cada medio segundo
    sal = []
    for i in range(int(hasta / paso)): x = [v for t, v, q in r if i * paso <= t < (i + 1) * paso]; sal.append({**{str(v): n for v, n in collections.Counter(y for y in x if y).items()}, **({"mal": x.count(None)} if None in x else {})})
    return sal
def malas(r): x = [t for t, v, q in r if v is None]; return dict(cuantas=len(x), de=len(r), primera=x[0] if x else None, ultima=x[-1] if x else None, por=dict(collections.Counter(q for t, v, q in r if v is None)))

def seguido(t):      # hasta qué segundo falla sin pasar cinco seguidos bien
    i = next(i for i, x in enumerate(t) if x.get("mal")); fin = i
    while i < len(t) and i - fin <= 10: fin = i if t[i].get("mal") else fin; i += 1
    return (fin + 1) / 2
def imagenes(h=""):
    for v in "1234":
        with tempfile.TemporaryDirectory() as t:
            c = pathlib.Path(t) / "web"; shutil.copytree(P / "19", c); w = c / "web.py"; s = w.read_text().replace("VERSION = 1", f"VERSION = {v}")
            if v == "3": s = s.replace("import signal, socket", "import signal, soket")
            if v == "4": s = s.replace("        self.send_response(200)", "        quien = socket.gethostnme()\n        self.send_response(200)")
            w.write_text(s); x, e = d(["build", "-q", "-t", f"academia-web:{v}", str(c)], h); assert not e, x
def monta():
    c = yaml.safe_load((P / "20/tres.yaml").read_text()); m = os.environ.get("KIND_MAS"); c.update(yaml.safe_load(open(m)) if m else {})
    corre(["kind", "delete", "cluster", "--name", C]); f = tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False); yaml.safe_dump(c, f); f.close(); t = time.time(); s, e = corre(["kind", "create", "cluster", "--name", C, "--config", f.name]); assert not e, s; crea = round(time.time() - t)
    imagenes(); s, e = corre(["kind", "load", "docker-image", *[f"academia-web:{v}" for v in "1234"], "--name", C]); assert not e, s; a = tempfile.mktemp(suffix=".tar"); d(["save", "--platform", "linux/amd64", "-o", a, "alpine:latest"]); s, e = corre(["kind", "load", "image-archive", a, "--name", C]); os.unlink(a); assert not e, s
    assert espera(lambda: k("get nodes")[0].count(" Ready ") == 3 and all(x["listo"] for x in pods("k8s-app=kube-dns -n kube-system")), 120)
    time.sleep(20); g = lambda n: float(re.match(r"([\d.]+)(\w+)", d(f"stats --no-stream --format '{{{{.MemUsage}}}}' {C}-{n}")[0])[1]) * (1024 if "GiB /" in d(f"stats --no-stream --format '{{{{.MemUsage}}}}' {C}-{n}")[0] else 1)
    d("run -d --rm --name mide academia-web:1"); time.sleep(5); pagina = round(float(d("stats --no-stream --format '{{.MemUsage}}' mide")[0].split("MiB")[0])); d("rm -f mide")
    guarda("monta", {**VER(), "crea": crea, "pagina": pagina, "cajas": d("ps --filter label=io.x-k8s.kind.cluster --format '{{.Names}}\t{{.Image}}\t{{.Status}}'")[0], "nodos": k("get nodes")[0], "programas": k("get pods -n kube-system -o custom-columns=NOMBRE:.metadata.name,NODO:.spec.nodeName --no-headers")[0].splitlines(), "memoria": {n: round(g(n)) for n in ("control-plane", "worker", "worker2")}, "imagen": round(int(d(["image", "inspect", d(f"inspect {C}-worker --format '{{{{.Image}}}}'")[0], "--format", "{{.Size}}"])[0]) / 1e6)})

def despliega(f, n=3):
    k("delete deployment --all --wait=true"); espera(lambda: not pods(), 60); k(f"apply -f {P}/22/servicio.yaml"); k(["apply", "-f", str(f)]); assert quietos(n), pods(); assert espera(lambda: all(una()[0] for _ in range(6)), 20)
def repartidas():      # las tres copias en dos máquinas; si no, se repite
    for _ in range(6):
        if len({p["nodo"] for p in pods()}) == 2: return
        k("delete pods -l app=web"); assert quietos(3)
    raise SystemExit("no se reparten")
def caidas():
    solo_estos = os.environ.get("CAIDAS", "programa borrar colgar version apagar").split(); viejo = SAL / "caidas.json"      # con CAIDAS se repiten solo algunas: «apagar», o «kubernetes/apagar»
    T, F = 5, 40; out = {**(json.loads(viejo.read_text()) if "CAIDAS" in os.environ else dict(casos={})), **VER(), "cuando": T}; y = (P / "19/compose.yaml").read_text().replace("127.0.0.1:8080", "127.0.0.1:8081"); t = pathlib.Path(tempfile.mkdtemp()); shutil.copytree(P / "19", t / "academia"); (t / "academia/compose.yaml").write_text(y)
    imagenes(NORA); comp = lambda *o: corre(["docker", "-H", NORA, "compose", "--project-directory", str(t / "academia"), *o]); solo = "run -d --name web -p 127.0.0.1:8081:8000 academia-web:"
    def apaga(): corre(["sh", "-c", os.environ["NORA_APAGA"]]); time.sleep(20); corre(["sh", "-c", os.environ["NORA_ENCIENDE"]])
    H = {"docker": dict(prepara=lambda: d(solo + "1", NORA), quita=lambda: d("rm -f web", NORA), programa=lambda: d("exec web sh -c 'kill 1'", NORA), borrar=lambda: d("rm -f web", NORA), colgar=lambda: una(puerto=8081, ruta="/cuelga", tope=.2), version=lambda: (d("rm -f web", NORA), d(solo + "2", NORA)), apagar=apaga, a=dict(puerto=8081)),
         "compose": dict(prepara=lambda: comp("up", "-d"), quita=lambda: comp("down"), programa=lambda: comp("exec", "web", "sh", "-c", "kill 1"), borrar=lambda: comp("rm", "-sf", "web"), colgar=lambda: una(puerto=8081, ruta="/cuelga", tope=.2), version=lambda: ((t / "academia/compose.yaml").write_text(y.replace("web:1", "web:2").replace("    build: .\n", "")), comp("up", "-d"), (t / "academia/compose.yaml").write_text(y)), apagar=apaga, a=dict(puerto=8081)),
         "kubernetes": dict(prepara=lambda: (despliega(P / "23/web.yaml"), repartidas(), time.sleep(2)), quita=lambda: None, programa=lambda: k(f"exec {pods()[0]['nombre']} -- sh -c 'kill 1'"), borrar=lambda: k(f"delete pod {pods()[0]['nombre']} --wait=false"), colgar=lambda: una(ruta="/cuelga", tope=.2), version=lambda: k("set image deployment/web web=academia-web:2"), apagar=lambda: d(f"stop -t 1 {C}-worker"), a={})}
    nodos = lambda: k("get nodes")[0].count(" Ready ") == 3
    for s, h in H.items():
        for q in ("programa", "borrar", "colgar", "version", "apagar"):
            if q not in solo_estos and f"{s}/{q}" not in solo_estos: continue
            largo = (s, q) == ("kubernetes", "apagar"); f = 100 if largo else F; van = []      # apagar una máquina del clúster se hace tres veces, y se enseña la de en medio
            for _ in range(3 if largo else 1):
                h["quita"](); h["prepara"](); assert espera(lambda: una(**h["a"])[0], 30), (s, q); time.sleep(1)
                z = Sonda(**h["a"]); time.sleep(T); h[q](); r = z.acaba(f); van.append(dict(trozos=trozos(r, f), malas=malas(r))); print(s, q, van[-1]["malas"], flush=True)
                if s == "compose" and q == "colgar": out["compose_dice"] = comp("ps", "-a", "--format", "{{.Status}}")[0]
                if largo: out["nodo_fuera"] = dict(nodos=k("get nodes")[0], pods=k("get pods -o wide")[0]); d(f"start {C}-worker"); assert espera(nodos, 120); time.sleep(10)
            van.sort(key=lambda x: x["malas"]["cuantas"]); out["casos"][f"{s}/{q}"] = van[len(van) // 2]
            if largo: out["maquina"] = [dict(x["malas"], seguido=seguido(x["trozos"]) - T) for x in van]
        h["quita"]()
    guarda("caidas", out)

def relevo():
    T, F = 3, 30; out = dict(**VER(), cuando=T, casos={})
    for m, f in (("sin", "21/web.yaml"), ("con", "23/web.yaml")):
        for v in "234":
            despliega(P / f); time.sleep(1); z = Sonda(.05); time.sleep(T); k(f"set image deployment/web web=academia-web:{v}"); r = z.acaba(F); x = k("rollout status deployment/web --timeout=1s"); l = [dict(p, version=int(q["spec"]["containers"][0]["image"][-1])) for p, q in zip(pods(), kj("get pods -l app=web")["items"])]
            c = out["casos"][f"{m}/{v}"] = dict(trozos=trozos(r, F), malas=malas(r), dice=x[0].splitlines()[-1], codigo=x[1], pods=l); print(m, v, c["malas"], c["dice"], flush=True)
            if v != "2": z = Sonda(.05); time.sleep(1); t = time.time(); c["vuelve"] = k("rollout undo deployment/web")[0]; quietos(3); c["tarda"] = round(time.time() - t, 1); r = z.acaba(time.time() - z.t0 + 1); c["tras"] = malas(r)
    despliega(P / "23/web.yaml"); k("set image deployment/web web=academia-web:2"); quietos(3); time.sleep(3); out["historia"] = k("rollout history deployment/web")[0]; out["conjuntos"] = [x.split()[:4] for x in k("get replicasets --no-headers")[0].splitlines()]
    guarda("relevo", out)

def piezas():
    """Se apaga una de las piezas que mandan, y se mira qué deja de funcionar."""
    out = dict(**VER(), casos={}); M = {"ninguna": "", "api": "kube-apiserver", "planificador": "kube-scheduler", "controlador": "kube-controller-manager"}; en = lambda s: d(["exec", f"{C}-control-plane", "sh", "-c", s])
    for q, n in M.items():
        despliega(P / "23/web.yaml"); time.sleep(1); v = pods()[0]["nombre"]
        if n: en(f"mkdir -p /tmp/fuera; mv /etc/kubernetes/manifests/{n}.yaml /tmp/fuera/"); espera(lambda: n not in en("crictl ps -o json | grep -o kube-[a-z-]* | sort -u")[0].split(), 60, 1); time.sleep(3)
        r = [una() for _ in range(20)]; bien = sum(x is not None for x, _ in r); out["casos"][f"{q}/web"] = dict(orden="curl http://localhost:8080", sale=f"{next((f'Versión {x}, desde {y}' for x, y in r if x), r[0][1])}\n\n(20 peticiones: {bien} contestadas)", puede=bien == 20)
        s, e = k("get pods --request-timeout=5s"); out["casos"][f"{q}/kubectl"] = dict(orden="kubectl get pods", sale=s.splitlines()[-1] if e else s, puede=not e)
        s, e = k(f"delete pod {v} --wait=false --request-timeout=5s"); time.sleep(20); l = [] if e else pods(); ok = not e and sum(p["listo"] and not p["yendose"] for p in l) == 3; out["casos"][f"{q}/repone"] = dict(orden=f"kubectl delete pod {v}", sale=(s.splitlines()[-1] if e else s + "\n\nA los 20 segundos:\n" + k("get pods")[0]), puede=ok); print(q, bien, not e, ok, flush=True)
        if n: en("mv /tmp/fuera/*.yaml /etc/kubernetes/manifests/"); assert espera(lambda: not k("get nodes")[1] and n in en("crictl ps -o json | grep -o kube-[a-z-]* | sort -u")[0].split(), 90, 1); time.sleep(8)
    guarda("piezas", out)

def copias():
    k("delete deployment --all --wait=true"); espera(lambda: not pods(), 60); espera(lambda: k("get nodes")[0].count(" Ready ") == 3); out = dict(**VER(), pasos=[]); f = str(P / "21/web.yaml")
    def paso(orden, n, sel="app=web", haz=None):
        t = time.time(); s, e = (k(haz or orden.removeprefix("kubectl ")) if orden else ("", 0)); quietos(n); out["pasos"].append(dict(orden=orden, sale=s.replace(f, "web.yaml"), tarda=round(time.time() - t, 1), pods=[{q: p[q] for q in ("nombre", "nodo", "veces", "ip")} for p in pods()], sueltos=[p["nombre"] for p in pods("run=suelto")])); return pods()
    paso("", 0); l = paso("kubectl apply -f web.yaml", 3, haz=["apply", "-f", f])
    if len({p["nodo"] for p in l}) == 1: repartidas(); out["pasos"][-1]["pods"] = [{q: p[q] for q in ("nombre", "nodo", "veces", "ip")} for p in pods()]; l = pods()
    l = paso(f"kubectl delete pod {l[0]['nombre']}", 3); v = l[1]["nombre"]; t = time.time(); k(["exec", v, "--", "sh", "-c", "kill 1"]); espera(lambda: any(p["veces"] for p in pods()), 30); quietos(3); out["pasos"].append(dict(orden=f"kubectl exec {v} -- sh -c 'kill 1'", sale="", tarda=round(time.time() - t, 1), pods=[{q: p[q] for q in ("nombre", "nodo", "veces", "ip")} for p in pods()], sueltos=[]))
    paso("kubectl scale deployment/web --replicas=5", 5); paso("kubectl scale deployment/web --replicas=2", 2); paso("kubectl delete pods -l app=web", 2); paso("kubectl delete deployment web", 0)
    k("run suelto --image=academia-web:1"); espera(lambda: any(p["listo"] for p in pods("run=suelto")), 30); out["pasos"].append(dict(orden="kubectl run suelto --image=academia-web:1", sale="pod/suelto created", tarda=0, pods=[], sueltos=["suelto"], nodo=pods("run=suelto")[0]["nodo"])); s = k("delete pod suelto --wait=true")[0]; time.sleep(10); out["pasos"].append(dict(orden="kubectl delete pod suelto", sale=s, tarda=0, pods=[], sueltos=[p["nombre"] for p in pods("run=suelto")]))
    despliega(P / "21/web.yaml"); v = pods()[0]["nombre"]; k(f"label pod {v} app=castigado --overwrite"); quietos(3); out["etiqueta"] = dict(quien=v, web=len(pods()), castigado=[p["nombre"] for p in pods("app=castigado")]); k("delete pod -l app=castigado"); guarda("copias", out)

def noarranca():
    """Una imagen que no está y un programa que se cae al empezar: qué estados se ven en un minuto, y dónde se lee el porqué."""
    out = dict(**VER())
    for n, v in (("sin_imagen", 9), ("roto", 3)):
        k(["create", "deployment", "mal", f"--image=academia-web:{v}"]); f, e = time.time() + 60, []
        while time.time() < f:
            x = k("get pods -l app=mal --no-headers")[0].split()
            if len(x) > 3 and x[2] not in e: e.append(x[2])
            time.sleep(.3)
        s = k("describe pod -l app=mal")[0]; out[n] = dict(estados=e, veces=int(k("get pods -l app=mal --no-headers")[0].split()[3]), registro=k("logs -l app=mal --tail=1")[0], avisa=[re.sub(r"^\S+ +(\S+) .*?kubelet +", r"\1: ", y.strip()) for y in s[s.index("Events:"):].splitlines() if y.strip().startswith("Warning")]); k("delete deployment mal"); espera(lambda: not pods("app=mal"))
    guarda("noarranca", out)

def direccion():
    despliega(P / "23/web.yaml"); repartidas(); out = dict(**VER(), casos={}); time.sleep(3); g = ["get", "service", "web", "-o", "jsonpath={.spec.clusterIP}"]; l = pods(); out["antes"] = dict(servicio=k(g)[0], pods=l); k("delete pods -l app=web"); quietos(3); out["despues"] = dict(servicio=k(g)[0], pods=pods())
    k("create namespace otro"); [k(["run", "curioso", "-n", n, "--image=alpine", "--image-pull-policy=IfNotPresent", "--command", "--", "sleep", "infinity"]) for n in ("default", "otro")]; espera(lambda: all('"Running"' in k(f"get pod curioso -n {n} -o json")[0] for n in ("default", "otro")), 60); time.sleep(3)
    ip = pods()[0]["ip"]; U = {"ip": f"http://{ip}:8000", "corto": "http://web", "largo": "http://web.default", "puerto": "http://localhost:8080"}
    for n, w in (("mismo", "default"), ("otro", "otro"), ("tu", "")):
        for q, u in U.items():
            if w: s, e = k(["exec", "curioso", "-n", w, "--", "wget", "-T", "3", "-qO-", u]); s = "\n".join(x for x in s.splitlines() if not x.startswith("command terminated"))
            else: s, e = corre(["curl", "-sS", "-m", "3", "--noproxy", "*", u])
            out["casos"][f"{n}/{q}"] = dict(orden=("wget -qO- " if w else "curl ") + u, sale=s, contesta=not e)
    s = k(["exec", "curioso", "--", "sh", "-c", "for i in $(seq 1 300); do wget -T 3 -qO- http://web; done"])[0]; out["reparto"] = [re.search(r"desde (\S+)", x)[1] for x in s.splitlines() if "desde" in x]; out["resolv"] = [x for x in k(["exec", "curioso", "--", "cat", "/etc/resolv.conf"])[0].splitlines()]
    p = subprocess.Popen(["kubectl", "--context", f"kind-{C}", "port-forward", "service/web", "9090:80"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(3); out["atajo"] = [una(puerto=9090)[1] for _ in range(30)]; p.kill()
    # un selector mal escrito, y un LoadBalancer sin nadie que lo atienda
    k(["patch", "service", "web", "-p", '{"spec":{"selector":{"app":"wed"}}}']); time.sleep(3); out["selector"] = dict(puntos=k("get endpointslices -l kubernetes.io/service-name=web")[0], sale=k(["exec", "curioso", "--", "wget", "-T", "3", "-qO-", "http://web"])[0].splitlines()[0]); k(f"apply -f {P}/22/servicio.yaml"); k(["expose", "deployment", "web", "--name=fuera", "--type=LoadBalancer", "--port=80", "--target-port=8000"]); time.sleep(8); out["fuera"] = k("get service fuera")[0]; k("delete service fuera"); out["servicio"] = k("get service web")[0]; k("delete pod curioso --now"); k("delete namespace otro"); guarda("direccion", out)

def guardado():
    y = P / "24"; k("delete deployment --all"); k("delete pvc --all"); k(f"apply -f {y}/ajustes.yaml -f {y}/notas.yaml"); s = "app=notas"; assert quietos(1, s), k("describe pods")[0][-1500:]; out = dict(**VER(), casos={}); quien = lambda: next(p["nombre"] for p in pods(s) if not p["yendose"]); en = lambda o: k(["exec", quien(), "--", "sh", "-c", o]); D = {"caja": "/tmp", "pod": "/del-pod", "reclamado": "/reclamado"}
    def muere(): k(["exec", quien(), "--", "sh", "-c", "kill 1"]); espera(lambda: any(p["veces"] for p in pods(s)), 60)
    H = {"cae": muere, "borra": lambda: k(f"delete pod {quien()}"), "todo": lambda: (k("delete deployment notas"), espera(lambda: not pods(s)), k(f"apply -f {y}/notas.yaml"))}; O = {"cae": "kubectl exec notas-… -- sh -c 'kill 1'", "borra": "kubectl delete pod notas-…", "todo": "kubectl delete deployment notas\n$ kubectl apply -f notas.yaml"}
    for h, f in H.items():
        for c in D.values(): en(f"echo 'Nora 10' > {c}/notas.txt")
        f(); assert quietos(1, s); time.sleep(1)
        for n, c in D.items(): r, e = en(f"cat {c}/notas.txt"); out["casos"][f"{n}/{h}"] = dict(orden=O[h], pide=f"kubectl exec notas-… -- cat {c}/notas.txt", sale=r.splitlines()[0], contesta=not e)
    # cambiar un ajuste: por variable y por archivo
    k(["patch", "configmap", "ajustes", "-p", '{"data":{"CORTE":"7"}}']); t = time.time(); espera(lambda: en("cat /ajustes/CORTE")[0] == "7", 150, 1); a = dict(archivo=en("cat /ajustes/CORTE")[0], tarda=round(time.time() - t), variable=en("echo $CORTE")[0]); k("rollout restart deployment/notas"); time.sleep(3); quietos(1, s); a["variable_tras_reiniciar"] = en("echo $CORTE")[0]; out["ajuste"] = a
    # dónde se lee el secreto
    x = kj("get secret clave")["data"]["clave"]; e = k(["exec", "-n", "kube-system", f"etcd-{C}-control-plane", "--", "etcdctl", "--cacert=/etc/kubernetes/pki/etcd/ca.crt", "--cert=/etc/kubernetes/pki/etcd/server.crt", "--key=/etc/kubernetes/pki/etcd/server.key", "get", "/registry/secrets/default/clave", "--print-value-only"])
    out["secreto"] = dict(yaml=x, descifrado=base64.b64decode(x).decode(), describe=[z for z in k("describe secret clave")[0].splitlines() if z.startswith("clave:")], etcd="azul-42-inventada" in e[0], dentro=en("cat /clave/clave")[0]); out["reclamado"] = k("get pvc")[0]; out["clase"] = k("get storageclass")[0]
    k("delete deployment notas"); espera(lambda: not pods(s)); k("delete pvc datos"); time.sleep(5); k(f"apply -f {y}/notas.yaml"); quietos(1, s); out["sin_reclamar"] = en("cat /reclamado/notas.txt")[0].splitlines()[0]; k("delete deployment notas"); k("delete pvc datos"); guarda("guardado", out)

def puerta():
    y = P / "25"; k("delete deployment --all"); k("delete service web notas"); espera(lambda: not pods()); out = dict(**VER(), casos={}, pesos={}); d("rm -f puerta"); IM = re.search(r"registry\.k8s\.io/cloud-provider-kind/\S+", (R / "capitulos/25-puerta.md").read_text())[0] if (R / "capitulos/25-puerta.md").exists() else "registry.k8s.io/cloud-provider-kind/cloud-controller-manager:v0.12.0"
    k("delete httproute --all"); k("delete gateway --all"); k(f"apply -f {y}/dos-servicios.yaml"); assert quietos(2) and quietos(1, "app=notas")
    out["sin_nadie"] = k(f"apply -f {y}/puerta.yaml")[0].splitlines()[0] if k("get crd gateways.gateway.networking.k8s.io")[1] else ""
    out["imagen"] = IM; fueradecaja = os.environ.get("PUERTA_FUERA"); proc = subprocess.Popen(["sh", "-c", "exec " + fueradecaja], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) if fueradecaja else None
    if not proc: x, e = d(f"run -d --name puerta --network kind -v /var/run/docker.sock:/var/run/docker.sock {IM} --enable-lb-port-mapping"); assert not e, x
    assert espera(lambda: "True" in k("get gatewayclass cloud-provider-kind")[0], 90)
    k(f"apply -f {y}/puerta.yaml"); assert espera(lambda: "True" in k("get gateway puerta")[0], 90), k("describe gateway puerta")[0][-1500:]; out["gateway"] = k("get gateway puerta")[0]; out["clase"] = [x.split()[:3] for x in k("get gatewayclass")[0].splitlines()]
    caja = espera(lambda: d("ps --filter name=kindccm --format '{{.Names}}'")[0]) and d("ps --filter name=kindccm --format '{{.Names}}'")[0].splitlines()[0]; fuera = lambda n: int(d(f"port {caja} {n}")[0].splitlines()[0].rsplit(":", 1)[1]); out["cajas"] = d("ps --format '{{.Names}}\t{{.Image}}'")[0]; out["por_donde"] = d("ps --filter name=kindccm --format '{{.Ports}}'")[0]; q = fuera(80); assert espera(lambda: una(puerto=q, cab={"Host": "academia.test"})[0], 60)
    for h in ("academia.test", "otra.test"):
        for n, r in (("raiz", "/"), ("notas", "/notas"), ("ana", "/notas/ana"), ("notasdehoy", "/notasdehoy")): s, e = corre(["curl", "-sS", "-m", "5", "--noproxy", "*", "-w", "\n(%{http_code})", "-H", f"Host: {h}", f"http://localhost:{q}{r}"]); m = re.search(r"desde (\w+)-", s); out["casos"][f"{h.split('.')[0]}/{n}"] = dict(orden=f"curl http://{h}{r}", sale=s.replace("\n\n", "\n"), quien=m[1] if m else "nadie")
    y0 = (y / "pesos.yaml").read_text()
    for a, b in ((100, 0), (90, 10), (50, 50), (0, 100)):
        (f := pathlib.Path(tempfile.mktemp(suffix=".yaml"))).write_text(re.sub(r"weight: (90|10)", lambda m: f"weight: {a if m[1] == '90' else b}", y0)); k(["apply", "-f", str(f)]); time.sleep(6); l = [una(puerto=q, cab={"Host": "academia.test"})[1] for _ in range(300)]; out["pesos"][f"{a}/{b}"] = "".join("w" if x.startswith("web") else "n" if x.startswith("notas") else "?" for x in l)
    with tempfile.TemporaryDirectory() as t:      # HTTPS, con un certificado hecho en casa
        corre(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "30", "-subj", "/CN=academia.test", "-addext", "subjectAltName=DNS:academia.test", "-keyout", f"{t}/k.pem", "-out", f"{t}/c.pem"]); k("delete secret academia-tls"); k(["create", "secret", "tls", "academia-tls", f"--cert={t}/c.pem", f"--key={t}/k.pem"]); k(f"apply -f {y}/https.yaml"); time.sleep(8)
        try: z = fuera(443)
        except Exception: z = 0
        w = lambda *o: corre(["curl", "-sS", "-m", "5", "--noproxy", "*", "--resolve", f"academia.test:{z}:127.0.0.1", *o, f"https://academia.test:{z}/"]); out["https"] = dict(puerto=bool(z), sin=w()[0], con=w("--cacert", f"{t}/c.pem")[0], estado=[c for c in kj("get gateway puerta")["status"].get("listeners", [])]) if z else dict(puerto=False, sale=k("describe gateway puerta")[0][-900:])
    k("delete httproute --all"); k("delete gateway --all"); time.sleep(3); proc and proc.terminate(); d("rm -f puerta"); k("delete deployment --all"); guarda("puerta", out)

def ejercicios():
    """Lo que afirman los solucionarios y los avisos, y no está en las otras grabaciones."""
    out = dict(**VER()); k("delete deployment --all"); espera(lambda: not pods()); y = (P / "21/web.yaml").read_text()
    def aplica(t): (f := pathlib.Path(tempfile.mktemp(suffix=".yaml"))).write_text(t); return k(["apply", "-f", str(f)])
    s, e = aplica(y.replace("app: web", "app: notas", 1)); out["etiquetas_distintas"] = dict(sale=s, codigo=e)
    despliega(P / "21/web.yaml"); v = pods()[0]["nombre"]; k(f"label pod {v} app=castigado --overwrite"); quietos(3); antes = len(pods()) + len(pods("app=castigado")); k(f"label pod {v} app=web --overwrite"); time.sleep(8); quietos(3); out["devuelto"] = dict(antes=antes, despues=len(pods()), castigado=len(pods("app=castigado")))
    k(["patch", "service", "web", "--type=json", "-p", '[{"op":"replace","path":"/spec/ports/0/targetPort","value":80}]']); time.sleep(3); s, e = corre(["curl", "-sS", "-m", "3", "--noproxy", "*", "http://localhost:8080"]); out["puerto_mal"] = dict(sale=s, contesta=not e); k(f"apply -f {P}/22/servicio.yaml")
    # un programa que tarda 40 segundos en cargar: solo con la comprobación de preparado, y con las dos
    with tempfile.TemporaryDirectory() as t:
        c = pathlib.Path(t) / "web"; shutil.copytree(P / "19", c); w = c / "web.py"; w.write_text(w.read_text().replace("VERSION = 1", "VERSION = 5").replace("time.sleep(2)", "time.sleep(40)")); x, e = d(["build", "-q", "-t", "academia-web:lenta5", str(c)]); assert not e, x
    corre(["kind", "load", "docker-image", "academia-web:lenta5", "--name", C]); z = yaml.safe_load((P / "23/web.yaml").read_text()); mira = lambda: [dict(version=int(q["spec"]["containers"][0]["image"][-1]), listo=p["listo"], veces=p["veces"]) for p, q in zip(pods(), kj("get pods -l app=web")["items"]) if not p["yendose"]]
    for n in ("preparado", "las_dos"):
        w = json.loads(json.dumps(z)); n == "preparado" and w["spec"]["template"]["spec"]["containers"][0].pop("livenessProbe"); (f := pathlib.Path(tempfile.mktemp(suffix=".yaml"))).write_text(yaml.safe_dump(w)); despliega(f); k("set image deployment/web web=academia-web:lenta5"); time.sleep(60); out[n] = dict(al_minuto=mira()); time.sleep(90); out[n]["despues"] = mira()
    k("delete deployment --all"); d("rmi academia-web:lenta5"); guarda("ejercicios", out)

if __name__ == "__main__":
    for q in sys.argv[1:] or ["monta", "caidas", "piezas", "copias", "noarranca", "direccion", "relevo", "guardado", "puerta", "ejercicios"]: globals()[q]()
