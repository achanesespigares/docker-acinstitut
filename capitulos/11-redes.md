---
title: "Hablar entre contenedores"
subtitle: ¿Cómo encuentra la web a la base de datos?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Buscas las tijeras y tu madre te dice que están «en la cocina». Vas y las encuentras.

Nora te llama desde su casa y te pregunta por las suyas. «En la cocina», le dices. Va a **su** cocina, y no están.

«La cocina» no es un sitio. Es una palabra que cada uno entiende desde su casa.

## La pregunta

Tienes una base de datos en un contenedor y una web en otro. La web la busca en `localhost`, como hacía en tu ordenador, y no la encuentra.

Las dos están en marcha, en el mismo ordenador. ¿Con qué nombre tiene que buscarla?

## La idea

| En casa | En Docker |
|---|---|
| «Aquí» | `localhost`. Dentro de un contenedor, es **ese contenedor** |
| El grupo de mensajes de la clase | Una **red**: quien está dentro encuentra a los demás |
| El nombre de cada uno en el grupo | El **nombre del contenedor** |
| La agenda del grupo | Un servidor de nombres, *DNS*, que Docker pone en cada red que creas |

**En una red creada por ti, cada contenedor se llama como su nombre.**

## Construcción

### 1 · Con qué nombre

En la base de datos hay cuatro notas. Desde otro contenedor le preguntamos la media, con `psql`, que es el programa de Postgres para hacer preguntas. La opción `-h` dice a quién se la hace.

Probamos tres maneras de colocarlos y tres maneras de llamarla:

:::{tip} Predice
De las nueve combinaciones, contestan tres. ¿Cuáles?
:::

```{anywidget} ../widgets/prueba.mjs
{"titulo":"¿Contesta la base de datos?","etiqueta":"1 · Nombres y redes","idea":"El contenedor de la base de datos se llama `db`. Elige dónde está cada uno y con qué nombre la busca el otro.",
"archivo":"datos/parte3/redes.json",
"ejes":[
{"nombre":"Las redes","opciones":{"defecto":"Sin decir nada","misma":"Los dos en academia","distinta":"Cada uno en una"}},
{"nombre":"La busca en","opciones":{"aqui":"`localhost`","nombre":"`db`","numero":"su dirección IP"}}],
"tramos":["El programa","A quién llama","La red","La base de datos"],
"pregunta":"¿Contestará la base de datos?","si":"Contesta","no":"No contesta",
"casos":[
["*/aqui",1,"`localhost` es él mismo. En su contenedor no hay ninguna base de datos, y se queda en casa buscándola. **Da igual en qué red esté.**"],
["defecto/nombre",1,"Si no dices nada, Docker los pone juntos en una red de siempre, que se llama `bridge`. Se pueden ver, pero en esa red no hay agenda: nadie sabe quién es `db`."],
["defecto/numero",null,"Se ven, así que con el número contesta. El problema es que ese número lo reparte Docker al arrancar, y mañana puede ser otro."],
["misma/nombre",null,"**Esta es la buena.** Los dos están en una red creada por ti, y en ella `db` es el contenedor que se llama `db`."],
["misma/numero",null,"Contesta también, pero no lo uses: el número cambia y el nombre no."],
["distinta/nombre",1,"En su red no hay nadie que se llame `db`. La agenda es de cada red."],
["distinta/numero",2,"Sabe el número, pero no hay camino de una red a la otra. Espera y se cansa: `timeout expired`."]]}
```

Tres mensajes, tres problemas distintos:

| El final del mensaje | Qué quiere decir |
|---|---|
| `could not translate host name "db"` | No sé quién es. No estáis en la misma red, o esa red no tiene agenda |
| `Connection refused` | Sé dónde es, y ahí no hay nadie escuchando |
| `timeout expired` | He llamado y no me ha contestado ni que no |

### 2 · Tres órdenes

Se crea la red una vez, y se arranca cada contenedor dentro de ella:

```text
docker network create academia
docker run -d --name db  --network academia -e POSTGRES_PASSWORD=… postgres:19-alpine
docker run -d --name web --network academia -p 127.0.0.1:8080:8000 medias-web
```

Y en el programa de la web, donde ponía `localhost`, pones `db`.

Todavía mejor es que el programa lo lea de un ajuste. Así el mismo código vale en tu ordenador, con `localhost`, y en el contenedor, con `db`. Es el tema del capítulo siguiente.

