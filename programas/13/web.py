import os, pathlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import psycopg

clave = pathlib.Path("/run/secrets/clave").read_text().strip()

def media():
    with psycopg.connect(host=os.environ["DB"], user="postgres", password=clave, connect_timeout=3) as db:
        return db.execute("select round(avg(nota), 2) from notas").fetchone()[0]

class Pagina(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(f"La media es {media()}\n".encode())

HTTPServer(("0.0.0.0", 8000), Pagina).serve_forever()
