---
title: "Escribir la receta"
subtitle: ¿Cómo meto mi programa?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Le pasas tu receta de croquetas a un amigo que acaba de estrenar piso. Has escrito «haz la bechamel».

Te llama a los cinco minutos: no tiene harina. Ni cazo. Ni sal.

No habías mentido. En tu cocina todo eso ya estaba, y no se te ocurrió escribirlo.

## La pregunta

Este programa calcula la media de cada grupo. En tu ordenador funciona:

```{literalinclude} ../programas/05/notas.py
:language: python
```

Ahora hay que ponerlo en marcha en un ordenador vacío. ¿Qué hace falta escribir para que funcione allí?

## La idea

La receta es un archivo de texto que se llama **`Dockerfile`**. Cada línea empieza por una palabra que dice qué clase de paso es:

| En la cocina | En el `Dockerfile` |
|---|---|
| La cocina en la que empiezas | **`FROM`**: una imagen ya hecha, de la que partes |
| La mesa donde trabajas | **`WORKDIR`**: la carpeta en la que pasa todo lo demás |
| Sacar tus ingredientes | **`COPY`**: mete dentro archivos tuyos |
| Cocinar | **`RUN`**: ejecuta una orden ahora, mientras se hace la imagen |
| Servir el plato | **`CMD`**: lo que se pondrá en marcha después, al arrancar |

Una receta de Docker es la lista de **todo lo que tu ordenador ya tenía y tú no veías**.

## Construcción

### 1 · Línea a línea

En tu carpeta hay tres archivos: `notas.py`, `notas.csv` con las notas, y `requirements.txt`, que es la lista de librerías. Solo hay una: pandas.

Empezamos con la receta más corta posible y la vamos arreglando.

:::{tip} Predice
Activa «Predicción». En cada versión, di qué pasará al ejecutar antes de verlo.
:::

```{anywidget} ../widgets/receta.mjs
{"titulo":"La receta crece","etiqueta":"1 · Cinco líneas","idea":"Hemos construido y ejecutado las cuatro versiones. Abajo está lo que hay dentro de la caja, con tus archivos en color.",
"mios":["notas.py","notas.csv","requirements.txt"],
"notas":[
"Dos líneas: de qué imagen partes y qué se ejecuta. Se construye sin una queja, y al arrancar falla. Dentro no hay ningún `notas.py`: está en tu carpeta, y nadie lo ha metido.",
"`COPY . .` copia tu carpeta dentro. Ahora sí encuentra el programa, y falla en su primera línea. pandas está en tu ordenador, no en la caja.",
"`RUN` instala lo que dice la lista. **Ya funciona.** Pero mira abajo: tus archivos andan sueltos entre las carpetas del sistema.",
"`WORKDIR /app` crea una carpeta y se coloca en ella. A partir de ahí todo pasa dentro: la copia, la instalación y el programa."]}
```

Las cuatro versiones se construyeron sin ningún error, y dos no funcionaban. **Que se construya no quiere decir que funcione**: el fallo sale al arrancar.

### 2 · Dos momentos

`RUN` y `CMD` se parecen mucho: las dos ejecutan una orden. La diferencia es cuándo. Mira esta receta:

```dockerfile
FROM alpine
RUN echo "esto es RUN"
CMD ["echo", "esto es CMD"]
```

La construimos una vez y la ejecutamos dos:

| Momento | Lo que escribe |
|---|---|
| Al construir | `esto es RUN` |
| Al arrancar, la primera vez | `esto es CMD` |
| Al arrancar, la segunda | `esto es CMD` |

Lo de `RUN` pasa una sola vez, y su resultado queda guardado en la imagen. Lo de `CMD` pasa cada vez que arrancas.

:::{tip} Predice
¿En qué momento va cada cosa?
:::

```{anywidget} ../widgets/clasifica.mjs
{"titulo":"¿Ahora o luego?","etiqueta":"2 · RUN o CMD","idea":"Coloca cada cosa. Piensa si basta con hacerla una vez o si hay que repetirla en cada arranque.",
"sitios":["Al construir","Al arrancar"],
"cosas":[
{"que":"Instalar pandas","va":0,"porque":"Con una vez basta, y queda dentro. Si fuera al arrancar, cada arranque tendría que esperar, y haría falta internet."},
{"que":"Calcular las medias","va":1,"porque":"Es para lo que sirve el programa. Si las notas cambian, quieres la cuenta de hoy."},
{"que":"Compilar un programa en C","va":0,"porque":"El ejecutable sale una vez y se guarda. Es lo mismo que haces en tu ordenador: compilas una vez y ejecutas muchas."},
{"que":"Mirar qué hora es","va":1,"porque":"En un `RUN`, la hora se quedaría parada en el momento de construir. En el capítulo 6 lo verás pasar."},
{"que":"Atender a quien visita una página web","va":1,"porque":"Pasa mientras el contenedor está en marcha. Al construir todavía no hay nadie al otro lado."}]}
```

