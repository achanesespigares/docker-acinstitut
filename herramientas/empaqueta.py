#!/usr/bin/env python3
"""Hace datos/proyectos/academia.zip con la carpeta programas/26, para descargarla de la web. Siempre sale el mismo archivo si la carpeta no cambia.

    python3 herramientas/empaqueta.py
"""
import pathlib, zipfile
R = pathlib.Path(__file__).resolve().parent.parent; A = R / "programas/26"
archivos = lambda: {f"academia/{p.relative_to(A)}": p.read_bytes() for p in sorted(A.rglob("*")) if p.is_file() and p.name not in ("clave.txt", "copia.sql", ".DS_Store") and "__pycache__" not in p.parts}
if __name__ == "__main__":
    f = R / "datos/proyectos/academia.zip"; f.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED) as z:
        for n, b in archivos().items(): i = zipfile.ZipInfo(n, (2026, 12, 27, 0, 0, 0)); i.external_attr = 0o644 << 16; i.compress_type = zipfile.ZIP_DEFLATED; z.writestr(i, b)
    print(f.relative_to(R), f.stat().st_size, "bytes")
