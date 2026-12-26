---
title: "Todo de una vez"
subtitle: ¿Puedo arrancarlo con una sola orden?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Un grupo toca esta noche en una sala que no conoce. Hay dos maneras de contarle al técnico lo que necesitan.

Por teléfono: «pon la batería, ahora un micro a la izquierda, no, el otro». O con un plano del escenario: batería al fondo, dos micros delante, el bajo a la derecha.

Con el plano, el técnico mira lo que ya hay y pone lo que falta. Si está todo, no toca nada.

## La pregunta

La academia necesita una red, un volumen, un archivo con la clave y dos contenedores llenos de opciones. Son cinco órdenes, y van en orden.

¿Se le puede dar a Nora un plano, en vez de una lista de órdenes?

## La idea

| En la sala | En Docker |
|---|---|
| Ir diciendo «pon esto, enchufa aquello» | Las órdenes `docker` de los capítulos anteriores |
| El plano del escenario | El archivo **`compose.yaml`** |
| Cada músico del plano | Un **servicio**, *service* |
| Dejarlo todo como en el plano | **`docker compose up`** |

**No escribes qué hay que hacer. Escribes cómo tiene que quedar.**

## Construcción

### 1 · De las órdenes al plano

Esto es lo que había que teclear:

```{literalinclude} ../programas/13/ordenes.sh
:language: bash
```

Y esto es lo mismo, dicho con **Docker Compose**. Hemos ejecutado las dos versiones, y la página contesta igual: `La media es 7.13`.

:::{tip} Predice
Casi todo lo de las órdenes está también en el archivo, con otro aspecto. Búscalo. Y ojo: hay cosas que ya no hace falta escribir.
:::

```{anywidget} ../widgets/traduce.mjs
{"titulo":"¿Dónde ha ido cada cosa?","etiqueta":"1 · Traducir","idea":"Toca la línea de `compose.yaml` que hace lo mismo que el trozo marcado.","archivo":"datos/parte4/compose.json",
"trozos":[
{"linea":3,"trozo":"--name db","va":[1],"porque":"Es el nombre del servicio. Y es también el nombre por el que la web lo encuentra en la red."},
{"linea":8,"trozo":"postgres:19-alpine","va":[2],"porque":"La imagen de la que sale. Aquí lleva la palabra `image` delante."},
{"linea":2,"trozo":"docker build -t web .","va":[11],"porque":"`build: .` quiere decir «constrúyela con la receta de esta carpeta». El nombre de la imagen lo pone él."},
{"linea":0,"trozo":"docker network create academia","va":[],"porque":"Compose crea una red para cada proyecto y mete dentro todos sus servicios. Si solo necesitas una, no la escribes."},
{"linea":4,"trozo":"-v datos:/var/lib/postgresql","va":[7],"porque":"Se escribe igual: el volumen, dos puntos, y la carpeta de dentro."},
{"linea":1,"trozo":"docker volume create datos","va":[18,19],"porque":"Los volúmenes con nombre se apuntan al final, fuera de los servicios. Compose lo crea si no existe."},
{"linea":10,"trozo":"-v ./clave.txt:/run/secrets/clave:ro","va":[14,21,22,23],"porque":"Abajo dices de qué archivo sale el secreto, y en cada servicio, si le toca. Compose lo deja en `/run/secrets/clave`."},
{"linea":12,"trozo":"-p 127.0.0.1:8080:8000","va":[15,16],"porque":"El mismo orden de siempre: primero el puerto de fuera. Las comillas son una buena costumbre: sin ellas, algunos puertos se leen como un número."},
{"linea":9,"trozo":"--network academia","va":[],"porque":"Los dos servicios ya están en la red del proyecto. No hay que decirlo."}]}
```

En este archivo **los espacios del principio importan**: dicen qué va dentro de qué. Con uno de menos en `build: .`, Compose no sigue:

```text
yaml: line 13: mapping values are not allowed in this context
```

El número de línea se acerca, pero no siempre acierta. Aquí el error estaba en la 12.

### 2 · Levantar, cambiar y recoger

Ahora vamos a usarlo como en un día cualquiera. Fíjate en qué piezas cambian y cuáles son **las mismas** de antes.

:::{tip} Predice
Activa «Predicción». La segunda orden es igual que la primera. ¿Qué hará?
:::