### 3 · El nombre aguanta

¿Por qué no usar el número, si funciona? Hemos borrado la base de datos y la hemos creado otra vez, con otro contenedor de por medio:

| | Dirección | Preguntando a `db` |
|---|---|---|
| La primera | `172.18.0.2` | Contesta |
| La segunda | `172.18.0.3` | Contesta |

El número ha cambiado. Quien preguntaba por el nombre no se ha dado ni cuenta.

### 4 · No la publiques

En las tres órdenes de antes hay un solo `-p`, el de la web. A la base de datos no le hace falta: **entre contenedores de la misma red, todos los puertos están abiertos.**

Desde tu ordenador, en cambio, el 5432 está cerrado:

```text
$ curl http://localhost:5432
curl: (7) Failed to connect to localhost port 5432 after 0 ms: Couldn't connect to server
```

Es justo lo que quieres. Si no se puede llegar a ella, nadie puede probar contraseñas.

:::{tip} Predice
¿Cuáles necesitan `-p`?
:::

```{anywidget} ../widgets/clasifica.mjs
{"titulo":"¿Hace falta publicarlo?","etiqueta":"2 · Con -p o sin -p","idea":"La pregunta es quién va a llamar: alguien de dentro de la red, o alguien de fuera.",
"sitios":["Con -p","Sin -p"],
"cosas":[
{"que":"La web que abres en el navegador","va":0,"porque":"Tu navegador está fuera de la red de Docker."},
{"que":"La base de datos que usa la web","va":1,"porque":"La web está en su misma red y la llama por su nombre."},
{"que":"Un programa que cada noche hace una copia de la base de datos","va":1,"porque":"Es él quien llama. A él no lo llama nadie."},
{"que":"La base de datos, si quieres abrirla con un programa de tu ordenador","va":0,"porque":"Ese programa está fuera. Que sea con `127.0.0.1:5432:5432`, para que solo entres tú."}]}
```

### 5 · Probarlo en tu ordenador

| Qué quieres | Orden |
|---|---|
| Crear una red | `docker network create academia` |
| Arrancar la base de datos en ella | `docker run -d --name db --network academia -e POSTGRES_PASSWORD=prueba postgres:19-alpine` |
| Preguntarle desde otro contenedor | `docker run --rm -it --network academia postgres:19-alpine psql -h db -U postgres` |
| Ver quién hay en la red | `docker network inspect academia` |
| Meter en ella uno que ya está en marcha | `docker network connect academia web` |
| Borrarla, cuando esté vacía | `docker network rm academia` |

`psql` te pedirá la contraseña, que aquí es `prueba`. Escribe `\q` para salir.

::::{div}
:class: afondo
### 6 · Quién contesta por los nombres

Dentro de un contenedor de tu red, la agenda está siempre en la misma dirección:

```text
$ cat /etc/resolv.conf
nameserver 127.0.0.11
```

`127.0.0.11` es de Docker. Cuando el programa pregunta por `db`, le contesta él. Si le preguntan por `github.com`, pasa la pregunta a internet.

Un nombre puede ser de varios. Arrancamos dos contenedores con `--network-alias web` y preguntamos por `web`:

```text
Name:   web
Address: 172.18.0.2
Name:   web
Address: 172.18.0.4
```

Salen los dos. Quien llama elige uno, y así se reparte el trabajo entre copias. Kubernetes hace esto mismo mucho mejor, y lo verás en la parte V.

### 7 · Al revés: del contenedor a tu ordenador

A veces lo que está en un contenedor es la web, y la base de datos la tienes en tu ordenador, sin Docker. `localhost` tampoco sirve, y tu ordenador no está en la red.

En Docker Desktop hay un nombre para él: `host.docker.internal`. En un Linux no viene puesto, y hay que pedirlo:

```text
docker run --rm --add-host=host.docker.internal:host-gateway …
```

Lo hemos probado en un Linux. Sin esa opción, `bad address 'host.docker.internal:8090'`. Con ella, contesta.
::::

## Conexiones

