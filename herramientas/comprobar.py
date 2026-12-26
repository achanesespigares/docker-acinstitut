#!/usr/bin/env python3
"""Comprueba el libro antes de publicarlo. Si encuentra algo mal, lo escribe y termina con un 1, y el flujo se para ahí.

    python3 herramientas/comprobar.py

Mira que cada capítulo del índice exista, que cada visualizador y cada archivo de datos que cita un capítulo estén en su sitio,
que los enlaces entre capítulos lleven a algún sitio, y que lo que afirman los capítulos sea lo que grabó Docker.
"""
import json, pathlib, re, sys
RAIZ = pathlib.Path(__file__).resolve().parent.parent; mal, n = [], dict(capitulos=0, visualizadores=0, datos=0, enlaces=0)
indice = re.findall(r"- file: (\S+)", (RAIZ / "myst.yml").read_text("utf-8")); rutas = {re.sub(r"^\d+-", "", pathlib.Path(f).stem) for f in indice}
for f in indice:
    p = RAIZ / f; n["capitulos"] += 1
    if not p.exists(): mal.append(f"myst.yml cita {f}, que no existe"); continue
    t = p.read_text("utf-8"); dice = lambda q: mal.append(f"{f}: {q}")
    for w, cfg in re.findall(r"^```\{anywidget\} (\S+)\n(.*?)\n```", t, re.S | re.M):
        n["visualizadores"] += 1
        if not (p.parent / w).exists(): dice(f"falta el visualizador {w}")
        try: C = json.loads(cfg)
        except ValueError as e: dice(f"la configuración de {w} no se entiende ({e})"); continue
        for v in C.get("variantes") or [C]:
            a = v.get("archivo") or C.get("archivo") or {"receta": "datos/parte2/receta.json", "pegatinas": "datos/parte2/pegatinas.json", "sitios": "datos/parte3/sitios.json"}.get(pathlib.Path(w).stem)
            if not a: continue
            n["datos"] += 1
            if not (RAIZ / a).exists(): dice(f"faltan los datos {a}"); continue
            D = json.loads((RAIZ / a).read_text("utf-8")); pasos = D.get("pasos"); notas = v.get("notas") or C.get("notas")
            if "ejecuciones" in D: pasos = [0, *D["ejecuciones"][v.get("ejecucion", 0)]["pasos"]]
            if re.search(r"(grafo|viaje|zonas|accion|vida|receta|pegatinas|sitios|conjunto)\.mjs$", w) and pasos and notas and len(pasos) != len(notas): dice(f"{a} tiene {len(pasos)} pasos y {len(notas)} notas")
    for a in re.findall(r"^```\{literalinclude\} (\S+)", t, re.M):
        if not (p.parent / a).exists(): dice(f"falta {a}")
    prosa = re.sub(r"`[^`\n]*`", "", re.sub(r"^```.*?^```", "", t, flags=re.S | re.M))  # lo que está escrito como código no es un enlace
    for a in re.findall(r"\]\(([^)\s:#]+\.md)", prosa):
        n["enlaces"] += 1
        if not (p.parent / a).exists(): dice(f"enlaza a {a}, que no existe")
for a in sorted((RAIZ / "datos").rglob("*.json")):
    try: json.loads(a.read_text("utf-8"))
    except ValueError: mal.append(f"{a.relative_to(RAIZ)} no es un JSON válido")
# Lo que afirma el capítulo 6, contra lo que grabó Docker
R, B = (json.loads((RAIZ / "datos/capas" / f).read_text("utf-8")) for f in ("recetas.json", "borrar.json")); T = (RAIZ / "capitulos/06-capas.md").read_text("utf-8")
mb = lambda b: f"{round(b / 1e6)} MB"; suma = lambda l: sum(x["bytes"] for x in l); r1, r2 = R["receta-1"], R["receta-2"]; base = R["base"]
rehechas = lambda r, c: [i for i, p in enumerate(R[r]["cambios"][c]["pasos"]) if i and p["estado"] == "hecha"]; pip = lambda r: next(i for i, l in enumerate(R[r]["receta"]) if l.startswith("RUN pip"))
def vale(q, si):
    n["afirmaciones"] = n.get("afirmaciones", 0) + 1
    if not si: mal.append(q if q.startswith("capítulo") else f"capítulo 6: {q}")
