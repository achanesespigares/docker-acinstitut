import pathlib, sys

libreta = pathlib.Path("/datos/notas.txt")
libreta.parent.mkdir(exist_ok=True)
with libreta.open("a") as f:
    print(*sys.argv[1:], file=f)
apuntadas = libreta.read_text().splitlines()
print(len(apuntadas), "en la libreta:", ", ".join(apuntadas))
