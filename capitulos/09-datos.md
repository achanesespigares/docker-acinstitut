---
title: "Lo que se pierde"
subtitle: ¿Dónde están mis datos?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Duermes en un hotel y te dejas el cargador en el cajón. A la semana vuelves, y te dan la misma habitación.

La cama está hecha y todo parece igual que el primer día. El cajón está vacío.

Nadie te ha robado nada. Una habitación de hotel se limpia entera cada vez que alguien se va.

## La pregunta

Tienes un programa que apunta notas en una libreta. Lo ejecutas y apuntas la de Nora. Lo ejecutas otra vez, apuntas la de Marc, y dice que en la libreta hay **una** nota.

¿Dónde está la de Nora?

## La idea

| En el hotel | En Docker |
|---|---|
| La habitación, que se limpia cuando te vas | El **contenedor**. Lo que se escribe dentro desaparece al borrarlo |
| La consigna de la entrada | Un **volumen**, *volume*: un sitio que guarda Docker, aparte de los contenedores |
| Tu maleta | Una **carpeta tuya**, vista desde dentro. Se llama *bind mount* |

**Lo que quieras conservar tiene que vivir fuera del contenedor.**

## Construcción

### 1 · Tres sitios para una libreta

Este es el programa. Apunta lo que le digas en `/datos/notas.txt` y cuenta cuántas líneas hay:

```{literalinclude} ../programas/09/apunta.py
:language: python
```

La imagen se llama `libreta`. Su receta acaba en `ENTRYPOINT`, que sirve para que lo que escribas detrás del nombre le llegue al programa.

Lo ejecutamos de tres maneras. La única diferencia es el **`-v`**, que dice qué hay de verdad en `/datos`:

| Orden | Dónde escribe |
|---|---|
| `docker run --rm libreta Nora 9` | Dentro del contenedor |
| `docker run --rm -v notas:/datos libreta Nora 9` | En un volumen llamado `notas` |
| `docker run --rm -v ./notas:/datos libreta Nora 9` | En la carpeta `notas`, de tu ordenador |

Entre la segunda y la tercera solo cambia `./`. Con un nombre a secas es un volumen. Con una ruta, una carpeta.

:::{tip} Predice
Activa «Predicción». En cada paso, di en cuáles de las tres siguen estando las notas de antes.
:::

```{anywidget} ../widgets/sitios.mjs
{"titulo":"¿Quién se acuerda?","etiqueta":"1 · Tres sitios","idea":"Cada orden crea un contenedor, apunta una nota y lo borra. En negro, la nota que se acaba de apuntar. En verde, las que ya estaban.",
"notas":[
"Tres libretas por estrenar. Las tres órdenes van a hacer lo mismo.",
"Apuntas la nota de Nora. Las tres dicen lo mismo: hay una nota.",
"Apuntas la de Marc. La primera **vuelve a decir que hay una**. El contenedor de antes se borró al acabar, y la nota de Nora se fue con él. Este es otro.",
"Has cambiado el programa y has hecho una imagen nueva. El volumen y la carpeta no se han enterado: **el programa se puede cambiar sin tocar los datos.**",
"Borras el volumen, y con él sus notas. La carpeta es tuya, y Docker no la toca."]}
```

### 2 · Parar no es borrar

En el ejemplo, `--rm` borra el contenedor al acabar. ¿Y si solo lo paras?

Escribimos una nota dentro de un contenedor, sin volumen, y probamos las dos cosas:

| Qué hacemos | ¿Está la nota? |
|---|---|
| `docker stop` y `docker start` | Sí: `Nora 9` |
| `docker rm`, y crear otro igual | No: `No such file or directory` |

Mientras el contenedor exista, sus archivos existen, aunque esté parado. El problema es que un contenedor se borra a menudo. **Para poner una versión nueva del programa hay que borrar el viejo y crear otro.** Siempre.

### 3 · Lo que tapas

Lo que pones con `-v` se coloca **encima** de lo que hubiera en esa carpeta de la imagen. Y lo tapa.

El programa está en `/app`. Mira lo que pasa si te equivocas y pones ahí tu carpeta, que está vacía:

```text
$ docker run --rm -v ./vacia:/app libreta Nora 9
python: can't open file '/app/apunta.py': [Errno 2] No such file or directory
```

El programa sigue en la imagen. Pero al mirar en `/app`, lo que se ve es tu carpeta.

Con un volumen recién creado no ocurre: Docker copia en él lo que había en la imagen, solo la primera vez. Por eso la misma orden con `-v nuevo:/app` funciona. Es una comodidad que despista, porque con carpetas no pasa nunca.

### 4 · ¿Volumen o carpeta?

:::{tip} Predice
¿Dónde pondrías cada cosa?
:::

