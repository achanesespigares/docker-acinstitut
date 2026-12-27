import html, os, pathlib, signal, socket, string, sys, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import psycopg

VERSION = 1
CLAVE = pathlib.Path("/run/secrets/clave").read_text().strip()
MARCO = string.Template(pathlib.Path("marco.html").read_text())
DIAS = "lunes", "martes", "miércoles", "jueves", "viernes"

def esc(x):      # lo que se escribe en la página: los decimales, con coma, y nada que el navegador pueda tomar por HTML
    return html.escape("" if x is None else x if isinstance(x, str) else str(x).replace(".", ","))


def enlace(ruta, nombre):
    return f'<a href="/{ruta}/{urllib.parse.quote(nombre)}">{esc(nombre)}</a>'

def consulta(sql, *datos):
    with psycopg.connect(host=os.environ["DB"], dbname="academia", user="postgres", password=CLAVE, connect_timeout=2) as db:
        r = db.execute(sql, datos)
        return r.fetchall() if r.description else []

def tabla(titulos, filas):
    cabeza = "".join(f"<th>{t}</th>" for t in titulos)
    return f"<table><tr>{cabeza}</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in f) + "</tr>" for f in filas) + "</table>"

def grupos():
    filas = consulta("""select g.nombre, g.plazas, array_agg(a.nombre order by a.nombre) from grupos g
                        join matriculas m on m.grupo = g.nombre and upper_inf(m.vigencia) join alumnos a on a.id = m.alumno
                        group by g.nombre order by g.nombre""")
    return "Los grupos", tabla(["Grupo", "Alumnos", "Plazas libres"], [[enlace("horario", g), ", ".join(enlace("boletin", a) for a in l), p - len(l)] for g, p, l in filas])

def horario(grupo):
    filas = consulta("select to_char(inicio, 'HH24:MI'), lunes, martes, miercoles, jueves, viernes from horario_grupos where grupo = %s order by franja", grupo)
    return f"Horario del {esc(grupo)}", tabla(["", *DIAS], [[esc(c) for c in f] for f in filas]) if filas else None

def boletin(alumno):
    filas = consulta("select asignatura, examenes, con_nota, media from boletin where alumno = %s order by asignatura", alumno)
    faltan = consulta("""select e.id, a.id, e.asignatura, to_char(e.dia, 'DD/MM/YYYY') from alumnos a join matriculas m on m.alumno = a.id
                         join examenes e on e.grupo = m.grupo and m.vigencia @> e.dia left join notas n on n.examen = e.id and n.alumno = a.id
                         where a.nombre = %s and n.nota is null order by e.dia""", alumno)
    hojas = "".join(f'<form method="post" action="/nota"><input type="hidden" name="examen" value="{e}"><input type="hidden" name="alumno" value="{a}">'
                    f'<label>Falta {esc(s)}, del {d}: <input name="nota" size="4" inputmode="decimal" required></label> <button>Guardar</button></form>' for e, a, s, d in faltan)
    return f"Boletín de {esc(alumno)}", tabla(["Asignatura", "Exámenes", "Con nota", "Media"], [[esc(c) for c in f] for f in filas]) + hojas if filas else None

class Academia(BaseHTTPRequestHandler):
    def contesta(self, codigo, titulo, cuerpo):
        pagina = MARCO.substitute(titulo=titulo, cuerpo=cuerpo, version=VERSION, quien=socket.gethostname()).encode()
        self.send_response(codigo); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(pagina)

    def intenta(self, haz):
        try:
            titulo, cuerpo = haz()
            self.contesta(200 if cuerpo else 404, titulo, cuerpo or "<p>No hay nadie con ese nombre.</p>")
        except psycopg.OperationalError:
            self.contesta(503, "Un momento", "<p>La base de datos no contesta. Prueba otra vez en unos segundos.</p>")
        except (psycopg.IntegrityError, psycopg.DataError) as e:      # la nota no cumple una regla de las tablas
            self.contesta(400, "Esa nota no vale", f"<p>La base de datos no la ha aceptado: <code>{esc(e.diag.message_primary)}</code></p>")
        except psycopg.Error as e:
            self.contesta(500, "Algo está mal montado", f"<p><code>{esc(e.diag.message_primary)}</code></p>")

    def log_message(self, *a): pass

    def do_GET(self):
        ruta, _, nombre = urllib.parse.unquote(self.path.split("?")[0]).strip("/").partition("/")
        paginas = {"": lambda: grupos(), "horario": lambda: horario(nombre), "boletin": lambda: boletin(nombre),
                   "viva": lambda: ("Viva", "<p>El programa funciona.</p>"), "lista": lambda: ("Lista", f"<p>Hay {consulta('select count(*) from alumnos')[0][0]} alumnos.</p>")}
        self.intenta(paginas.get(ruta, lambda: ("No existe", None)))

    def do_POST(self):
        d = urllib.parse.parse_qs(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode())
        def guarda():
            nota = d["nota"][0].replace(",", ".")
            consulta("insert into notas (examen, alumno, nota) values (%s, %s, %s)", d["examen"][0], d["alumno"][0], nota)
            return "Guardada", '<p>La nota está guardada. <a href="/">Volver</a></p>'
        self.intenta(guarda)

signal.signal(signal.SIGTERM, lambda *a: sys.exit(0))      # si le piden que acabe, acaba
print("En marcha, versión", VERSION, flush=True)
ThreadingHTTPServer(("0.0.0.0", 8000), Academia).serve_forever()
