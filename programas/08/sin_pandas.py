import csv
from statistics import mean

grupos = {}
with open("notas.csv", encoding="utf-8") as f:
    for fila in csv.DictReader(f):
        grupos.setdefault(fila["grupo"], []).append(float(fila["nota"]))
for grupo, notas in grupos.items():
    print(grupo, round(mean(notas), 2))
