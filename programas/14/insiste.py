import pathlib, time
import psycopg

clave = pathlib.Path("/run/secrets/clave").read_text().strip()

def conecta():
    espera = 0.25
    for intento in range(1, 9):
        try:
            print("Pregunto", flush=True)
            return psycopg.connect(host="db", user="postgres", password=clave, connect_timeout=3)
        except psycopg.OperationalError:
            print(f"Aún no. Espero {espera} s", flush=True)
            time.sleep(espera)
            espera = min(espera * 2, 5)
    raise SystemExit("La base de datos no contesta")

db = conecta()
print("Me ha contestado:", db.execute("select count(*) from notas").fetchone()[0], "notas", flush=True)
time.sleep(1000)
