---
title: "Cuando algo falla"
subtitle: ¿Dónde miro?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Un coche no va. Hay quien cambia la batería, luego las bujías, luego el motor de arranque, y a la cuarta pieza acierta.

Y hay quien hace tres preguntas. ¿Gira la llave? ¿Suena el motor? ¿Llega gasolina? Cada respuesta descarta medio coche.

El segundo cobra menos.

## La pregunta

La página sale en blanco. Puede ser el código, la receta, el plano, la red, la clave, la memoria o el puerto.

¿Cuál miras primero?

## La idea

| En el taller | En Docker |
|---|---|
| ¿Gira la llave? | `docker compose ps -a`: quién está en marcha y quién se ha parado |
| ¿Qué ruido hace? | `docker compose logs`: qué ha dicho cada uno |
| ¿Llega la gasolina? | Los puertos, los nombres y los ajustes |
| Abrir el capó | `docker compose exec web sh`: entrar y mirar |

**No cambies nada hasta saber qué pasa.** Cada orden de esta tabla solo mira. Ninguna rompe nada.

## Construcción

### 1 · Seis averías

Es el proyecto del capítulo 13, estropeado de seis maneras. Las seis son de las que pasan de verdad.

:::{tip} Predice
Mira las pistas que quieras y di qué pasa. Intenta que te baste con una o dos.
:::

```{anywidget} ../widgets/detective.mjs
{"titulo":"¿Qué le pasa?","etiqueta":"1 · Seis averías","idea":"Cada pista es lo que contestó esa orden. De `ps` y de `env` enseñamos lo que importa, y de los registros, las últimas líneas.","archivo":"datos/parte4/averias.json",
"pistas":{"ps":"¿Quién está en marcha?","web":"¿Qué dice la web?","db":"¿Qué dice la base de datos?","abrir":"¿Contesta la página?","ajustes":"¿Qué ajustes tiene?","codigo":"¿Es mi código?"},
"casos":[
{"id":"1","sintoma":"Un proyecto recién escrito. El navegador dice que no puede conectar.","causa":"Los puertos están al revés","basta":["ps"],"porque":"`127.0.0.1:8000->8080`: fuera el 8000, y dentro el 8080. Pero la web escucha dentro en el 8000. Primero va el de fuera: `8080:8000`. Aquí no ha fallado ningún programa, y por eso los registros están tranquilos."},
{"id":"2","sintoma":"La página se abre, y sale en blanco.","causa":"El nombre de la base de datos está mal","basta":["web","ajustes"],"porque":"Lo dice la última línea de la web: no encuentra a `bd`. El servicio se llama `db`. Es una errata en el ajuste `DB` de `compose.yaml`, no un fallo del programa."},
{"id":"3","sintoma":"El navegador no puede conectar. Ayer funcionaba, y alguien ha «ordenado» el archivo.","causa":"A la web no le llega el archivo con la clave","basta":["web"],"porque":"La web se ha parado, con un `Exited (1)`. Y lo último que dijo es que no existe `/run/secrets/clave`. Al ordenar, se ha perdido la línea `secrets: [clave]` de la web."},
{"id":"4","sintoma":"Has cambiado la contraseña en `clave.txt` y lo has levantado otra vez. Ahora la página sale en blanco.","causa":"La base de datos sigue con la contraseña antigua","basta":["web","db"],"porque":"La web usa la clave nueva. Postgres solo hace caso a ese archivo **la primera vez**, cuando crea sus archivos, y el volumen ya existía. Hay que cambiarla dentro: está en el apartado 4."},
{"id":"5","sintoma":"El navegador no puede conectar. Un compañero «optimizó» el archivo antes de irse.","causa":"La web se queda sin memoria","basta":["ps"],"porque":"`Exited (137)`, y ni una palabra en los registros. El 137 quiere decir que la han cortado desde fuera. Tenía un límite de 12 MB, y a Python no le llega ni para empezar. A quien cortan así no le da tiempo a decir nada."},
{"id":"6","sintoma":"Has cambiado el texto de la página y has hecho `docker compose up -d`. Sigue saliendo el de antes.","causa":"La imagen es la de antes del cambio","basta":["codigo"],"porque":"En tu carpeta está el cambio, y en el contenedor no. El código se copió al construir la imagen. Falta `--build`."}]}
```

