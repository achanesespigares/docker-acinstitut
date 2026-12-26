---
title: "Imágenes pequeñas"
subtitle: ¿Qué sobra dentro?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

:::{note} Un capítulo A fondo
Este capítulo entero es «A fondo». Si vas por la ruta base, puedes saltar al siguiente sin perderte nada. Quédate con una frase: **empieza por una base que acabe en `-slim`, y no instales lo que tu programa no usa**.
:::

## Punto de partida

Para levantar una casa hacen falta una grúa, un andamio y una hormigonera.

Cuando está terminada, se los llevan. Nadie vive con la grúa en el salón.

## La pregunta

Tienes un programa en C que hace una media. Compilado, ocupa menos de 1 MB.

Lo metes en una imagen y pesa **1645 MB**. ¿Qué es lo demás?

## La idea

| En la obra | En la imagen |
|---|---|
| La grúa y el andamio | El compilador, Git y las demás herramientas: sirven para construir |
| La casa | Lo que hace falta para que el programa funcione |
| El solar donde se construye | La primera **etapa**, *stage*: una imagen de usar y tirar |
| Entregar solo la casa | **`COPY --from`**: copia el resultado a una imagen limpia |

## Construcción

### 1 · Elegir la base

pandas, en cuatro recetas. Todas hacen la misma cuenta y dan lo mismo.

:::{tip} Predice
Activa «Predicción» y apuesta un peso antes de verlo.
:::

```{anywidget} ../widgets/pesos.mjs
{"titulo":"La misma librería, cuatro imágenes","etiqueta":"1 · La base","idea":"Los pesos son los que da `docker history`. Las barras van en proporción.",
"casos":[
{"id":"llena","nombre":"python:3.14"},
{"id":"slim","nombre":"python:3.14-slim","apuesta":["1203 MB","736 MB","336 MB"]},
{"id":"slim-sin","nombre":"slim, sin la copia de pip","apuesta":["306 MB","236 MB","136 MB"]},
{"id":"alpina","nombre":"python:3.14-alpine","apuesta":["267 MB","156 MB","56 MB"]}],
"notas":[
"La base normal trae un Linux con muchas herramientas: Git, un compilador de C, `curl`… Tu programa no usa ninguna.",
"Con `-slim` es el mismo Python, sin esas herramientas. **Mil megas menos por escribir `-slim`.**",
"`pip` guarda una copia de lo que descarga, por si algún día lo instalas otra vez. En una imagen no habrá otra vez: con `--no-cache-dir` no la guarda, y te ahorras casi 30 MB.",
"Alpine es otro Linux, mucho más pequeño. La base baja de 136 a 56 MB, pero pandas ocupa ahí un poco más. Con la receta de la segunda barra, el ahorro es de casi 70 MB."]}
```

¿Entonces, siempre Alpine? No. Por dentro usa piezas distintas de las de casi todos los Linux, y cada librería tiene que venir compilada también para él. pandas viene. Si una no viene, hay que compilarla al construir: tarda más y hace falta el compilador que querías quitar.

`-slim` es un buen punto de partida. Alpine, cuando sabes que todo lo que usas funciona ahí.

### 2 · Lo que pesa de verdad

En la tercera barra, lo instalado ocupa 171 MB. Lo miramos por dentro:

| Carpeta | Ocupa |
|---|---|
| `pandas` | 86 MB |
| `numpy` | 45 MB |
| `numpy.libs` | 24 MB |
| `tzdata`, los husos horarios | 3 MB |

Aquí ya no sobra nada: es lo que has pedido. **La librería que menos pesa es la que no instalas.**

Para la media de cada grupo, a Python le basta con lo que trae:

```{literalinclude} ../programas/08/sin_pandas.py
:language: python
```

Da las mismas medias, y la imagen se queda en los 136 MB de la base. A cambio, has escrito tú lo que pandas hacía en una línea. Con este programa compensa. Con un análisis de verdad, no.

### 3 · Dos etapas