vale("el peso de la base", mb(base) in T and f"esos {mb(base)}" in T)
vale("el peso de cada imagen", all(mb(base + suma(x["capas"])) == "336 MB" for x in (r1, r2)) and T.count("336 MB") >= 2)
vale("lo que ocupan juntas", f"En total, {mb(base + suma(r1['capas']) + suma(r2['capas'][1:]))}" in T)
vale("«casi veinte segundos»", 17.5 <= r1["primera"]["total"] < 20 and all(17.5 <= r1["cambios"][c]["total"] < 20 for c in ("programa", "apuntes")))
vale("pandas pesa más que la base", max(x["bytes"] for x in r2["capas"]) > base)
vale("una palabra: con la receta 1 se instala otra vez, con la 2 no", pip("receta-1") in rehechas("receta-1", "programa") and pip("receta-2") not in rehechas("receta-2", "programa") + rehechas("receta-2", "datos"))
vale("cambiar la lista la instala en las dos", all(pip(r) in rehechas(r, "lista") for r in ("receta-1", "receta-2")))
vale("tocar la fecha no rehace nada, y con .dockerignore tampoco los apuntes", not rehechas("receta-1", "tocar") and not rehechas("receta-1", "nada") and not [p for p in r1["ignora"]["pasos"][1:] if p["estado"] == "hecha"])
vale("borrar no adelgaza", (mb(B["borrar-2"]["total"]), mb(B["borrar-1"]["total"])) == ("186 MB", "136 MB"))
vale("la clave borrada sigue en su capa", "clave-inventada-1234" in json.dumps(B["clave"]) and "clave-inventada-1234" in T)
vale("la hora repetida", B["fecha"]["primera"] == B["fecha"]["segunda"] and T.count(B["fecha"]["primera"]) == 2)
# Los capítulos 1 a 4
Z = {f: json.loads((RAIZ / "datos/parte1" / f"{f}.json").read_text("utf-8")) for f in ("ordenadores", "averias", "primero", "hermanos", "dentro", "extras")}
C1, C2, C3, C4 = ((RAIZ / "capitulos" / f).read_text("utf-8") for f in ("01-funciona.md", "02-instalar.md", "03-primero.md", "04-dentro.md")); O = Z["ordenadores"]["programas"]
igual = lambda p: [k for k, x in O[p]["sale"].items() if x["sale"] == O[p]["sale"]["tuyo"]["sale"]]; falla = lambda p: [k for k, x in O[p]["sale"].items() if x["falla"]]
vale("capítulo 1: dónde sale lo mismo", [igual(p) for p in ("media", "tabla", "dia", "hora")] == [["tuyo", "nora", "aula"], ["tuyo"], ["tuyo", "nora"], ["tuyo", "nora", "aula"]] and [falla(p) for p in ("media", "tabla", "dia", "hora")] == [[], ["nora", "aula", "servidor"], ["aula", "servidor"], []])
vale("capítulo 1: la media del viejo es 7", O["media"]["sale"]["servidor"]["sale"] == "7" and O["media"]["sale"]["tuyo"]["sale"] == "7.5")
vale("capítulo 1: el arreglo da 7.5 en los tres", set(Z["extras"]["media_arreglada"].values()) == {"7.5"})
arranca = str(Z["dentro"]["arranque"]["mediana"]).replace(".", ","); vale("capítulos 1 y 4: lo que tarda en arrancar", f"{arranca} segundos" in C1 and C4.count(f"{arranca} segundos") == 2)
vale("capítulo 2: los cinco mensajes", all(k in Z["averias"] for k in re.findall(r'"id":"(\w+)"', C2)) and "command not found" in Z["averias"]["sin"]["sale"] and "permission denied" in Z["averias"]["permiso"]["sale"])
E, X = Z["primero"]["pasos"], Z["extras"]; vale("capítulo 3: parar tarda 10 segundos y no borra", 10 <= E[7]["seg"] < 11 and any(c["nombre"] == "siesta" and not c["marcha"] for c in E[7]["contenedores"]))
vale("capítulo 3: al final quedan las imágenes y ningún contenedor", len(E[-1]["imagenes"]) == 2 and not E[-1]["contenedores"])
vale("capítulo 3: tres maneras de parar", all(f"| {str(X['parar'][k]['seg']).replace('.', ',')} s | `{X['parar'][k]['estado'].split(')')[0]})` |" in C3 for k in ("normal", "t1", "init")))
vale("capítulo 3: el ejercicio de contar", X["cuenta"] == [0, 3]); vale("capítulo 3: los dos errores que cita", 'exec: "--name": executable file not found' in X["mal_puesto"] and 'Conflict. The container name "/reloj" is already in use' in X["repetido"])
G = Z["dentro"]; vale("capítulo 4: las tres respuestas iguales", {k for k, x in G["preguntas"].items() if x["fuera"] == x["dentro"]} == {"nucleo", "procesadores", "memoria"})
vale("capítulo 4: cuántos programas", f"Fuera hay {G['preguntas']['programas']['fuera']}. Dentro solo se ven {G['preguntas']['programas']['dentro']}," in C4)
vale("capítulo 4: el programa visto dentro y fuera", all(l in C4 for t in ("dentro", "fuera", "despues") for l in G["proceso"][t].splitlines()) and C4.count(str(G["proceso"]["pid"])) >= 4)
num = lambda t: re.search(r"\d+", t)[0]; vale("capítulo 4: los espacios de nombres", all(f"`{k}` | {num(G['espacios']['fuera'][k])} | {num(G['espacios']['dentro'][k])} |" in C4 for k in ("pid", "mnt", "net", "uts", "user")))
vale("capítulo 4: dos sistemas, un núcleo", len({x[0] for x in X["sistemas"].values()}) == 1 and "Alpine Linux v3.25" in X["sistemas"]["alpine"][1])
# Los capítulos 5, 7 y 8
Y = {f: json.loads((RAIZ / "datos/parte2" / f"{f}.json").read_text("utf-8")) for f in ("receta", "pegatinas", "nombres", "pesos", "ejercicios", "procesador")}; H, J, W, N, I = Y["receta"], Y["ejercicios"], Y["pesos"], Y["nombres"], Y["pesos"]["imagenes"]
C5, C7, C8 = ((RAIZ / "capitulos" / f).read_text("utf-8") for f in ("05-receta.md", "07-nombres.md", "08-pequenas.md")); coma = lambda x: str(x).replace(".", ","); conf = lambda t, w: [json.loads(c) for c in re.findall(r"^```\{anywidget\} \.\./widgets/" + w + r"\.mjs\n(.*?)\n```", t, re.S | re.M)]
vale("capítulo 5: dos fallan y dos funcionan", [x["falla"] for x in H["pasos"]] == [True, True, False, False] and H["pasos"][3]["carpeta"] == "/app" and H["pasos"][3]["receta"] == (RAIZ / "programas/05/recetas/4.Dockerfile").read_text().splitlines())
vale("capítulo 5: RUN una vez, CMD cada vez", H["cuando"] == dict(construir=["esto es RUN"], arrancar=["esto es CMD"] * 2) and C5.count("| `esto es CMD` |") == 2)
vale("capítulo 5: los dos COPY que fallan", all(f"| `{x['linea']}` | `{x['sale'][x['sale'].rindex(': ' + chr(34)) + 2:]}` |" in C5 for x in H["errores"].values()))
vale("capítulo 5: lo que se escribe detrás", all(f"--rm academia {o}\n{s}\n" in C5 for o, s in H["otra"].items()))
L5 = H["parar"]; vale("capítulo 5: con corchetes y sin ellos", all(f"| `{L5['lista'][k]}` | `{L5['texto'][k]}` |" in C5 for k in ("numero1", "estado")) and f"| {coma(L5['lista']['seg'])} s | {coma(L5['texto']['seg'])} s |" in C5 and f"`{L5['lista']['dice'][-1]}` | Nada" in C5 and L5["texto"]["dice"] == ["En marcha."])
vale("capítulo 5: ENTRYPOINT", H["entrada"] == {"": "las medias", "--version": "Python 3.14.11"}); vale("capítulo 5: los mensajes de los ejercicios", all(J[k].removeprefix("ERROR: failed to build: failed to solve: ").removeprefix("ERROR: ") in C5 for k in ("orden", "sin_copiar", "sin_receta")))
vale("capítulo 5: las soluciones", J["node"][0] == 0 and J["medias_en_run"]["construir"] and J["medias_en_run"]["ejecutar"] == ["", 0] and J["dos_cmd"] == "dos" and J["cd"] == ["/app", "/"])
V7 = [p["sale"].splitlines()[-1] for p in Y["pegatinas"]["pasos"] if p["orden"].startswith("docker run")]; vale("capítulo 7: lo que le sale a Nora", V7 == ["7", "7", "7.5"] and [q["bien"] for q in conf(C7, "pegatinas")[0]["preguntas"].values()] == [["a"], ["a"], ["b"]] and all(p["quien"] == "nora" and p["orden"].startswith("docker run") for i, p in enumerate(Y["pegatinas"]["pasos"]) if str(i) in conf(C7, "pegatinas")[0]["preguntas"]))
F = N["python"]; vale("capítulo 7: a qué apuntan los nombres", F["latest"] == F["3"] != F["3.14"] == F["3.14.11"] and all(f"`FROM python:{k}` | {v} |" in C7 for k, v in N["versiones"].items()) and F["3.14"][:19] + "…" in C7 and f"python:3.14-slim@{F['3.14-slim']}" in C7)
vale("capítulo 7: ocho procesadores", len(N["procesadores"]) == 8 and "Son ocho" in C7 and f"{N['otro']['orden']}\n{N['otro']['sale']}" in C7 and f"uname -m\n{N['mio']}" in C7 and J["entero"] == "sí")
Q = Y["procesador"]; vale("capítulo 7: la imagen hecha en un Mac", "no matching manifest for linux/amd64" in Q["registro"] and "exec format error" in Q["archivo"] and Q["los_dos"] == N["mio"] and C7.count("no matching manifest for linux/amd64") == 2)
pesa = lambda n: (lambda b: mb(b) if b >= 1e6 else f"{round(b / 1000)} kB")(I[n].get("total") or I[n]["base"] + I[n]["anade"])
vale("capítulo 8: la apuesta buena está entre las opciones", all(pesa(c["id"]) in c["apuesta"] for w in conf(C8, "pesos") for c in w["casos"] if "apuesta" in c)); vale("capítulo 8: los pesos que cita", (pesa("una"), pesa("dos"), pesa("llena"), pesa("slim-sin")) == ("1645 MB", "942 kB", "1403 MB", "306 MB") and mb(I["slim-sin"]["anade"]) == "171 MB" and I["una"]["sale"] == I["dos"]["sale"] == "7.5")
vale("capítulo 8: casi 70 MB y casi 30", 68 <= (I["slim"]["base"] + I["slim"]["anade"] - I["alpina"]["base"] - I["alpina"]["anade"]) / 1e6 < 70 and 29 <= (I["slim"]["anade"] - I["slim-sin"]["anade"]) / 1e6 < 30 and 1650 < I["una"]["total"] / I["dos"]["total"] < 1800)
vale("capítulo 8: lo de dentro", all(f"| `{k}`" in C8 and re.search(rf"\| `{re.escape(k)}`[^|]*\| {mb(b)} \|", C8) for k, b in W["dentro"] if k in ("pandas", "numpy", "numpy.libs", "tzdata")) and 'exec: "sh": executable file not found' in W["sin_terminal"])
vale("capítulo 8: sin pandas da lo mismo y casi no añade", J["sin_pandas"]["sale"] == "2A 7.25\n2B 7.0" and J["sin_pandas"]["anade"] < 1e6 and set(J["python"].values()) == {"Python 3.14.11"} and J["trae"]["slim"] == [] and len(J["trae"]["llena"]) == 3)
vale("capítulo 8: Go y la limpieza que no limpia", f"pesa {coma(round(J['go'][0] / 1e6, 1))} MB" in C8 and J["purga"][0] == I["slim"]["anade"] and J["taller"][0] == 0)
# Los capítulos 9 a 12
A = {f: json.loads((RAIZ / "datos/parte3" / f"{f}.json").read_text("utf-8")) for f in ("sitios", "datos", "puertos", "redes", "claves")}; U, PU, RE, CL = A["datos"], A["puertos"], A["redes"], A["claves"]
C9, C10, C11, C12 = ((RAIZ / "capitulos" / f).read_text("utf-8") for f in ("09-datos.md", "10-puertos.md", "11-redes.md", "12-claves.md"))
cuantas = [[int(p["maneras"][m]["sale"].split()[0]) for m in ("nada", "volumen", "carpeta")] for p in A["sitios"]["pasos"][1:]]; vale("capítulo 9: quién se acuerda", cuantas == [[1, 1, 1], [1, 2, 2], [1, 3, 3], [1, 1, 4]] and all(f"`{x['orden']}`" in C9 for x in A["sitios"]["pasos"][1]["maneras"].values()))
vale("capítulo 9: parar no es borrar", U["parar"]["arrancar_otra_vez"] == "Nora 9" and "No such file" in U["parar"]["crear_otro"]); vale("capítulo 9: lo que se tapa", U["tapar"]["carpeta"] in C9 and U["tapar"]["volumen"].startswith("1 ") and U["tapar"]["dentro"] == "apunta.py" and U["lectura"] in C9)
vale("capítulo 9: Postgres vuelve", U["postgres_vuelve"] == dict(antes="7.13", borrado="", despues="7.13", filas="4") and C9.count("`7.13`") == 2); vale("capítulo 9: las dos maneras de perderlo", U["postgres_ruta_vieja"]["estado"].startswith("Exited (1)") and "in 18+" in U["postgres_ruta_vieja"]["dice"] and U["postgres_sin_nombre"]["largo"] == 64 and U["postgres_sin_nombre"]["sigue"] and 'relation "notas" does not exist' in U["postgres_sin_nombre"]["otra_vez"])
vale("capítulo 9: la copia vuelve", U["copia"]["codigos"] == [0, 0] and U["copia"]["vuelve"].startswith("3 ") and "not just anonymous" in U["limpiar"]); vale("capítulo 9: de quién es", U["duenos"]["sin"] == [["notas.txt", 0]] and U["duenos"]["con"] == [["notas.txt", 1000]] and "Permission denied" in U["duenos"]["falla"])
def casos(t, D, k):      # cada combinación tiene nota, y se corta en algún sitio si y solo si no funcionó
    w = conf(t, "prueba")[0]; enc = lambda p, c: all(x in ("*", y) for x, y in zip(p.split("/"), c.split("/"), strict=True)); r = {c: next((x for x in w["casos"] if enc(x[0], c)), None) for c in D["casos"]}
    import itertools; return all(x and (x[1] is None) == D["casos"][c][k] for c, x in r.items()) and {"/".join(z) for z in itertools.product(*(e["opciones"] for e in w["ejes"]))} == set(D["casos"]) and all(x[0] in {y[0] for y in r.values()} for x in w["casos"])
