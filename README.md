# Mirar y ver · Docker y Kubernetes · cómo piensa un contenedor

[![DOI](https://zenodo.org/badge/github/1512655602.svg)](https://doi.org/10.5281/zenodo.25700450)

Libro de la colección «Mirar y ver» (AC Institut), hecho con Jupyter Book 2 (motor MyST). Se lee en <https://docker.antonychanes.com>. Son 27 capítulos en seis partes.

```
capitulos/                un fichero por capítulo
widgets/ordenadores.mjs   el mismo programa en cuatro ordenadores, con predicción
widgets/averia.mjs        leer lo que contesta la terminal y decir qué pasa
widgets/vida.mjs          qué imágenes y qué contenedores hay después de cada orden
widgets/vistas.mjs        la misma pregunta, dentro y fuera de un contenedor
widgets/rehace.mjs        qué líneas de la receta se rehacen al cambiar algo, con predicción
widgets/pila.mjs          una imagen, capa a capa, con lo que pesa
widgets/receta.mjs        la receta crece línea a línea, y qué contesta cada versión
widgets/clasifica.mjs     cada cosa, a uno de dos sitios
widgets/pegatinas.mjs     dos ordenadores y un registro: qué imagen lleva cada etiqueta
widgets/pesos.mjs         cuánto pesa cada manera de hacer la misma imagen, con apuesta
widgets/sitios.mjs        la misma orden sin nada, con un volumen y con una carpeta
widgets/prueba.mjs        eliges cómo lo montas, dices si funcionará y ves dónde se corta
widgets/fuga.mjs          en qué sitios se puede leer una clave, según cómo la des
widgets/traduce.mjs       de las órdenes sueltas a compose.yaml, línea a línea
widgets/conjunto.mjs      qué piezas del proyecto cambian con cada orden de Compose
widgets/arranque.mjs      quién está listo antes, en la misma línea de tiempo
widgets/detective.mjs     seis averías, seis pistas y un diagnóstico
widgets/caidas.mjs        el mismo accidente con docker run, con Compose y con Kubernetes
widgets/copias.mjs        qué pods hay en cada máquina después de cada orden, con predicción
widgets/reparto.mjs       quién contestó a cada una de 300 peticiones
widgets/relevo.mjs        qué nota la gente mientras se cambia de versión
widgets/visita.mjs        la web de la academia, para pasearse por ella sin instalarla
programas/01/             los programas del capítulo 1
programas/05/ a 08/       las recetas y los programas de la parte II
programas/09/ a 12/       los de la parte III
programas/13/ a 18/       los de la parte IV (en 13 a 16 falta clave.txt a propósito: se crea a mano)
programas/19/ a 25/       los de la parte V: la página de prueba, el clúster de kind y los encargos de Kubernetes
programas/26/             el proyecto de la parte VI, entero: la academia con Compose y con Kubernetes (falta clave.txt a propósito)
datos/parte1/             lo que contestó Docker en los capítulos 1 a 4
datos/capas/              lo que hizo Docker al construir las del capítulo 6
datos/parte2/             lo de los capítulos 5, 7 y 8, y lo que afirman sus ejercicios
datos/parte3/             lo de los capítulos 9 a 12
datos/parte4/             lo de los capítulos 13 a 18, y lo que afirman sus ejercicios
datos/parte5/             lo de los capítulos 19 a 25, y lo que afirman sus ejercicios
datos/parte6/             lo de los capítulos 26 y 27, y lo que afirman sus ejercicios
datos/proyectos/          la carpeta programas/26, en un zip para descargar
herramientas/graba.py     construye y graba (vacía antes la caché de construcción de Docker)
herramientas/graba_parte1.py  ejecuta y graba lo de los capítulos 1 a 4
herramientas/graba_parte2.py  lo de los capítulos 5, 7 y 8 (necesita un segundo motor de Docker: está explicado dentro)
herramientas/graba_parte3.py  lo de los capítulos 9 a 12 (también con el segundo motor)
herramientas/graba_parte4.py  lo de los capítulos 13 a 18 (necesita Compose y PyYAML)
herramientas/graba_parte5.py  lo de los capítulos 19 a 25 (necesita kind, kubectl y el segundo motor)
herramientas/graba_parte6.py  lo de los capítulos 26 y 27 (necesita lo mismo que la parte V)
herramientas/empaqueta.py hace datos/proyectos/academia.zip
herramientas/comprobar.py lo que afirman los capítulos, contra lo grabado
herramientas/vista.py     vista previa en una sola página, sin MyST
```

Ningún resultado se escribe a mano. Al subir de versión de Docker: `python3 herramientas/graba_parte1.py`, `python3 herramientas/graba.py`, `python3 herramientas/graba_parte2.py`, `python3 herramientas/graba_parte3.py`, `python3 herramientas/graba_parte4.py`, `python3 herramientas/graba_parte5.py` y `python3 herramientas/graba_parte6.py`, y después `python3 herramientas/comprobar.py`.

## Versiones

Cada versión numerada se publica como *release* y queda archivada en Zenodo con su DOI. Antes de cada una se cambia `version` en `CITATION.cff`, en `.zenodo.json` y en `package.json`, y se ejecuta `herramientas/comprobar.py`, que mira que las tres digan lo mismo.

## Cómo citarlo

Chanes Espigares, A. (2026). *Mirar y ver · Docker y Kubernetes · cómo piensa un contenedor* (versión 0.1.0). AC Institut. <https://doi.org/10.5281/zenodo.25700451>

Ese DOI lleva siempre a la 0.1.0. Para recomendar el libro en general, usa <https://doi.org/10.5281/zenodo.25700450>, que lleva a la última versión.

## Licencia

[CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/deed.es), con el texto completo en `LICENSE`. Los programas escritos para el libro pueden copiarse, modificarse y compartirse libremente para aprender o enseñar. © Antonio Chanes Espigares · AC Institut.
