---
title: "El primer contenedor"
subtitle: "¿Qué pasa al escribir docker run?"
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Con un molde haces las galletas que quieras. Todas salen iguales.

Después, cada una va por su lado. A una le pones azúcar, a otra le das un mordisco. Las demás no se enteran, y el molde tampoco.

Puedes comerte todas las galletas y el molde sigue en el cajón.

## La pregunta

Has escrito `docker run hello-world` y ha salido un saludo. Después, `docker ps`, y la lista está vacía.

¿Ha pasado algo de verdad? ¿Queda algo en tu ordenador?

## La idea

| En la cocina | En Docker |
|---|---|
| El molde | Una **imagen**. No cambia |
| Una galleta | Un **contenedor**, hecho con esa imagen |
| Hacer una galleta | `docker run` |
| Tirar una galleta | `docker rm` |

La palabra que más confunde es *run*. No significa «ejecuta el contenedor que tengo». Significa **haz uno nuevo** y ponlo en marcha.

## Construcción

### 1 · Diez órdenes seguidas

:::{tip} Predice
Escribes `docker run hello-world` dos veces. Al acabar, ¿cuántos contenedores hay? Activa «Predicción» y ve diciendo qué cambia en cada paso.
:::

```{anywidget} ../widgets/vida.mjs
{"titulo":"Imágenes y contenedores, orden a orden","etiqueta":"1 · La vida","idea":"Arriba, lo que escribes y lo que contesta. Abajo, lo que hay en tu ordenador después de cada orden.",
"archivo":"datos/parte1/primero.json",
"notas":[
"Un Docker recién estrenado: ni imágenes ni contenedores.",
"No tenía la imagen, así que la descarga. Con ella hace un contenedor y lo pone en marcha. El programa saluda y termina. **El contenedor se para, pero sigue ahí.** No le has puesto nombre, y Docker se lo ha inventado.",
"Solo los títulos. `docker ps` enseña los contenedores **en marcha**, y no hay ninguno.",
"Con `-a` salen todos. Ahí está: `Exited (0)`. El cero quiere decir que acabó bien.",
"Esta vez no descarga nada. Y hace **otro** contenedor: no aprovecha el de antes.",
"Este no acaba enseguida, porque duerme 300 segundos. `-d` lo deja trabajando detrás y te devuelve la terminal. `--name` le pone nombre. Eso tan largo que contesta es su número de identidad.",
"Ahora sí hay una fila: uno en marcha.",
"Lo para, pero no lo borra. Ha tardado **10 segundos**. En el apartado 6 verás por qué.",
"Es el mismo contenedor, otra vez en marcha. `start` no hace uno nuevo.",
"`rm` lo borra. Con `-f`, aunque esté en marcha.",
"Borra de golpe los que están parados. **Las imágenes siguen:** puedes volver a empezar sin descargar nada."]}
```

Ahí estaba el saludo. El contenedor nació, habló y se paró, todo en unos segundos. Y después se quedó guardado, sin que lo vieras.

### 2 · Una imagen, dos contenedores

Dos contenedores de la misma imagen. El primero escribe un archivo. El segundo lo busca.

:::{tip} Predice
¿Lo encuentra?
:::

```{anywidget} ../widgets/vida.mjs
{"titulo":"Uno escribe y otro busca","etiqueta":"2 · Cada uno, lo suyo","idea":"En granate, los archivos que un contenedor ha añadido por su cuenta.",
"archivo":"datos/parte1/hermanos.json",
"notas":[
"Ya tienes la imagen `alpine`: un Linux muy pequeño.",
"`uno` escribe `nota.txt`, la lee y se para. El archivo se queda dentro de él.",
"`dos` sale de la misma imagen y busca el archivo. **No está.** Cada contenedor escribe en su sitio.",
"`docker diff` dice qué tiene `uno` que no tenga su imagen. La `A` es de «añadido».",
"Al borrar `uno`, su archivo se va con él. **Lo que quieras conservar no puede vivir solo ahí dentro.** El capítulo 9 trata de eso."]}
```

La imagen no ha cambiado en ningún momento. Es la misma antes, durante y después.

### 3 · La orden, pieza a pieza

```bash
docker run -d --name siesta alpine sleep 300
```

| Pieza | Qué dice |
|---|---|
| `docker run` | Haz un contenedor nuevo y ponlo en marcha |
| `-d` | Déjalo trabajando detrás |
| `--name siesta` | Llámalo así |
| `alpine` | Usa esta imagen |
| `sleep 300` | Dentro, ejecuta esto |

**El nombre de la imagen parte la orden en dos.** Lo que va antes es para Docker. Lo que va después es para el programa de dentro. Si pones `--name` al final, el contenedor intentará ejecutar un programa que se llama `--name`.

Otras dos opciones que usarás a diario:

- **`--rm`** borra el contenedor en cuanto acaba. Para pruebas, ponla siempre.
- **`-it`** conecta tu teclado con el programa de dentro.

### 4 · Entrar a mirar

Con `-it` puedes meterte dentro y escribir:

```bash
docker run -it --rm alpine sh
```

Estás en un Linux que hace un momento no tenías. Prueba `ls` y `cat /etc/os-release`. Con `exit` sales, y no queda nada.

También sirve para probar un lenguaje **sin instalarlo**. Aquí se abre un Python 3.14:

```bash
docker run -it --rm python:3.14-slim
```

En Docker Hub hay imágenes oficiales de casi todos los lenguajes de esta colección: `julia`, `r-base`, `rust`, `golang`, `haskell`, `gcc`.