```{anywidget} ../widgets/clasifica.mjs
{"titulo":"¿Dónde lo guardo?","etiqueta":"2 · Elegir","idea":"Piensa quién tiene que abrir esos archivos: solo el programa, o también tú.",
"sitios":["Dentro","Volumen","Carpeta"],
"cosas":[
{"que":"Los datos de una base de datos","va":1,"porque":"Solo los toca la base de datos. Tú le preguntas a ella, no abres sus archivos."},
{"que":"El código, mientras lo estás escribiendo","va":2,"porque":"Lo cambias en tu editor y el contenedor lo ve al momento, sin construir otra vez."},
{"que":"Un informe que el programa crea para ti","va":2,"porque":"Lo quieres abrir tú, y así aparece en tu ordenador."},
{"que":"Un archivo intermedio que se usa y se tira","va":0,"porque":"Que se borre con el contenedor es justo lo que quieres."},
{"que":"Las fotos que suben los alumnos a la web de la academia","va":1,"porque":"Tienen que durar, y las gestiona la web. También valdría una carpeta, si quieres verlas tú."}]}
```

### 5 · Una base de datos de verdad

Postgres es la base de datos del [libro de SQL](https://sql.antonychanes.com). La arrancamos con sus datos en un volumen:

```text
docker run -d --name db -e POSTGRES_PASSWORD=azul-42-inventada \
  -v datos-db:/var/lib/postgresql postgres:19-alpine
```

Creamos una tabla con cuatro notas y le pedimos la media: `7.13`. Después **borramos el contenedor** con `docker rm -f db`, y escribimos la misma orden otra vez.

Es otro contenedor. Le pedimos la media, y contesta `7.13`. Las cuatro filas siguen ahí.

:::{warning} Dos maneras de perderlo todo
**La ruta de antes.** En muchos tutoriales verás `/var/lib/postgresql/data`. Valía hasta la versión 17. Desde la 18, el contenedor se para nada más arrancar y lo explica en `docker logs db`. La ruta buena es la de aquí, sin `/data`.

**Olvidarte del `-v`.** Postgres crea entonces un volumen él solo, con un nombre de 64 letras y números. Si borras el contenedor y creas otro, el nuevo estrena el suyo y la tabla no está: `relation "notas" does not exist`. Los datos siguen en el volumen viejo, pero a ver quién lo encuentra.
:::

### 6 · Una copia de seguridad

Un volumen no se ve en tus carpetas, así que tampoco entra en tus copias. Se saca con un contenedor de usar y tirar que ve las dos cosas a la vez, el volumen y tu carpeta:

```text
docker run --rm -v notas:/datos:ro -v .:/copia alpine \
  tar czf /copia/notas.tgz -C /datos .
```

Queda un `notas.tgz` en tu carpeta. Para devolverlo a un volumen nuevo:

```text
docker run --rm -v otras:/datos -v .:/copia:ro alpine \
  tar xzf /copia/notas.tgz -C /datos
```

Lo hemos hecho con dos notas. Al apuntar una tercera en el volumen `otras`, dice que hay **3**. Una copia que no has probado a recuperar todavía no es una copia.

Con una base de datos en marcha es mejor pedirle la copia a ella, con `pg_dump`. Copiar sus archivos mientras escribe puede dejarlos a medias.

### 7 · Probarlo en tu ordenador

Los programas están en [la carpeta `programas/09`](https://github.com/achanesespigares/docker-acinstitut/tree/main/programas/09) del libro.

| Qué quieres | Orden |
|---|---|
| Construir la imagen | `docker build -t libreta .` |
| Apuntar en un volumen | `docker run --rm -v notas:/datos libreta Nora 9` |
| Ver qué volúmenes tienes | `docker volume ls` |
| Mirar dentro de uno | `docker run --rm -v notas:/datos alpine ls /datos` |
| Borrar uno | `docker volume rm notas` |

:::{warning} Cuidado con las limpiezas
`docker volume prune` borra los volúmenes sin nombre que no usa nadie. Con `-a`, **también los que tienen nombre**. Y para Docker, el de una base de datos que está borrada un momento es un volumen que no usa nadie.
:::

::::{div}
:class: afondo
### 8 · De quién es lo que escribe

En Linux, el programa de un contenedor suele ser `root`. Lo que escribe en tu carpeta es de `root`, no tuyo. Lo hemos probado con una usuaria normal, la número 1000:

| | De quién es `notas.txt` | ¿Puede escribir ella? |
|---|---|---|
| `docker run …` | Del usuario 0, `root` | No: `Permission denied` |
| `docker run --user 1000:1000 …` | Del usuario 1000 | Sí |

Con `--user $(id -u):$(id -g)` pones tu número sin tener que saberlo. En un Mac o en Windows no suele hacer falta: Docker Desktop hace el cambio por ti.

### 9 · Mirar sin tocar

Si el programa solo tiene que leer, díselo. Con `:ro`, de *read-only*, no puede escribir aunque quiera:

```text
$ docker run --rm -v ./notas:/datos:ro libreta Marc 7
OSError: [Errno 30] Read-only file system: '/datos/notas.txt'
```

Cuesta tres caracteres, y un fallo del programa ya no puede estropear tus datos.
::::

## Conexiones

- Es la diferencia entre una función pura y una con memoria. Sin volumen, cada ejecución parte de cero y a la misma entrada le corresponde la misma salida. Con volumen, el resultado depende también de lo que pasó antes.
- La capa de escritura de un contenedor es la lámina de arriba del dibujo de las capas. Al borrar el contenedor se tira esa lámina, y las de la imagen siguen donde estaban.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"sql","ruta":"/","texto":"La base de datos de la academia, tabla a tabla."},
{"libro":"ciberseguridad","ruta":"/capitulos/copias","texto":"Cuántas copias hacen falta, y por qué hay que probarlas."}
]}
```

## La grieta

Las notas ya no se pierden. Ahora quieres verlas en el navegador.

Pones en marcha una web en un contenedor. En `docker logs` dice que está escuchando en el puerto 8000. Abres `localhost:8000`, y el navegador contesta que ahí no hay nadie.

## Ejercicios

1. **¿Qué queda?** Un contenedor escribe `a.txt` en `/datos`, donde hay un volumen, y `b.txt` en `/tmp`. Lo paras, lo arrancas, lo borras y creas otro con el mismo volumen. ¿Qué archivos hay después de cada paso?

2. **Un punto y una barra.** ¿Qué diferencia hay entre estas dos órdenes? ¿Qué verás en tu carpeta después de cada una?
   - a) `docker run --rm -v notas:/datos libreta Pau 5`
   - b) `docker run --rm -v ./notas:/datos libreta Pau 5`

3. **No encuentra el programa.** Una compañera escribe `docker run --rm -v ./datos:/app libreta Pau 5` y le sale `can't open file '/app/apunta.py'`. Jura que la imagen está bien, y es verdad. ¿Qué ha pasado? ¿Qué tenía que escribir?

