import pandas as pd

notas = pd.read_csv("notas.csv")
print("Notas de la academia")
print(notas.groupby("grupo")["nota"].mean())
