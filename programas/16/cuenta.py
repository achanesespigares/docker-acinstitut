import time

inicio = time.perf_counter()
total = sum(i * i for i in range(12_000_000))
print(round(time.perf_counter() - inicio, 2))
