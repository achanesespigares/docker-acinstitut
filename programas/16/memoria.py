trozos = []
while len(trozos) < 20:
    trozos.append(bytearray(10_000_000))
    print("Llevo", len(trozos) * 10, "MB", flush=True)
