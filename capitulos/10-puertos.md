---
title: "Puertos"
subtitle: ¿Por qué no se abre la página?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

En un instituto hay un teléfono en cada despacho. El de secretaría es la extensión 8000. Desde dentro, marcas 8000 y contestan.

Desde tu casa marcas 8000 y no contesta nadie. La extensión existe, y secretaría está esperando. Falta que alguien en la centralita conecte un número de la calle con ella.

## La pregunta

Pones en marcha una web en un contenedor. `docker logs` dice:

```text
Escuchando en 0.0.0.0, puerto 8000
```

Abres `http://localhost:8000` en tu navegador, y no hay nada. El programa funciona y el navegador también. ¿Qué falta?

## La idea

| Con el teléfono | En el ordenador |
|---|---|
| El instituto | El **contenedor**, que tiene su propia red |
| Una extensión | Un **puerto**: un número en el que un programa espera a que lo llamen |
| Conectar un número de la calle con una extensión | **Publicar** un puerto: `-p 8080:8000` |
| Un teléfono que solo acepta llamadas internas | Un programa que escucha en `127.0.0.1` |

`-p` se lee de fuera hacia dentro: **el de tu ordenador, dos puntos, el del contenedor**.

## Construcción

### 1 · El camino entero

Esta es la web. Contesta siempre lo mismo:

```{literalinclude} ../programas/10/web.py
:language: python
```

Para que una página se abra tienen que ir bien tres cosas: que alguien atienda en el puerto de tu ordenador, que ese puerto lleve al del contenedor, y que el programa acepte la llamada.

:::{tip} Predice
Elige una combinación y di si se abre. Hay dieciséis, y solo funcionan tres. Prueba al menos una de cada `-p`.
:::

```{anywidget} ../widgets/prueba.mjs
{"titulo":"¿Se abre la página?","etiqueta":"1 · Fuera y dentro","idea":"Las dieciséis combinaciones están ejecutadas. Todas piden la página en el puerto **8080**. Nora pregunta desde otro ordenador de la misma red, que ve al tuyo como 172.31.99.1.",
"archivo":"datos/parte3/puertos.json",
"ejes":[
{"nombre":"Al arrancar","opciones":{"nada":"Sin -p","bien":"`-p 8080:8000`","reves":"`-p 8000:8080`","solo":"`-p 127.0.0.1:8080:8000`"}},
{"nombre":"El programa escucha en","opciones":{"todos":"`0.0.0.0`","dentro":"`127.0.0.1`"}},
{"nombre":"Pregunta","opciones":{"tu":"Tú","nora":"Nora"}}],
"tramos":["Quien pregunta","Puerto 8080 de tu ordenador","Puerto 8000 del contenedor","El programa"],
"pregunta":"¿Se abre la página con esta combinación?","si":"Se abre","no":"No se abre",
"casos":[
["nada/*/*",1,"Nadie ha conectado el 8080 de tu ordenador con nada. El programa espera dentro, y desde fuera no hay manera de llegar."],
["bien/todos/tu",null,"El 8080 de tu ordenador lleva al 8000 del contenedor, y el programa contesta. En el navegador sería `localhost:8080`."],
["bien/todos/nora",null,"También se abre para Nora. **Publicar un puerto lo abre a toda la red**, no solo a ti."],
["bien/dentro/*",3,"El camino está bien hecho hasta el final. Pero el programa escucha en `127.0.0.1`, que quiere decir «solo llamadas de aquí dentro», y para él esta viene de fuera. Se arregla en el programa: que escuche en `0.0.0.0`."],
["reves/*/*",1,"Están al revés. Has abierto el 8000 de tu ordenador, y lleva al 8080 del contenedor, donde no hay nadie. En el 8080 de fuera sigue sin haber nada."],
["solo/todos/tu",null,"Para ti funciona igual que antes."],
["solo/todos/nora",1,"**Esto es lo que querías si la página es solo para ti.** Con `127.0.0.1:` delante, tu ordenador solo atiende ese puerto cuando la llamada sale de él mismo."],
["solo/dentro/tu",3,"Llegas al contenedor, pero el programa no acepta llamadas de fuera de él. Son dos `127.0.0.1` distintos: el de tu ordenador y el del contenedor."],
["solo/dentro/nora",1,"Nora no pasa ni de la primera puerta."]]}
```

Fíjate en que `127.0.0.1` sale dos veces y significa cosas distintas. En `-p` es tu ordenador. En el programa es el contenedor. Siempre quiere decir **«aquí»**, y «aquí» depende de quién lo diga.

