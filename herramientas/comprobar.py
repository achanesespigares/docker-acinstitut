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
            a = v.get("archivo") or C.get("archivo")
            if not a: continue
            n["datos"] += 1
            if not (RAIZ / a).exists(): dice(f"faltan los datos {a}"); continue
            D = json.loads((RAIZ / a).read_text("utf-8")); pasos = D.get("pasos"); notas = v.get("notas") or C.get("notas")
            if "ejecuciones" in D: pasos = [0, *D["ejecuciones"][v.get("ejecucion", 0)]["pasos"]]
            if re.search(r"(grafo|viaje|zonas|accion|vida)\.mjs$", w) and pasos and notas and len(pasos) != len(notas): dice(f"{a} tiene {len(pasos)} pasos y {len(notas)} notas")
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
if (RAIZ / "CITATION.cff").exists():      # se añaden al publicar la primera versión
    dicen = {"CITATION.cff": re.findall(r"^\s*version: (\S+)", (RAIZ / "CITATION.cff").read_text("utf-8"), re.M), **{a: [json.loads((RAIZ / a).read_text("utf-8"))["version"]] for a in (".zenodo.json", "package.json")}}
    if len({v for vs in dicen.values() for v in vs}) != 1: mal.append(f"la versión no es la misma en todos los sitios: {dicen}")
print("\n".join(mal) or "Todo bien: " + ", ".join(f"{v} {k}" for k, v in n.items()))
sys.exit(1 if mal else 0)