Volvemos al programa en C. Para compilarlo hace falta un compilador, y la imagen `gcc:16` lo trae, con todo lo que lleva detrás. Pero **para ejecutarlo no hace falta ninguno**.

Una receta puede tener dos `FROM`. Cada uno empieza una imagen nueva, y solo la última se queda:

```{literalinclude} ../programas/08/dos.Dockerfile
:language: dockerfile
```

La primera etapa se llama `taller`. La segunda parte de `scratch`, que es la imagen vacía: ni Linux, ni carpetas, ni nada. `COPY --from=taller` coge de la primera un solo archivo.

:::{tip} Predice
¿Cuánto pesará la imagen con dos etapas?
:::

```{anywidget} ../widgets/pesos.mjs
{"titulo":"Con la grúa y sin la grúa","etiqueta":"2 · Dos etapas","idea":"El mismo programa, compilado igual. Cambia lo que se queda dentro.",
"casos":[
{"id":"una","nombre":"Una etapa, desde gcc:16"},
{"id":"dos","nombre":"Dos etapas, hasta scratch","apuesta":["823 MB","137 MB","942 kB"]}],
"notas":[
"El programa está dentro, al lado de un compilador entero que ya no va a trabajar más.",
"Se queda en 942 **kB**: el programa, y nada más. Es unas 1700 veces más pequeña. La barra existe, pero a esta escala casi no se ve."]}
```

El programa se compila con `-static` para que lleve dentro todo lo que necesita. En una imagen vacía no hay nadie a quien pedírselo.

### 4 · Lo que se pierde

En una imagen vacía no hay terminal. Si intentas entrar a mirar, no puedes:

```text
$ docker run --rm -it media sh
exec: "sh": executable file not found in $PATH
```

Tiene un lado bueno. Si alguien se cuela, tampoco encuentra nada que usar. Y tiene uno malo: cuando algo falle, no podrás asomarte.

Para eso se puede construir solo la primera etapa, que sí tiene de todo:

```text
docker build --target taller -t media-taller -f dos.Dockerfile .
docker run --rm -it media-taller bash
```

### 5 · Cuándo merece la pena

| Tu programa está en | Prueba con |
|---|---|
| C, Rust o Go, que se compilan | Dos etapas, y el resultado en una imagen casi vacía |
| Python, R o Julia, que necesitan su lenguaje para funcionar | Una base pequeña, como `-slim` |
| Una página web hecha con herramientas de Node | Dos etapas: construir con Node, y servir los archivos con un servidor web |

Si estás aprendiendo, déjalo para después. En tu ordenador, además, la base se guarda una sola vez aunque la usen diez imágenes: lo viste en [el capítulo 6](06-capas.md). Donde se nota es cuando la imagen viaja, y viaja muchas veces.

### 6 · Probarlo en tu ordenador