4. **Actualizar.** Tienes Postgres 19.0 en marcha, con los datos en el volumen `datos-db`, y sale la 19.1. Escribe los pasos para ponerla sin perder nada. ¿Qué harías antes del primero?

5. **«Lo he limpiado todo».** Alguien para y borra el contenedor de su base de datos para cambiarle una opción. Antes de crear el nuevo, ve poco espacio en el disco y escribe `docker volume prune -a`. ¿Qué acaba de pasar?

6. **¿Verdadero o falso?**
   - a) `docker stop` borra lo que el contenedor ha escrito.
   - b) Dos contenedores pueden usar el mismo volumen.
   - c) Al hacer otra versión de la imagen se vacían los volúmenes.
   - d) Si borras una carpeta de tu ordenador que está montada, el contenedor conserva una copia.

::::{div}
:class: afondo
7. **Archivos que no puedes borrar.** Un programa en un contenedor te ha dejado cien informes en tu carpeta, en Linux, y al borrarlos te dice `Permission denied`. ¿De quién son? ¿Cómo haces que la próxima vez sean tuyos?

8. **Cuánto puedes perder.** Haces una copia del volumen cada $T$ horas, y el ordenador se puede estropear en cualquier momento con la misma probabilidad. ¿Cuántas horas de trabajo pierdes, de media? ¿Y como mucho? Si copiar cuesta $c$ minutos tuyos y cada hora perdida te cuesta $h$ minutos de rehacerla, ¿qué dos cosas hay que comparar para elegir $T$?
::::

## Solucionario

1. Después de parar y arrancar, los dos. Después de borrarlo y crear otro, solo `a.txt`, que estaba en el volumen.

2. La a) escribe en un volumen que se llama `notas`, y en tu carpeta no verás nada. La b) escribe en la carpeta `notas`, que está al lado, y dentro verás `notas.txt`.

3. Ha puesto su carpeta encima de `/app`, que es donde estaba el programa, y lo ha tapado. Los datos van en `/datos`: `docker run --rm -v ./datos:/datos libreta Pau 5`.

4. Primero, una copia. Después: `docker pull postgres:19-alpine`, `docker rm -f db`, y la misma orden `docker run` de siempre, con el mismo `-v datos-db:/var/lib/postgresql`. Entre la 19.0 y la 19.1 los datos sirven tal cual. Para pasar a la 20 haría falta convertirlos.

5. Ha borrado los datos. En ese momento ningún contenedor usaba el volumen, y con `-a` se borran también los que tienen nombre. Solo los recupera si tenía una copia.

6. a) **Falso.** Siguen ahí hasta que se borra el contenedor. b) **Verdadero.** c) **Falso.** La imagen y los volúmenes no se conocen. d) **Falso.** No hay ninguna copia: es la misma carpeta, vista desde dentro.

::::{div}
:class: afondo
7. Son de `root`, que es quien ejecutaba el programa dentro. La próxima vez, `docker run --user $(id -u):$(id -g) …`. Los de ahora los puedes cambiar de dueño con `sudo chown -R $(id -u):$(id -g) informes`.

8. De media, $T/2$ horas. Como mucho, $T$. Hay que comparar lo que gastas en copiar, que baja al subir $T$, con lo que esperas perder, que sube con $T$: es la probabilidad de avería multiplicada por $h \cdot T/2$. Si copiar lo hace una máquina sola, $c$ es casi cero, y entonces conviene un $T$ pequeño.
::::
