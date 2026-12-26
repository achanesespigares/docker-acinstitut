import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

class Pagina(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write("La media es 7.5\n".encode())

desde = sys.argv[1] if len(sys.argv) > 1 else "0.0.0.0"
print(f"Escuchando en {desde}, puerto 8000", flush=True)
HTTPServer((desde, 8000), Pagina).serve_forever()