Muchas herramientas de desarrollo escuchan en `127.0.0.1` si no les dices nada. Fuera de Docker es lo prudente. Dentro, es la causa más despistante de que una página no se abra.

### 2 · Leer el fallo

Cada corte da un mensaje distinto, y ayudan a saber dónde mirar:

| Lo que ves | Dónde se corta |
|---|---|
| `Couldn't connect to server`, `Connection refused` | Nadie atiende en el puerto de tu ordenador. Mira el `-p` |
| `Connection reset by peer` | El puerto está abierto, pero dentro no contesta nadie. Mira en qué puerto y en qué dirección escucha el programa |

Esto vale si preguntas desde tu ordenador. **Desde el de Nora, los dos fallos dicen `Connection refused`**, y no se distinguen. Por eso se empieza siempre probando en el tuyo.

### 3 · Dos a la vez

Dentro, dos contenedores pueden usar el mismo puerto: cada uno tiene su red. Fuera, no. Si pones dos en el 8080 de tu ordenador, el segundo no arranca:

```text
Bind for 0.0.0.0:8080 failed: port is already allocated
```

Si quien lo ocupa no es un contenedor, sino otro programa tuyo, el final cambia un poco: `address already in use`.

Se arregla cambiando el de fuera, que es el que está ocupado. El de dentro se queda como estaba:

```text
$ docker run -d --name web2 -p 8081:8000 medias-web
$ docker ps --format 'table {{.Names}}\t{{.Ports}}'
NAMES     PORTS
web2      0.0.0.0:8081->8000/tcp
web       0.0.0.0:8080->8000/tcp
```

Las dos páginas se abren, una en `localhost:8080` y la otra en `localhost:8081`.

### 4 · EXPOSE no abre nada

En la receta de esta web hay una línea que dice `EXPOSE 8000`. Parece que abra el puerto, y no lo hace: en las cuatro combinaciones sin `-p` estaba puesta, y no se abrió ninguna.

Es una nota para quien use la imagen: «mi programa escucha aquí». Por eso `docker ps` enseña `8000/tcp`, sin ninguna flecha. **Si no hay flecha, no hay camino.**

### 5 · A quién le abres

`-p 8080:8000` abre el puerto a cualquiera que pueda llegar a tu ordenador. En casa, a todos los que estén en la wifi. En la de una cafetería, también.

Mientras desarrollas, acostúmbrate a escribir la dirección:

```text
docker run -d -p 127.0.0.1:8080:8000 medias-web
```

:::{warning} En un servidor, el cortafuegos puede no enterarse
En muchos servidores Linux se usa `ufw` para cerrar puertos. Los que publica Docker se lo saltan: su tráfico se desvía antes de llegar a esas reglas. Puedes tener el 5432 «cerrado» en `ufw` y la base de datos abierta a todo internet.

Está avisado en [la documentación de Docker](https://docs.docker.com/engine/network/packet-filtering-firewalls/). Lo más seguro es no publicar lo que no haga falta, y poner `127.0.0.1:` delante en lo demás.
:::

### 6 · Probarlo en tu ordenador

Los programas están en [la carpeta `programas/10`](https://github.com/achanesespigares/docker-acinstitut/tree/main/programas/10) del libro.

| Qué quieres | Orden |
|---|---|
| Construir la imagen | `docker build -t medias-web .` |
| Arrancarla, solo para ti | `docker run -d --name web -p 127.0.0.1:8080:8000 medias-web` |
| Abrirla | `http://localhost:8080`, en el navegador |
| Ver qué puertos tiene | `docker port web` |
| Saber qué dice el programa | `docker logs web` |
| Que escuche solo dentro | `docker run -d -p 8080:8000 medias-web python web.py 127.0.0.1` |

::::{div}
:class: afondo
### 7 · Quién hace el cambio

El contenedor tiene su propia dirección. Aquí era `172.17.0.2`. Al publicar el puerto, Docker escribe una regla en la red de tu ordenador. En Linux se puede leer:

```text
-A DOCKER ! -i docker0 -p tcp -m tcp --dport 8080 -j DNAT --to-destination 172.17.0.2:8000
```

De derecha a izquierda: lo que venga al puerto 8080, mándalo a `172.17.0.2`, puerto 8000. *DNAT* quiere decir cambiar la dirección de destino. El router de tu casa hace lo mismo cuando «abres un puerto».

Por eso en Linux puedes ir directamente a `http://172.17.0.2:8000` sin publicar nada. No te acostumbres. Esa dirección cambia, y en un Mac o en Windows no se puede llegar a ella.
::::

## Conexiones

- Publicar puertos es una función: a cada pareja de dirección y puerto de fuera le corresponde un solo sitio de dentro. `port is already allocated` es lo que pasa cuando intentas darle dos imágenes al mismo elemento. Al revés no hay problema: dos puertos de fuera pueden llevar al mismo sitio.
- Un puerto abierto es una puerta, y conviene saber cuáles tienes.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"ciberseguridad","ruta":"/capitulos/puertas","texto":"Qué puertas tiene abiertas tu ordenador, y quién escucha detrás."},
{"libro":"ciberseguridad","ruta":"/capitulos/abrir","texto":"Por cuántas manos pasa una página antes de llegar a ti."}
]}
```

## La grieta

La web ya se abre. Ahora quieres que saque las notas de la base de datos, que está en otro contenedor.

En tu ordenador, la web la buscaba en `localhost`. La metes en su contenedor sin cambiar nada. Y dice que en `localhost` no hay ninguna base de datos.

## Ejercicios

1. **Lee la orden.** En `docker run -d -p 3000:80 nginx`, ¿en qué puerto escucha nginx? ¿Qué escribes en el navegador? ¿Quién más puede abrirla?

2. **Dos webs.** Tienes dos páginas distintas, y las dos escuchan en el 80 dentro de su contenedor. Escribe las opciones `-p` para verlas a la vez, y solo desde tu ordenador.

3. **¿Dónde se corta?** Has arrancado con `-p 8080:5000`. En `docker logs` dice `Running on http://127.0.0.1:5000`. En el navegador, `Connection reset`. ¿Qué cambias?