vale("capítulo 10: las dieciséis combinaciones", casos(C10, PU, "abre") and len(PU["casos"]) == 16 and sum(x["abre"] for x in PU["casos"].values()) == 3 and "solo funcionan tres" in C10 and PU["ve"] in C10)
vale("capítulo 10: los mensajes", "Couldn't connect" in PU["casos"]["nada/todos/tu"]["sale"] and "reset by peer" in PU["casos"]["bien/dentro/tu"]["sale"] and all("refused" in PU["casos"][f"{k}/nora"]["sale"] for k in ("nada/todos", "bien/dentro")) and PU["casos"]["bien/todos/tu"]["dice"] in C10)
vale("capítulo 10: dos a la vez", PU["dos"]["choca"].split("): ")[1] in C10 and "address already in use" in PU["ocupado"] and PU["dos"]["tabla"] in C10 and PU["dos"]["uno"] == PU["dos"]["otro"] == "La media es 7.5"); vale("capítulo 10: la regla", PU["regla"][0] in C10 and C10.count(PU["ip"]) >= 4 and PU["casos"]["nada/todos/tu"]["ps"] == "8000/tcp")
vale("capítulo 11: las nueve combinaciones", casos(C11, RE, "contesta") and len(RE["casos"]) == 9 and sum(x["contesta"] for x in RE["casos"].values()) == 3 and "contestan tres" in C11)
vale("capítulo 11: los tres mensajes", all(m in RE["casos"][c]["sale"] and f"`{m}`" in C11 for m, c in (('could not translate host name "db"', "defecto/nombre"), ("Connection refused", "misma/aqui"), ("timeout expired", "distinta/numero"))))
vale("capítulo 11: cambia el número y no el nombre", f"`{RE['cambia']['antes']}` | Contesta" in C11 and f"`{RE['cambia']['despues']}` | Contesta" in C11 and RE["cambia"]["antes"] != RE["cambia"]["despues"] and RE["cambia"]["por_nombre"] == "7.13" and RE["cambia"]["desde_fuera"] in C11)
vale("capítulo 11: la agenda", RE["quien"]["resolv"] == ["nameserver 127.0.0.11"] and all(f"Address: {i}" in RE["alias"]["dice"] and f"Address: {i}" in C11 for i in RE["alias"]["ips"]) and RE["dos_redes"] == ["7.13", "7.13"]); vale("capítulo 11: tu ordenador", RE["ordenador"]["sin"].split(": ", 1)[1] in C11 and RE["ordenador"]["con"].startswith("hola"))
corte = lambda k: re.findall(r"Corte: (\d+)|Pasan: (.*)", CL["corte"][k]); y = lambda l: " y ".join([", ".join(l[:-1]), l[-1]] if len(l) > 1 else l); vale("capítulo 12: quién gana", all(f"| {f'`{k}`' if k else 'Nada'} | {corte(k)[0][0]} | {y(corte(k)[1][1].split(', '))} |" in C12 for k in CL["corte"] if "mucho" not in k) and CL["corte"]["-e CORTE=mucho"].split(": ", 1)[1] in C12)
ve = {k: {s for s, l in x["ve"].items() if l} for k, x in CL["maneras"].items()}; vale("capítulo 12: dónde se lee", ve == dict(env={"imagen", "inspect", "env"}, arg={"imagen", "historial"}, e={"inspect", "env", "historial"}, envfile={"inspect", "env"}, archivo=set()) and set(conf(C12, "fuga")[0]["maneras"]) == set(ve) and CL["maneras"]["archivo"]["lee"] == CL["clave"] and CL["clave"] in C12)
vale("capítulo 12: Postgres con _FILE", CL["postgres"]["buena"] == "dentro" and 'password authentication failed for user "postgres"' in CL["postgres"]["mala"] and 'password authentication failed for user "postgres"' in C12 and not CL["postgres"]["inspect"]); vale("capítulo 12: el secreto de construcción", CL["construir"]["dice"] == [str(CL["construir"]["largo"]), "ls: /run/secrets: No such file or directory"] and f"sus {CL['construir']['largo']} letras" in C12 and not CL["construir"]["en_imagen"] and not CL["construir"]["historia"])
# Los capítulos 13 a 18
P4 = {f: json.loads((RAIZ / "datos/parte4" / f"{f}.json").read_text("utf-8")) for f in ("compose", "arranque", "averias", "codigos", "limites", "permisos", "sola", "agente", "ejercicios")}; CO, AR, AV, CD, LI, PE, SO, AG, EJ = P4.values()
C13, C14, C15, C16, C17, C18 = ((RAIZ / "capitulos" / f).read_text("utf-8") for f in ("13-compose.md", "14-orden.md", "15-fallos.md", "16-limites.md", "17-sola.md", "18-agente.md")); prog = lambda f: (RAIZ / "programas" / f).read_text("utf-8")
vale("capítulo 13: lo grabado es lo que enseña", CO["archivo"] == prog("13/compose.yaml").splitlines() and CO["ordenes"] == prog("13/ordenes.sh").splitlines())
vale("capítulo 13: las dos versiones contestan igual", CO["ordenes_pagina"] == CO["pasos"][1]["pagina"] == "La media es 7.13" and "`La media es 7.13`" in C13)
TR = conf(C13, "traduce")[0]["trozos"]; clave_de = {"--name db": "db:", "postgres:19-alpine": "image:", "docker build -t web .": "build:", "-v datos:/var/lib/postgresql": "- datos:", "docker volume create datos": "volumes:", "-v ./clave.txt:/run/secrets/clave:ro": "secrets: [clave]", "-p 127.0.0.1:8080:8000": "ports:"}
vale("capítulo 13: cada trozo está en su línea, y su pareja también", all(x["trozo"] in CO["ordenes"][x["linea"]] for x in TR) and all(clave_de[x["trozo"]] in CO["archivo"][x["va"][0]] for x in TR if x["va"]) and {x["trozo"] for x in TR if not x["va"]} == {"docker network create academia", "--network academia"})
K = CO["pasos"]; mism = lambda i, *z: all(K[i][q] == K[i - 1][q] for q in z); vale("capítulo 13: las páginas", [x["pagina"].split()[-1] if x["pagina"] else "" for x in K] == ["", "7.13", "7.13", "7.70", "7.70", "", "7.70", "", "7.13"])
vale("capítulo 13: qué piezas cambian", mism(2, "db", "web", "red", "volumen") and mism(3, "db", "web", "red", "volumen") and mism(4, "db", "red", "volumen") and K[4]["web"] != K[3]["web"] and not (K[5]["db"] or K[5]["web"] or K[5]["red"]) and mism(5, "volumen") and mism(6, "volumen") and K[6]["red"] != K[4]["red"] and not K[7]["volumen"] and K[8]["volumen"] not in ("", K[6]["volumen"]))
vale("capítulo 13: la segunda vez dice Running", "Running" in K[2]["sale"] and "Started" in K[1]["sale"] and "Started" not in K[2]["sale"]); vale("capítulo 13: los dos mensajes", CO["sangria"].split("yaml: ", 1)[1] in C13 and CO["archivo"][11].strip() == "build: ." and "estaba en la 12" in C13 and "the attribute `version` is obsolete, it will be ignored" in CO["version"] and "the attribute `version` is obsolete, it will be ignored" in C13)
vale("capítulo 13: los ejercicios", EJ["dos"]["volumenes"] == ["academia_datos", "copia_datos"] and all("Bind for 127.0.0.1:8080 failed: port is already allocated" in x["sale"] for x in (EJ["dos"], EJ["tres"])) and "Bind for 127.0.0.1:8080 failed: port is already allocated" in C13 and EJ["tres"]["rango"] == ["La media es 7.13"] * 3 and EJ["ajuste"] == ["8080", "9090"] and EJ["traducido"] == 0)
bien = lambda x: x["codigo"] == 0 and x["contesta"] is not None; ca = {(m, v): x for m, y in AR["casos"].items() for v, x in y["veces"].items()}
vale("capítulo 14: quién falla, las tres veces", {k: {bien(x) for x in v} for k, v in ca.items()} == {(m, v): {not (m in ("nada", "orden") and v == "primera")} for m in ("nada", "orden", "sana", "insiste") for v in ("primera", "segunda")})
vale("capítulo 14: por unas décimas", all(0 < x["pregunta"][0] - x["lista"] < 1 for x in ca["nada", "segunda"]) and all(x["lista"] > x["pregunta"][0] for x in ca["nada", "primera"] + ca["orden", "primera"])); vale("capítulo 14: a la cuarta, y a la primera", {len(x["pregunta"]) for x in ca["insiste", "primera"]} == {4} and {len(x["pregunta"]) for x in ca["insiste", "segunda"] + ca["sana", "primera"]} == {1})
vale("capítulo 14: esperar cuesta la segunda vez", min(x["contesta"] for x in ca["sana", "segunda"]) > max(x["contesta"] for x in ca["nada", "segunda"]) + .5 and min(x["web"] for x in ca["sana", "segunda"]) > 1 > max(x["lista"] for x in ca["sana", "segunda"]))
vale("capítulo 14: pg_isready se adelanta por dentro", all([y for y in x if y != "no si"] == ["no no", "si no", "no no", "si si"] for x in EJ["isready"]) and "test: pg_isready -h localhost -U postgres" in C14 and "test: pg_isready -h localhost -U postgres" in prog("14/sana.yaml"))
Q4 = AR["reinicio"]; vale("capítulo 14: reiniciar", f"| {Q4['no']['veces']} | Parado |" in C14 and f"| {Q4['on-failure:3']['veces']} | Parado: se ha rendido |" in C14 and f"| {Q4['unless-stopped']['veces']}, y sigue | `Restarting (1)` |" in C14 and Q4["unless-stopped"]["estado"].startswith("Restarting (1)")); vale("capítulo 14: la tarea de antes", EJ["tarea_acaba"]["web"] and not EJ["tarea_falla"]["web"] and EJ["tarea_falla"]["dice"].split("Error ")[1] in C14)
esp = [min(.25 * 2 ** i, 5) for i in range(7)]; vale("capítulo 14: las cuentas", sum(esp) == 17.75 and "17{,}75" in C14 and "range(1, 9)" in prog("14/insiste.py") and "min(espera * 2, 5)" in prog("14/insiste.py") and round(.75 ** 10, 3) == .056 and round(.99 ** 10, 1) == .9)
cs = {k: x["pistas"] for k, x in AV["casos"].items()}; W5 = conf(C15, "detective")[0]; vale("capítulo 15: las seis averías", [x["id"] for x in W5["casos"]] == list(cs) and set(W5["pistas"]) == set(AV["ordenes"]) and "127.0.0.1:8000->8080" in cs["1"]["ps"] and "resolve host 'bd'" in cs["2"]["web"] and "DB=bd" in cs["2"]["ajustes"] and "Exited (1)" in cs["3"]["ps"] and "/run/secrets/clave" in cs["3"]["web"] and "password authentication failed" in cs["4"]["web"] and "password authentication failed" in cs["4"]["db"] and "Exited (137)" in cs["5"]["ps"] and not cs["5"]["web"] and AV["casos"]["5"]["oom"] and "La media del curso es" in cs["6"]["codigo"].splitlines()[0] and "del curso" not in cs["6"]["codigo"].splitlines()[1] and cs["6"]["abrir"] == "La media es 7.13")
vale("capítulo 15: qué se ve desde fuera", all("connect" in cs[k]["abrir"] for k in "135") and not cs["2"]["abrir"] and not cs["4"]["abrir"] and "mem_limit: 12m" in prog("15/caso-5.yaml") and "is not running" in cs["3"]["ajustes"])
vale("capítulo 15: los números", [x["codigo"] for x in CD["casos"]] == [int(x) for x in re.findall(r"^\| (\d+) \|", C15, re.M)] == [0, 1, 125, 126, 127, 137, 139, 143]); vale("capítulo 15: lo que Python se guarda", f"| Tal cual | {CD['callado']['sin']} |" in C15 and f"| Con `-e PYTHONUNBUFFERED=1` | {CD['callado']['con']} |" in C15 and CD["al_lado"] in C15)
vale("capítulo 15: cambiar la clave sin perder nada", EJ["clave_nueva"] == dict(antes="", orden="ALTER ROLE", despues="La media es 7.13") and "`ALTER ROLE`" in C15)
vale("capítulo 16: la memoria", LI["memoria_sin"] == dict(ultima="Llevo 200 MB", codigo=0, oom=False) and LI["memoria_con"] == dict(ultima="Llevo 60 MB", codigo=137, oom=True) and "`Llevo 60 MB`" in C16); vale("capítulo 16: el procesador", all(f"| {k} | {str(v).replace('.', ',')} s |" in C16 for k, v in LI["cpu"].items()) and abs(LI["cpu"]["2"] - LI["cpu"]["1"]) < .1 and 1.8 < LI["cpu"]["0.5"] / LI["cpu"]["1"] < 2.3 and LI["procesos"]["dice"].split(": ", 2)[2] in C16)
vale("capítulo 16: las veinticinco combinaciones", casos(C16, PE, "puede") and len(PE["casos"]) == 25 and PE["raiz"]["dueno"] == 0 and PE["user"] == "ana"); vale("capítulo 16: la web con las seis vallas", EJ["cercada"]["pagina"] == "La media es 7.13" and EJ["cercada"]["usuario"] == "1000:1000" and EJ["cercada"]["lectura"] and 20 < float(EJ["cercada"]["usa"].split("MiB")[0]) < 30 and all(l in prog("16/compose.yaml") for l in re.search(r"```yaml\n  web:\n(.*?)```", C16, re.S)[1].splitlines(True)))
vale("capítulo 17: los seis cambios", casos(C17, SO, "publica") and sum(x["publica"] for x in SO["casos"].values()) == 1 and sorted(SO["casos"]["bien/main"]["etiquetas"]) == ["latest", "sha"] and SO["archivo"] == prog("17/imagen.yml").splitlines()); vale("capítulo 17: dónde se para", [next((p["nombre"] for p in SO["casos"][f"{k}/main"]["pasos"] if p["estado"] == "mal"), "") for k in ("bien", "prueba", "receta")] == ["", "Probar", "Construir"] and "7 != 7.5" in SO["casos"]["prueba/main"]["sale"] and EJ["mayusculas"].split("format: ")[1] in C17 and round(1 - .98 ** 50, 2) == .64)
vale("capítulo 18: las veinte pruebas", casos(C18, AG, "consigue") and len(AG["casos"]) == 20 and all(AG["casos"][f"{m}/{q}"]["consigue"] for m in ("suelto", "todo", "proyecto", "cerrado") for q in ("arregla", "proyecto"))); vale("capítulo 18: una sola salida", f"`{AG['portero']['modelo']}`" in C18 and AG["portero"]["otro"].endswith("Network unreachable") and AG["portero"]["internet"].split(": ", 1)[1] in C18 and "internal: true" in prog("18/compose.yaml"))
if (RAIZ / "CITATION.cff").exists():      # se añaden al publicar la primera versión
    dicen = {"CITATION.cff": re.findall(r"^\s*version: (\S+)", (RAIZ / "CITATION.cff").read_text("utf-8"), re.M), **{a: [json.loads((RAIZ / a).read_text("utf-8"))["version"]] for a in (".zenodo.json", "package.json")}}
    if len({v for vs in dicen.values() for v in vs}) != 1: mal.append(f"la versión no es la misma en todos los sitios: {dicen}")
print("\n".join(mal) or "Todo bien: " + ", ".join(f"{v} {k}" for k, v in n.items()))
sys.exit(1 if mal else 0)