¿Has visto el patrón? Con `ps -a` y los registros de quien falla se resuelven casi todas. Empieza siempre por ahí.

### 2 · El número con el que acaba

Cuando un contenedor se para, `ps -a` dice con qué número: `Exited (137)`. Lo hemos provocado de ocho maneras:

| Número | Qué ha pasado | Dónde mirar |
|---|---|---|
| 0 | Ha acabado bien | ¿Tenía que acabar? |
| 1 | Ha fallado el programa | Los registros |
| 125 | Docker no ha entendido la orden | Lo que has escrito |
| 126 | Ha encontrado el programa, y no puede ejecutarlo | Los permisos del archivo |
| 127 | No encuentra el programa | El nombre, y la receta |
| 137 | Lo han cortado de golpe | La memoria, o un `docker kill` |
| 139 | Ha tocado memoria que no era suya | Una librería en C, casi siempre |
| 143 | Le han pedido que acabe, y ha acabado | Nada: es un `docker stop` |

### 3 · Cuando no dice nada

Está en marcha, y los registros están vacíos. Antes de sospechar, un detalle de Python: si no escribe en una terminal, **guarda lo que imprime y lo suelta cuando tiene bastante**.

Este programa escribe nueve líneas en tres segundos. Miramos justo después:

| Cómo arranca | Líneas en `docker logs` |
|---|---|
| Tal cual | 0 |
| Con `-e PYTHONUNBUFFERED=1` | 9 |

Con ese ajuste lo escribe al momento. `python -u` hace lo mismo, y por eso está en la receta de la academia.

### 4 · Cambiar la contraseña sin perder los datos

La cuarta avería tiene un arreglo rápido, `docker compose down -v`. Funciona porque **borra la base de datos** y la crea de nuevo, con la clave nueva y sin tus notas.

El bueno es decírselo a Postgres:

```bash
docker compose exec db psql -U postgres \
  -c "alter user postgres password 'verde-77-inventada'"
```

Contesta `ALTER ROLE`. La página vuelve, y las notas siguen.

:::{warning} El arreglo que lo arregla todo
Cuando no sabes qué pasa, `down -v` es muy tentador. Quita el síntoma, los datos y la pista. **Primero entiende el fallo.** Y si vas a borrar, haz antes una copia.
:::

### 5 · Probarlo en tu ordenador