### 3 · El punto del final

La orden para construir acaba en un punto, y no es un adorno:

```text
docker build -t academia .
```

`-t academia` es el nombre que le pones a la imagen. El punto quiere decir «esta carpeta». Es **la única parte de tu ordenador que Docker va a ver** mientras construye. Se llama *contexto*.

Lo probamos con dos recetas que fallan. En la primera hay una errata: el archivo se llama `notas.csv`. En la segunda no hay ninguna. `fuera.txt` existe, una carpeta más arriba.

| La línea | Cómo acaba el mensaje |
|---|---|
| `COPY nota.csv .` | `"/nota.csv": not found` |
| `COPY ../fuera.txt .` | `"/fuera.txt": not found` |

El mismo mensaje para dos problemas distintos. En el segundo, el archivo está en tu disco, pero para Docker el mundo se acaba en tu carpeta, y por encima no hay nada.

Se arregla metiendo en la carpeta lo que haga falta, no buscando la manera de salir de ella.

### 4 · Cambiar el plato sin tocar la receta

`CMD` es lo que se ejecuta **si no dices otra cosa**. Lo que escribas detrás del nombre de la imagen ocupa su lugar:

```text
$ docker run --rm academia python --version
Python 3.14.11
$ docker run --rm academia ls
notas.csv
notas.py
requirements.txt
```

La segunda es la más útil de todas cuando algo falla. En vez de imaginar qué hay dentro, lo miras.

### 5 · Probarlo en tu ordenador

Crea una carpeta con los tres archivos. Están en [la carpeta `programas/05`](https://github.com/achanesespigares/docker-acinstitut/tree/main/programas/05) del libro. Al lado, un archivo que se llame `Dockerfile`, con estas líneas:

```{literalinclude} ../programas/05/recetas/4.Dockerfile
:language: dockerfile
```

Abre una terminal en esa carpeta:

| Qué quieres | Orden |
|---|---|
| Construir la imagen | `docker build -t academia .` |
| Ejecutarla | `docker run --rm academia` |
| Mirar qué hay dentro | `docker run --rm academia ls` |
| Entrar a curiosear | `docker run --rm -it academia bash` |

:::{warning} El nombre es `Dockerfile`, sin nada detrás
Algunos editores le añaden `.txt` sin avisar. Entonces Docker no lo encuentra, y dice esto:

`failed to read dockerfile: open Dockerfile: no such file or directory`
:::

::::{div}
:class: afondo
### 6 · Con corchetes o sin corchetes

La orden de `CMD` se puede escribir de dos maneras. Las dos arrancan el programa:

```dockerfile
CMD ["python", "turno.py"]
CMD python turno.py
```

`turno.py` se queda en marcha. Cuando le piden que pare, guarda lo que tiene a medias y se despide. Lo arrancamos de las dos maneras y le pedimos que pare, con `docker stop`:

| | Con corchetes | Sin corchetes |
|---|---|---|
| El programa número 1 es | `python turno.py` | `/bin/sh -c python turno.py` |
| Tarda en parar | 0,1 s | 10,1 s |
| Dice | `Me piden que acabe. Guardo y salgo.` | Nada |
| Acaba con | `Exited (0)` | `Exited (137)` |

Sin corchetes, delante de tu programa se pone una terminal, `sh`, y ella es la número 1. El aviso le llega a ella, y **no se lo pasa a nadie**. A los diez segundos, Docker corta. Es lo que le pasaba a `sleep` en [el capítulo 3](03-primero.md).

Con una calculadora de medias da igual. Con un programa que está guardando un pago, no. Por eso lo recomendable es escribirla con corchetes.

### 7 · ENTRYPOINT

Hay otra palabra que decide qué se ejecuta. Esta receta usa las dos:

```dockerfile
ENTRYPOINT ["python"]
CMD ["notas.py"]
```

`ENTRYPOINT` es la parte fija y `CMD`, la que se puede cambiar. Lo que escribes al arrancar **se añade detrás** de la fija:

| Escribes | Se ejecuta |
|---|---|
| `docker run --rm imagen` | `python notas.py` |
| `docker run --rm imagen --version` | `python --version` |

Sirve para que un contenedor se use como si fuera una orden más de tu terminal. Para casi todo lo demás, con `CMD` basta.
::::

## Conexiones

- Un experimento vale si otra persona puede repetirlo, y para eso tiene que estar escrito todo: los materiales, las cantidades y los pasos. Un `Dockerfile` es eso mismo con un programa.
- `RUN` y `CMD` son el «mientras se construye» y el «mientras funciona» de los lenguajes que se compilan. Un fallo en el primero lo ves tú. Un fallo en el segundo lo ve quien lo usa.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"librerias","ruta":"/capitulos/instalar","texto":"La lista de librerías de un proyecto, y por qué cada proyecto lleva la suya."},
{"libro":"c","ruta":"/capitulos/compilar","texto":"Los dos momentos de un programa: cuando se compila y cuando se ejecuta."}
]}
```

## La grieta

Funciona. La has construido, y ha tardado casi veinte segundos.

Ves una errata en el título. Cambias una palabra, construyes otra vez… y otros casi veinte segundos. Por una palabra.

## Ejercicios

1. **¿Qué línea falta?** Tres intentos que no salen. Con cada mensaje, di qué falta o qué está mal.
   - a) `python: can't open file '/app/notas.py': [Errno 2] No such file or directory`
   - b) `ModuleNotFoundError: No module named 'pandas'`
   - c) `failed to read dockerfile: open Dockerfile: no such file or directory`