```{anywidget} ../widgets/conjunto.mjs
{"titulo":"¿Qué cambia con cada orden?","etiqueta":"2 · Un día cualquiera","idea":"Una pieza es la misma si Docker conserva su identificador. Lo hemos mirado después de cada orden.","archivo":"datos/parte4/compose.json",
"notas":[
"El archivo está escrito y la imagen, construida. Todavía no hay nada en marcha.",
"Una orden, y aparecen las cuatro piezas. La página contesta 7.13.",
"Compose compara lo que hay con lo que dice el archivo. Está todo, así que **no toca nada**. Puedes repetirla sin miedo.",
"Nora saca un 10. No cambia ninguna pieza: cambia lo que hay **dentro** del volumen. La media sube a 7.70.",
"Compose construye otra imagen y cambia **solo la web**. La base de datos ni se entera.",
"`down` quita los contenedores y la red. El volumen se queda, y con él las notas.",
"Contenedores nuevos y red nueva, pero el volumen de siempre. El 10 de Nora sigue ahí.",
"Con `-v` se lleva también el volumen. **Un guion y una letra, y no pregunta.**",
"Todo nuevo, también el volumen. Postgres vuelve a leer `notas.sql`, que no sabe nada de Nora: 7.13."]}
```

Quédate con estas tres:

| Orden | Qué hace | ¿Pierdes datos? |
|---|---|---|
| `docker compose up -d` | Deja todo como dice el archivo | No |
| `docker compose down` | Quita contenedores y red | No |
| `docker compose down -v` | Quita también los volúmenes | **Sí** |

### 3 · Lo que pone él

Compose le da un nombre al proyecto: el de la carpeta. Con él empieza el nombre de todo lo demás.

| En el archivo | En Docker, si la carpeta se llama `academia` |
|---|---|
| `web` | El contenedor `academia-web-1` |
| `datos` | El volumen `academia_datos` |
| Nada | La red `academia_default` |

Entre ellos se siguen llamando `db` y `web`. Pero si cambias el nombre de la carpeta, para Compose es **otro proyecto**, con otro volumen. Los datos no se han borrado: están en el del nombre antiguo.

:::{note} Si copias un ejemplo antiguo
Muchos empiezan por `version: "3.8"`. Ya no sirve para nada, y Compose te lo dice: ``the attribute `version` is obsolete, it will be ignored``. Puedes borrar esa línea.
:::

### 4 · Probarlo en tu ordenador