Los programas están en [la carpeta `programas/08`](https://github.com/achanesespigares/docker-acinstitut/tree/main/programas/08) del libro. La imagen de `gcc` es grande: la primera vez tarda un rato en bajar.

| Qué quieres | Orden |
|---|---|
| Construir con una etapa | `docker build -t media-una -f una.Dockerfile .` |
| Construir con dos | `docker build -t media -f dos.Dockerfile .` |
| Comparar | `docker images` |
| Ver qué línea pesa | `docker history media-una` |

## Conexiones

- En álgebra lineal, una base es un sistema generador del que no sobra ningún vector: si quitas uno, ya no llegas a todas partes. Una buena imagen se busca igual. Quitas algo, compruebas que sigue funcionando y repites, hasta que ya no puedas quitar más.
- Quitar piezas también es seguridad. Lo que no está dentro no se puede estropear, ni hay que actualizarlo.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"c","ruta":"/capitulos/ejecutable","texto":"Qué hay dentro de un ejecutable, y qué busca fuera al arrancar."},
{"libro":"go","ruta":"/capitulos/compilar","texto":"Un lenguaje que hace un solo archivo con todo dentro."},
{"libro":"ciberseguridad","ruta":"/capitulos/piezas","texto":"Cada pieza de otros que metes es una pieza que vigilar."}
]}
```

## La grieta

Tu imagen ya es pequeña, y las notas van dentro. Nora entra en el contenedor y apunta una nota nueva en `notas.csv`.

Al día siguiente borra el contenedor y crea otro, como siempre. La nota no está.

## Ejercicios

1. **¿Grúa o casa?** Un programa en C está ya compilado. Di qué hace falta para ejecutarlo y qué solo servía para construirlo: el compilador, `media.c`, el ejecutable `media`, Git, una terminal.

2. **En Go.** `hola.go` se compila con `CGO_ENABLED=0 go build -o hola hola.go`, y el resultado no necesita nada de fuera. Escribe la receta en dos etapas. Parte de `golang:1.26`.

3. **«Lo limpio al final».** Alguien instala pandas en una línea, y en la siguiente escribe `RUN pip cache purge`. ¿Cuánto adelgaza la imagen? ¿Por qué?

4. **Cincuenta servidores.** Una actualización manda la imagen entera a 50 servidores que no tienen nada. ¿Cuántos GB viajan con la receta de la primera barra? ¿Y con la de la tercera? Cuenta como si no se comprimiera nada.

5. **¿Qué base?** Elige y explica:
   - a) Un programa de Python que usa una librería rara, que solo viene compilada para los Linux corrientes.
   - b) Un programa de Python que solo usa lo que Python trae.
   - c) Una práctica de clase en la que quieres entrar en el contenedor y usar Git.

6. **¿Verdadero o falso?**
   - a) `scratch` es un Linux muy pequeño.
   - b) La primera etapa viaja escondida dentro de la imagen final.
   - c) `python:3.14-slim` trae un Python más antiguo que `python:3.14`.
   - d) Con dos `FROM`, la imagen lleva las dos bases.

7. **Por orden.** Tienes una receta de 900 MB y poco tiempo. Ordena estas ideas de más a menos ahorro probable: poner `--no-cache-dir`, cambiar la base por la `-slim`, quitar los comentarios del código, dejar de instalar una librería grande que ya no se usa. ¿Qué orden usarías para comprobarlo en vez de adivinar?

## Solucionario

1. Para ejecutarlo, solo **`media`**. El compilador, `media.c` y la terminal, con la que trabaja `RUN`, eran para construirlo. Git no hacía falta para ninguna de las dos cosas.

2. Una manera:

   ```dockerfile
   FROM golang:1.26 AS taller
   WORKDIR /taller
   COPY hola.go .
   RUN CGO_ENABLED=0 go build -o hola hola.go

   FROM scratch
   COPY --from=taller /taller/hola /hola
   CMD ["/hola"]
   ```

   La hemos construido, y pesa 2,4 MB. Pesa más que la de C porque un programa de Go lleva dentro a quien reparte y limpia su memoria.

3. Nada. La copia se guardó en la capa de `pip install`, que ya está seca, y la línea siguiente solo apunta que no está. Es «borrar no adelgaza», del [capítulo 6](06-capas.md). Hay que hacerlo en la misma línea, o no guardarla: `--no-cache-dir`.

4. La primera pesa 1403 MB: 50 · 1403 = 70 150 MB, unos **70 GB**. La tercera, 306 MB: 50 · 306 = 15 300 MB, unos **15 GB**.

5. a) `python:3.14-slim`: en Alpine habría que compilar esa librería. b) Cualquiera de las dos sirve, y `python:3.14-alpine` es la más pequeña. c) `python:3.14`: trae Git, y en una práctica el peso importa poco.

6. a) **Falso.** Está vacía. b) **Falso.** Se queda en el ordenador que construye. c) **Falso.** Es el mismo, 3.14.11 en los dos casos. d) **Falso.** Solo la última, y lo que copies de las otras.

7. Lo normal es que vaya primero la base, después la librería, luego `--no-cache-dir` y, al final, los comentarios, que no se notan. Pero depende de la receta. `docker history` dice cuánto pesa cada línea, y se empieza por la más grande.