2. **En otro lenguaje.** Tienes un archivo `hola.js` que se ejecuta con `node hola.js` y no usa ninguna librería. Escribe la receta. Puedes partir de la imagen `node:24-alpine`.

3. **Desordenada.** Esta receta no se construye. ¿Qué mensaje esperas y cómo la arreglas?

   ```dockerfile
   FROM python:3.14-slim
   WORKDIR /app
   RUN pip install -r requirements.txt
   COPY . .
   CMD ["python", "notas.py"]
   ```

4. **Un RUN de más.** Alguien escribe `RUN python notas.py` en vez de `CMD ["python", "notas.py"]`. ¿Qué verá al construir? ¿Y al ejecutar? Si mañana cambian las notas y ejecuta otra vez, ¿qué pasará?

5. **Los apuntes de al lado.** Tienes `curso/web/Dockerfile` y `curso/datos/notas.csv`. Desde `curso/web`, la línea `COPY ../datos/notas.csv .` falla. Da dos maneras de arreglarlo.

6. **¿Verdadero o falso?**
   - a) Si la imagen se construye sin errores, el programa funciona.
   - b) `docker run academia ls` ejecuta también `notas.py`.
   - c) Si una receta tiene dos `CMD`, se ejecutan los dos.
   - d) Para que otra persona ejecute tu imagen, tiene que instalar pandas.

::::{div}
:class: afondo
7. **La carpeta que se olvida.** Esta receta debería escribir `/app` dos veces, y no lo hace. ¿Qué escribe la segunda línea `RUN`? ¿Por qué? ¿Qué pondrías en su lugar?

   ```dockerfile
   FROM alpine
   RUN mkdir /app && cd /app && pwd
   RUN pwd
   ```

8. **Diez segundos.** El programa de una tienda guarda el último pedido cuando le piden que pare. Desde que está en un contenedor, a veces se pierde un pedido al actualizarlo, y la actualización tarda diez segundos más que antes. ¿Qué línea de la receta miras primero? ¿Qué esperas encontrar?
::::

## Solucionario

1. a) Falta el `COPY`: el programa no está dentro. b) Falta el `RUN` que instala las librerías, o pandas no está en la lista. c) No hay ningún archivo que se llame exactamente `Dockerfile` en la carpeta. Quizá se llama `Dockerfile.txt`, o estás en otra carpeta.

2. Una manera:

   ```dockerfile
   FROM node:24-alpine
   WORKDIR /app
   COPY hola.js .
   CMD ["node", "hola.js"]
   ```

   Como no usa librerías, no hace falta ningún `RUN`.

3. Dice `Could not open requirements file: [Errno 2] No such file or directory: 'requirements.txt'`. Cuando intenta instalar, la lista todavía no se ha copiado. Se arregla subiendo `COPY . .` por encima del `RUN`.

4. Al construir verá las medias entre los mensajes de Docker. Al ejecutar, nada: no hay ningún `CMD` suyo, y se usa el de la imagen de Python, que abre Python, no recibe ninguna orden y se cierra. Si mañana cambian las notas, tampoco verá nada. Las medias se calcularon una vez, al construir.

5. Copiar `notas.csv` dentro de `curso/web`. O construir desde `curso`, para que las dos carpetas estén a la vista: `docker build -t academia -f web/Dockerfile .`, y en la receta, `COPY datos/notas.csv .`.

6. a) **Falso.** Dos de las cuatro versiones se construían y no funcionaban. b) **Falso.** `ls` ocupa el lugar de `CMD`. c) **Falso.** Solo cuenta el último. d) **Falso.** pandas va dentro. Solo necesita Docker.

::::{div}
:class: afondo
7. Escribe `/`. Cada `RUN` empieza de nuevo: el `cd` duró lo que duró su línea. Para quedarse en una carpeta está `WORKDIR /app`, que además la crea si no existe.

8. La que dice qué se ejecuta. Lo más probable es que esté escrita sin corchetes: `CMD python tienda.py`. El aviso de parar le llega a `sh`, el programa no se entera y, a los diez segundos, Docker lo corta sin que haya guardado nada. Con `CMD ["python", "tienda.py"]`, el aviso le llega a él.
::::