En [la carpeta `programas/15`](https://github.com/achanesespigares/docker-acinstitut/tree/main/programas/15) están los seis archivos: `caso-1.yaml`, `caso-2.yaml`… En el 4 tienes que cambiar tú `clave.txt` entre un arranque y otro, y en el 6, el texto de `web.py`.

| Qué quieres saber | Orden |
|---|---|
| Quién está en marcha | `docker compose ps -a` |
| Qué ha dicho la web | `docker compose logs web` |
| Solo lo último, y seguir mirando | `docker compose logs -f --tail 20 web` |
| Qué ajustes tiene | `docker compose exec web env` |
| Cómo ha entendido Compose el archivo | `docker compose config` |
| Entrar a mirar | `docker compose exec web sh` |

En clase va muy bien por parejas: uno estropea una línea, y el otro la busca sin mirar el archivo.

::::{div}
:class: afondo
### 6 · Alguien que mire desde al lado

Las imágenes pequeñas no traen `curl`, y a veces ni siquiera una terminal. No hace falta meter nada en la tuya. Se pone otro contenedor **en la misma red**, y se pregunta desde ahí:

```bash
docker run --rm --network container:web \
  alpine wget -qO- http://localhost:8000
```

`--network container:web` quiere decir «con la red de `web`». Para ese Alpine, `localhost` es la web. Contesta `La media es 7.5`.

Así separas dos preguntas. Si contesta desde al lado y no desde tu ordenador, la web está bien y el problema es el puerto.
::::

## Conexiones

- Con $n$ sospechosos y preguntas de sí o no, lo mejor que puedes hacer es que cada una descarte la mitad. Bastan $\log_2 n$ preguntas, redondeando hacia arriba: con 6 averías, 3. Quien va probando de una en una puede necesitar 5.
- Un síntoma no es una causa. La avería 2 y la 4 se ven igual desde el navegador, y no tienen nada que ver.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"git","ruta":"/capitulos/revisar","texto":"Partir por la mitad para encontrar qué cambio lo rompió."},
{"libro":"ciberseguridad","ruta":"/capitulos/fallar","texto":"Qué debe contar un programa cuando falla, y qué no."}
]}
```

## La grieta

La web se quedó sin memoria porque tenía un límite de 12 MB.

¿Y las que no tienen ninguno? ¿Cuánta pueden gastar? ¿Y qué más pueden hacer en tu ordenador?

## Ejercicios

1. **¿Por dónde empiezas?** Di qué orden ejecutarías primero: a) la página no se abre; b) la página se abre, pero sale en blanco; c) la página enseña un texto antiguo.

2. **Leer el número.** ¿Qué ha pasado, y qué harías?
   - a) `web` · `Exited (127)`
   - b) `web` · `Exited (0) 2 seconds ago`
   - c) `copia` · `Exited (0) 2 hours ago`, y es un programa que hace una copia y acaba
   - d) `web` · `Exited (137)`

3. **Tres líneas.** ¿Qué está mal en cada caso?
   - a) `failed to resolve host 'localhots'`
   - b) `password authentication failed for user "postgres"`
   - c) `Bind for 127.0.0.1:8080 failed: port is already allocated`

4. **La misma pinta.** Las averías 2 y 4 dejan la página en blanco. ¿Qué orden las distingue? ¿Qué palabra buscas?

5. **El que lo arregla todo.** Un compañero dice: «A mí se me quita siempre con `down -v`». ¿Qué ha perdido cada vez? ¿Cuándo sí tiene sentido hacerlo?

6. **¿Verdadero o falso?**
   - a) Si `ps` dice `Up`, el programa funciona.
   - b) Si los registros están vacíos, no ha pasado nada.
   - c) `docker compose logs` funciona aunque el contenedor se haya parado.
   - d) `docker compose exec` funciona aunque el contenedor se haya parado.

::::{div}
:class: afondo
7. **De dónde salen los números.** En Linux, a un programa que corta una señal se le apunta 128 más el número de la señal. ¿Qué señales son 137, 139 y 143? Con Ctrl C se envía la señal 2. ¿Qué número verás?

8. **¿Cuántas preguntas?** Un proyecto funcionaba hace 40 cambios, y ahora no. Cada prueba dice si un cambio concreto está bien o mal. ¿Cuántas pruebas hacen falta, como mucho, si partes por la mitad? ¿Y si vas de una en una?
::::

## Solucionario

1. a) `docker compose ps -a`: si alguien se ha parado, y qué puertos hay. b) `docker compose logs web`: el servidor contesta, así que está en marcha y ha fallado por dentro. c) Compara el código de tu carpeta con el del contenedor. Casi siempre falta `--build`.

2. a) No encuentra el programa: mira el `CMD` de la receta. b) Ha acabado bien, y una web no tiene que acabar: mira si el `CMD` es el que toca. c) Nada: es lo que tenía que hacer. d) Lo han cortado: mira si tiene un límite de memoria.

3. a) Una errata: `localhots`. Y ojo, porque desde un contenedor `localhost` tampoco sería la base de datos. b) La clave de la web y la de la base de datos no son la misma. c) Otro programa ya tiene el 8080.

4. `docker compose logs web`. En la 2 dice `resolve host`, que es un problema de nombres. En la 4, `password`, que es de clave.

5. Los datos, y la ocasión de saber qué fallaba. Tiene sentido con datos de prueba, cuando quieres empezar de cero a propósito.

6. a) **Falso.** Está en marcha, que no es lo mismo. b) **Falso.** Puede que Python aún no lo haya soltado, o que lo hayan cortado de golpe. c) **Verdadero.** Y es cuando más falta hace. d) **Falso.** Contesta que el servicio no está en marcha.

::::{div}
:class: afondo
7. $137 - 128 = 9$, KILL, la que no se puede evitar. $139 - 128 = 11$, SEGV, memoria que no es suya. $143 - 128 = 15$, TERM, «acaba, por favor». Con Ctrl C, $128 + 2 = 130$.

8. Partiendo por la mitad, $\log_2 40 \approx 5{,}3$: **seis** como mucho. De una en una, hasta 39. Es lo que hace `git bisect`.
::::
