# Mirar y ver · Docker y Kubernetes · cómo piensa un contenedor

Libro de la colección «Mirar y ver» (AC Institut), hecho con Jupyter Book 2 (motor MyST). Se leerá en <https://docker.antonychanes.com>. En marcha: de momento tiene el capítulo piloto.

```
capitulos/                un fichero por capítulo
widgets/rehace.mjs        qué líneas de la receta se rehacen al cambiar algo, con predicción
widgets/pila.mjs          una imagen, capa a capa, con lo que pesa
programas/06/             las recetas del capítulo 6
datos/capas/              lo que hizo Docker al construirlas
herramientas/graba.py     construye y graba (vacía antes la caché de construcción de Docker)
herramientas/comprobar.py lo que afirman los capítulos, contra lo grabado
herramientas/vista.py     vista previa en una sola página, sin MyST
```

Ningún resultado se escribe a mano. Al subir de versión de Docker: `python3 herramientas/graba.py`, y después `python3 herramientas/comprobar.py`.

## Licencia

[CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/deed.es). Además, los programas de ejemplo del libro pueden copiarse, modificarse y compartirse libremente para aprender o enseñar. © Antonio Chanes Espigares · AC Institut.
