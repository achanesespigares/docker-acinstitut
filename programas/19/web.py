import signal, socket, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = 1
colgada = False

class Pagina(BaseHTTPRequestHandler):
    def do_GET(self):
        global colgada
        if self.path == "/cuelga":      # solo para hacer pruebas
            colgada = True
        while colgada:
            time.sleep(1)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(f"Versión {VERSION}, desde {socket.gethostname()}\n".encode())

    def log_message(self, *a):
        pass

signal.signal(signal.SIGTERM, lambda *a: sys.exit(0))      # si le piden que acabe, acaba
time.sleep(2)      # como si cargara sus datos antes de abrir
print("En marcha, versión", VERSION, flush=True)
ThreadingHTTPServer(("0.0.0.0", 8000), Pagina).serve_forever()
