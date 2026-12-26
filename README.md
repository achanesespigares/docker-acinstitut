# Mirar y ver · Docker y Kubernetes · cómo piensa un contenedor

Libro de la colección «Mirar y ver» (AC Institut), hecho con Jupyter Book 2 (motor MyST). Se leerá en <https://docker.antonychanes.com>. En marcha: de momento tiene la parte I y el capítulo 6.

```
capitulos/                un fichero por capítulo
widgets/ordenadores.mjs   el mismo programa en cuatro ordenadores, con predicción
widgets/averia.mjs        leer lo que contesta la terminal y decir qué pasa
widgets/vida.mjs          qué imágenes y qué contenedores hay después de cada orden
widgets/vistas.mjs        la misma pregunta, dentro y fuera de un contenedor
widgets/rehace.mjs        qué líneas de la receta se rehacen al cambiar algo, con predicción
widgets/pila.mjs          una imagen, capa a capa, con lo que pesa
programas/01/             los programas del capítulo 1
programas/06/             las recetas del capítulo 6
datos/parte1/             lo que contestó Docker en los capítulos 1 a 4
datos/capas/              lo que hizo Docker al construirlas
herramientas/graba.py     construye y graba (vacía antes la caché de construcción de Docker)
herramientas/graba_parte1.py  ejecuta y graba lo de los capítulos 1 a 4
herramientas/comprobar.py lo que afirman los capítulos, contra lo grabado
herramientas/vista.py     vista previa en una sola página, sin MyST
```

Ningún resultado se escribe a mano. Al subir de versión de Docker: `python3 herramientas/graba_parte1.py` y `python3 herramientas/graba.py`, y después `python3 herramientas/comprobar.py`.

## Licencia

[CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/deed.es). Además, los programas de ejemplo del libro pueden copiarse, modificarse y compartirse libremente para aprender o enseñar. © Antonio Chanes Espigares · AC Institut.