Los programas están en [la carpeta `programas/13`](https://github.com/achanesespigares/docker-acinstitut/tree/main/programas/13) del libro. Falta la clave, a propósito. Créala tú:

```bash
echo azul-42-inventada > clave.txt
```

| Qué quieres | Orden |
|---|---|
| Levantarlo todo | `docker compose up -d` |
| Ver cómo está | `docker compose ps` |
| Leer lo que dicen | `docker compose logs -f` |
| Aplicar un cambio en el código | `docker compose up -d --build` |
| Entrar en la base de datos | `docker compose exec db psql -U postgres` |
| Recogerlo todo menos los datos | `docker compose down` |

Haz `up` dos veces seguidas, y léelo. La segunda dice `Running` donde la primera decía `Started`.

::::{div}
:class: afondo
### 5 · Un hueco en el plano

A Nora el puerto 8080 se le queda ocupado. No hace falta que toque el archivo si le dejas un hueco:

```yaml
    ports:
      - "127.0.0.1:${PUERTO:-8080}:8000"
```

Se lee «el valor de `PUERTO`, y si no hay ninguno, 8080». Compose lo busca en un archivo `.env` al lado del plano. Con `PUERTO=9090` escrito ahí, `docker compose config` enseña el puerto 9090. Sin el archivo, el 8080.

`docker compose config` no arranca nada. Enseña el plano como Compose lo ha entendido, con los huecos llenos. Es lo primero que hay que mirar cuando algo no sale como esperas.
::::

## Conexiones

- En matemáticas, una operación que da lo mismo una vez que muchas se llama **idempotente**: $f(f(x)) = f(x)$. Redondear lo es, y proyectar sobre una recta también. `up` lo es, y por eso se puede repetir tranquilamente. Sumar 1 no lo es, y `docker run` tampoco: cada vez hace otro contenedor.
- El plano es un archivo de texto. Va al repositorio con el código, y quien lo clona lo levanta. La clave, no.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"git","ruta":"/capitulos/commit","texto":"El plano también se guarda en cada foto del proyecto."},
{"libro":"sql","ruta":"/","texto":"La base de datos que aquí se levanta con una orden."}
]}
```

## La grieta

Cambias la web para que pregunte a la base de datos nada más arrancar.

La primera vez, falla. Repites la misma orden, sin tocar nada, y funciona. ¿Qué ha cambiado?

## Ejercicios

1. **Al plano.** Escribe el `compose.yaml` que hace lo mismo que esta orden. El volumen `apuntes` no existe todavía.

   ```bash
   docker run -d --name reloj -p 127.0.0.1:9000:80 \
     -e TZ=Europe/Madrid -v apuntes:/notas nginx
   ```

2. **¿Qué sigue ahí?** Después de cada orden, di si siguen los contenedores, la red y los datos: a) `docker compose down`; b) `docker compose up -d`, con todo ya en marcha; c) `docker compose down -v`.

3. **La carpeta copiada.** Copias la carpeta `academia` entera, la llamas `copia` y, con la primera en marcha, haces `docker compose up -d` en la segunda. ¿Cuántos volúmenes hay? ¿Qué falla?

4. **El cambio que no se ve.** Cambias una palabra en `web.py` y haces `docker compose up -d`. La página sigue igual. ¿Por qué? ¿Qué falta?

5. **El plano de Nora.** Nora clona el repositorio y hace `docker compose up -d`. Compose le contesta que no encuentra `clave.txt`. ¿Es un fallo del repositorio? ¿Qué le pondrías en el README?

6. **¿Verdadero o falso?**
   - a) `docker compose up` crea contenedores nuevos cada vez que lo ejecutas.
   - b) Si cambias el nombre de la carpeta, los datos se borran.
   - c) Dentro de la red, la web encuentra a la base de datos con el nombre `db`.
   - d) `compose.yaml` puede ir a GitHub.

::::{div}
:class: afondo
7. **Tres webs.** `docker compose up -d --scale web=3` pide tres contenedores de la web. Con el archivo del capítulo, solo arranca uno. ¿Por qué? ¿Y si en `ports` escribes `"127.0.0.1:8080-8082:8000"`?

8. **¿Es idempotente?** Di cuáles lo son, y por qué: a) $f(x) = |x|$; b) $f(x) = x^2$; c) ordenar una lista; d) «echa una cucharada de sal»; e) «que la sopa tenga 5 g de sal».
::::

## Solucionario

1. El puerto, entre comillas. Y `apuntes` se apunta también al final.

   ```yaml
   services:
     reloj:
       image: nginx
       environment:
         TZ: Europe/Madrid
       ports:
         - "127.0.0.1:9000:80"
       volumes:
         - apuntes:/notas

   volumes:
     apuntes:
   ```

2. a) Se van los contenedores y la red. Los datos siguen. b) Sigue todo, y es lo mismo que había. c) No queda nada, tampoco los datos.

3. Dos: `academia_datos` y `copia_datos`. Son proyectos distintos. La base de datos de la copia arranca, porque no abre ningún puerto. La web no puede: `Bind for 127.0.0.1:8080 failed: port is already allocated`.

4. El código se copia al construir la imagen, y no la has vuelto a construir. Falta `--build`.

5. No, está bien hecho: la clave no tiene que estar ahí. En el README se dice que hay que crear `clave.txt` con una contraseña, y se da la orden.

6. a) **Falso.** Si ya está todo como dice el archivo, no toca nada. b) **Falso.** Siguen en el volumen del proyecto antiguo. c) **Verdadero.** d) **Verdadero.** Y conviene. Lo que no puede ir es `clave.txt`.

::::{div}
:class: afondo
7. Las tres quieren el puerto 8080 de tu ordenador, y solo cabe una: `port is already allocated`. Con el rango hay sitio para las tres, y contestan en el 8080, el 8081 y el 8082.

8. a) Sí: $||x|| = |x|$. b) No: $(x^2)^2 = x^4$. c) Sí: una lista ordenada ya no cambia. d) No: cada vez está más salada. e) Sí. Es la diferencia entre decir **qué hacer** y decir **cómo tiene que quedar**.
::::
