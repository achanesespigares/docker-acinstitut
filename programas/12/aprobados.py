import os

notas = {"Lucía": 8.5, "Marc": 6.0, "Aisha": 9.2, "Pau": 4.8}
corte = float(os.environ.get("CORTE", "5"))
print("Corte:", corte)
print("Pasan:", ", ".join(n for n, nota in notas.items() if nota >= corte))
