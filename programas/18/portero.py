# Deja pasar hacia un solo sitio. Quien quiera hablar con otro no tiene por dónde.
import os, socket, threading

sitio, puerto = os.environ["DESTINO"].split(":")

def copia(de, a):
    while datos := de.recv(65536):
        a.sendall(datos)
    a.shutdown(socket.SHUT_WR)

puerta = socket.create_server(("0.0.0.0", 9000))
while True:
    cliente, _ = puerta.accept()
    fuera = socket.create_connection((sitio, int(puerto)))
    threading.Thread(target=copia, args=(cliente, fuera), daemon=True).start()
    threading.Thread(target=copia, args=(fuera, cliente), daemon=True).start()