4. **Ocupado.** Al arrancar te sale `port is already allocated`. Da dos maneras de seguir. ¿Con qué orden averiguas quién lo tiene?

5. **La flecha.** `docker ps` enseña `5432/tcp` en la columna de puertos. Un compañero dice que la base de datos está abierta a internet. ¿Tiene razón?

6. **¿Verdadero o falso?**
   - a) `EXPOSE 80` hace que la página se abra en el puerto 80 de tu ordenador.
   - b) Con `-p 127.0.0.1:8080:80`, otra persona de tu wifi no puede entrar.
   - c) Dos contenedores no pueden escuchar los dos en el 8000.
   - d) Si `docker logs` dice que el programa está escuchando, la página se tiene que abrir.

::::{div}
:class: afondo
7. **Sin `-p`.** En un Linux, alguien abre `http://172.17.0.2:8000`, la página se ve y decide que `-p` no hace falta. Da dos razones para no trabajar así.

8. **Cuenta puertos.** Un puerto se escribe con 16 bits. ¿Cuántos hay? Los menores que 1024 suelen necesitar permisos de administrador. Si cada alumno de una clase de 30 necesita tres puertos en el mismo servidor, propón una regla que le diga a cada uno los suyos a partir de su número de lista, sin que se repita ninguno.
::::

## Solucionario

1. En el 80. En el navegador, `localhost:3000`. Y puede abrirla cualquiera que llegue a tu ordenador por la red, porque no hay ninguna dirección delante.

2. Por ejemplo, `-p 127.0.0.1:8080:80` para una y `-p 127.0.0.1:8081:80` para la otra. Lo que no se puede repetir es el de fuera.

3. El programa: tiene que escuchar en `0.0.0.0`, no en `127.0.0.1`. El `-p` está bien, y por eso el mensaje es `reset` y no `refused`.

4. Usar otro puerto de fuera, o parar el contenedor que lo ocupa. Con `docker ps` ves cuál es. Si no sale ninguno, lo tiene un programa de tu ordenador.

5. No. No hay flecha: `5432/tcp` solo dice dónde escucha dentro. Abierta sería `0.0.0.0:5432->5432/tcp`.

6. a) **Falso.** Es una nota. Hace falta `-p`. b) **Verdadero.** c) **Falso.** Cada uno tiene su red. Lo que no pueden es compartir el de fuera. d) **Falso.** Puede faltar el `-p`, o puede estar escuchando solo dentro.

::::{div}
:class: afondo
7. La dirección puede cambiar cada vez que se crea el contenedor. Y solo funciona en ese Linux: ni en un Mac, ni en Windows, ni para otra persona de la red.

8. $2^{16} = 65\,536$, del 0 al 65 535. Una regla: al alumno $n$, con $n$ de 1 a 30, le tocan $8000 + 3n$, $8001 + 3n$ y $8002 + 3n$. No se repite ninguno, porque al dividir entre 3 lo que pasa de 8000, el cociente dice el alumno y el resto, cuál de sus tres puertos es. Van del 8003 al 8092.
::::