- Dibuja un punto por contenedor y une los que comparten alguna red. Es un grafo. «Poder hablar» es una relación reflexiva y simétrica, y **no es transitiva**: la web habla con la base de datos, el proxy habla con la web, y el proxy no llega a la base de datos. Eso, que en álgebra es un defecto, aquí es la gracia.
- El DNS de internet hace lo mismo a lo grande: tú recuerdas un nombre, y alguien se ocupa del número.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"sql","ruta":"/","texto":"Qué preguntarle a la base de datos, una vez que contesta."},
{"libro":"ciberseguridad","ruta":"/capitulos/abrir","texto":"El mismo viaje, por internet: del nombre al número."}
]}
```

## La grieta

La web encuentra a la base de datos, y la base de datos le pide la contraseña. La has escrito en la orden, detrás de `-e`.

Luego subes una captura de tu terminal para pedir ayuda. Ahí está, en la tercera línea.

## Ejercicios

1. **¿Quién es `localhost`?** Di a qué se refiere en cada caso:
   - a) Lo escribes en tu navegador.
   - b) Lo escribe un programa que está dentro del contenedor `web`.
   - c) Lo usa `psql` al ejecutar `docker exec db psql -h localhost -U postgres`.

2. **Traduce el fallo.** La web dice `could not translate host name "basedatos" to address`. En `docker ps`, el contenedor se llama `db`. Da dos maneras de arreglarlo.

3. **Tres piezas.** Una página usa un proxy, una web y una base de datos. El proxy solo tiene que hablar con la web, y la web con la base de datos. Dibuja dos redes, y di en cuál o en cuáles va cada uno. ¿Quién necesita `-p`?

4. **Escribe las órdenes.** Arranca un Postgres llamado `notas` en una red llamada `clase`. Desde otro contenedor de la misma red, pídele la hora con `select now()`.

5. **«En mi ordenador iba».** Un compañero mete su programa en un contenedor y deja de encontrar la base de datos, que sigue instalada en su Mac, sin Docker. ¿Qué tiene que poner en vez de `localhost`?

6. **¿Verdadero o falso?**
   - a) Dos contenedores del mismo ordenador siempre se encuentran por su nombre.
   - b) Para que la web hable con la base de datos hay que publicar el 5432.
   - c) Un contenedor puede estar en dos redes a la vez.
   - d) Si cambia la dirección IP de `db`, hay que cambiar el programa.

::::{div}
:class: afondo
7. **¿Cuántas redes?** Tienes $n$ contenedores y quieres que cada pareja pueda hablar, sin que haya nunca tres en la misma red. ¿Cuántas redes hacen falta? ¿Cuántas son para 6? ¿Qué harías tú?

8. **Uno que cae.** Dos contenedores comparten el alias `web`. Uno se para. ¿Qué crees que contestará la agenda al preguntar por `web`? ¿Y qué puede pasarle a un programa que se guardó la respuesta de antes?
::::

## Solucionario

1. a) Tu ordenador. b) El contenedor `web`. c) El contenedor `db`, porque `docker exec` ejecuta la orden dentro de él. Ahí sí hay una base de datos, y contesta.

2. Cambiar el nombre en el programa y poner `db`. O llamar `basedatos` al contenedor, con `--name basedatos` o con `--network-alias basedatos`. Y comprobar que los dos están en la misma red, creada por ti.

3. Una red `fuera`, con el proxy y la web, y otra `dentro`, con la web y la base de datos. La web está en las dos. Solo necesita `-p` el proxy, que es a quien llama el navegador.

4. Una manera:

   ```text
   docker network create clase
   docker run -d --name notas --network clase -e POSTGRES_PASSWORD=prueba postgres:19-alpine
   docker run --rm --network clase -e PGPASSWORD=prueba postgres:19-alpine psql -h notas -U postgres -c 'select now()'
   ```

5. `host.docker.internal`, que en Docker Desktop es el nombre de su propio ordenador.

6. a) **Falso.** Tienen que compartir una red creada por ti. En la de siempre no hay nombres. b) **Falso.** Dentro de la red ya está abierto. c) **Verdadero.** Es lo que hace la web en el ejercicio 3. d) **Falso.** Si usa el nombre, no.

::::{div}
:class: afondo
7. Una por pareja: $\binom{n}{2} = \dfrac{n(n-1)}{2}$. Para 6 son 15. No merece la pena: si todos tienen que hablar con todos, se ponen en una sola red. Varias redes sirven cuando hay alguien que **no** debe hablar con alguien.

8. Al pararse, deja la red, y la agenda contesta solo con el que queda. El programa que se guardó la dirección de antes seguirá llamando a uno que ya no está, hasta que vuelva a preguntar. Por eso no conviene guardar las respuestas mucho tiempo.
::::
