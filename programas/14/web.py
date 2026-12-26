import os, pathlib, time
import psycopg

clave = pathlib.Path("/run/secrets/clave").read_text().strip()
print("Arranco y pregunto", flush=True)
db = psycopg.connect(host="db", user="postgres", password=clave, connect_timeout=3)
print("Me ha contestado:", db.execute("select count(*) from notas").fetchone()[0], "notas", flush=True)
time.sleep(1000)