### 5 · Probarlo en tu ordenador

| Qué quieres | Orden |
|---|---|
| Hacer un contenedor y ponerlo en marcha | `docker run --rm hello-world` |
| Ver los que están en marcha | `docker ps` |
| Verlos todos | `docker ps -a` |
| Leer lo que ha escrito uno | `docker logs siesta` |
| Parar uno, y volver a ponerlo en marcha | `docker stop siesta` y `docker start siesta` |
| Borrar uno | `docker rm siesta` |
| Borrar todos los parados | `docker container prune` |
| Ver las imágenes | `docker image ls` |

::::{div}
:class: afondo
### 6 · Los diez segundos

`docker stop` no apaga de golpe. Primero le **pide** al programa que termine, y le da 10 segundos. Si no hace caso, lo corta.

Los programas bien hechos escuchan ese aviso, guardan lo que tengan a medias y salen. `sleep` no lo escucha: dentro del contenedor es el programa número 1, y Linux no aplica al número 1 el final de siempre. Por eso agota el plazo.

Lo hemos medido de tres maneras:

| Cómo se para | Tarda | Queda como |
|---|---|---|
| `docker stop siesta` | 10,1 s | `Exited (137)` |
| `docker stop -t 1 siesta` | 1,1 s | `Exited (137)` |
| Creado con `docker run --init …`, y `docker stop` | 0,1 s | `Exited (143)` |

`--init` pone delante un programa minúsculo que sí escucha, y que pasa el aviso.

Los números también dicen algo. Por encima de 128, son $128$ más el número de la señal que lo terminó. $137 = 128 + 9$, y la señal 9 es «córtalo ya». $143 = 128 + 15$, y la 15 es «termina, por favor».
::::

## Conexiones

- En programación, la imagen es la **clase** y cada contenedor es un **objeto**. De una clase salen los objetos que quieras, y cambiar uno no cambia los demás.
- Borrar un contenedor no toca la imagen, igual que borrar un ejemplo no toca la definición.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"python","ruta":"/capitulos/clases","texto":"Una clase y sus objetos. Es la misma relación que hay entre imagen y contenedor."},
{"libro":"git","ruta":"/capitulos/commit","texto":"Un commit tampoco cambia. Lo que haces después es otra cosa, encima."}
]}
```

## La grieta

`docker ps` dice que `siesta` está en marcha. Si le preguntas a él qué programas tiene, contesta que uno, el número 1. Tu ordenador tiene decenas.

¿Está `siesta` en tu ordenador, o en otro sitio?

## Ejercicios

1. **Cuenta.** En un Docker vacío escribes tres veces `docker run hello-world` y dos veces `docker run --rm hello-world`. ¿Cuántas imágenes hay? ¿Cuántas filas enseña `docker ps`? ¿Y `docker ps -a`?

2. **Escríbela tú.** Un contenedor de `alpine` que se llame `reloj`, que enseñe la fecha con `date` y que se borre al acabar.

3. **¿Qué falla?** Alguien escribe esto y sale un error muy largo. Al final pone `exec: "--name": executable file not found`. ¿Qué ha hecho mal?

   ```bash
   docker run alpine --name prueba
   ```

4. **Nombre repetido.** Ayer hiciste un contenedor con `docker run --name reloj alpine date`. Hoy repites la orden y contesta `Conflict. The container name "/reloj" is already in use`. ¿Por qué, si ayer ya acabó? Da dos soluciones.

5. **¿`run` o `start`?**
   - a) Ayer paraste `siesta` y quieres seguir con el mismo.
   - b) Quieres otro igual, desde cero.
   - c) Quieres recuperar un archivo que escribiste dentro de `siesta`.

6. **¿Verdadero o falso?**
   - a) Al **parar** un contenedor se pierde lo que había escrito.
   - b) Una imagen puede no tener ningún contenedor.
   - c) `docker rm` borra también la imagen.
   - d) Dos contenedores de la misma imagen ven los archivos el uno del otro.

::::{div}
:class: afondo
7. **Leer el final.** Un contenedor aparece como `Exited (3)`, otro como `Exited (137)` y otro como `Exited (143)`. ¿Cuál acabó porque quiso? ¿A cuál lo cortaron? ¿Cuál hizo caso cuando se lo pidieron?
::::

## Solucionario

1. **Una** imagen. `docker ps`, **ninguna** fila: ya han acabado todos. `docker ps -a`, **tres**: los dos hechos con `--rm` se han borrado solos. Lo hemos ejecutado y es lo que sale.

2. `docker run --rm --name reloj alpine date`

3. Ha puesto `--name` detrás de la imagen. Docker cree que es el programa que hay que ejecutar dentro. Lo correcto es `docker run --name prueba alpine`.

4. Porque acabó, pero **sigue guardado**, y su nombre está ocupado. Puedes borrarlo con `docker rm reloj`, o elegir otro nombre. Para que no vuelva a pasar, `--rm`.

5. a) `docker start siesta`. b) `docker run`, con otro nombre. c) `start`: el archivo está en **ese** contenedor. Uno nuevo no lo tendría.

6. a) **Falso.** Se pierde al **borrarlo**. b) **Verdadero.** Es lo que queda después de `docker container prune`. c) **Falso.** d) **Falso.** Es lo que les pasa a `uno` y `dos`.

::::{div}
:class: afondo
7. El `3` acabó por su cuenta: es un número que eligió el propio programa, normalmente para decir que algo fue mal. Al `137` lo cortaron, porque $137 = 128 + 9$. El `143` hizo caso a la petición, porque $143 = 128 + 15$.
::::
