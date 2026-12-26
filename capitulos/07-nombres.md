---
title: "Nombres, versiones y registros"
subtitle: ¿Qué versión es «latest»?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Tienes los apuntes en una libreta con una pegatina: «LOS BUENOS». Nora los fotocopia en diciembre, con pegatina y todo.

En enero los pasas a limpio en otra libreta. Despegas la pegatina de la vieja y la pones en la nueva.

En febrero le preguntas a Nora si tiene los buenos. Mira la portada y contesta que sí.

## La pregunta

Tienes una imagen que calcula una media. A ti te da 7,5. A Nora le da 7.

Las dos se llaman igual: `academia`. Nadie miente. ¿Cómo sabéis cuál es la buena?

## La idea

| Con los apuntes | En Docker |
|---|---|
| La pegatina | La **etiqueta**, *tag*: un nombre que se puede despegar y poner en otra imagen |
| La libreta | La **imagen** |
| Lo que hay escrito dentro | La **huella**, *digest*: un número que sale del contenido. Si cambia algo, cambia |
| El armario del que todos cogen | El **registro**: un sitio de internet donde se guardan imágenes |

**La etiqueta dice cómo se llama hoy. La huella dice cuál es.**

## Construcción

### 1 · La misma pegatina

Este es el programa. Tiene un fallo: en Python, `//` divide y tira los decimales.

```{literalinclude} ../programas/07/media.py
:language: python
```

Lo metes en una imagen, la subes y Nora se la baja. Después corriges el fallo y vuelves a subirla.

:::{tip} Predice
Activa «Predicción». Hay tres momentos en los que Nora ejecuta la imagen. ¿Qué media le sale en cada uno?
:::

```{anywidget} ../widgets/pegatinas.mjs
{"titulo":"¿Cuál tiene Nora?","etiqueta":"1 · La etiqueta se mueve","idea":"Cada caja de color es una imagen, con el principio de su huella. Las pegatinas blancas son las etiquetas. Con un borde oscuro, la que se acaba de poner.",
"sale":{"A":"Le sale 7","B":"Le sale 7.5"},
"preguntas":{"3":{"p":"Nora ejecuta la imagen por primera vez. ¿Qué media le sale?","o":{"a":"7","b":"7.5"},"bien":["a"]},
"6":{"p":"La buena ya está en el registro. Nora repite la misma orden. ¿Qué le sale?","o":{"a":"7","b":"7.5"},"bien":["a"]},
"8":{"p":"Nora repite la orden una vez más. ¿Y ahora?","o":{"a":"7","b":"7.5"},"bien":["b"]}},
"notas":[
"Dos ordenadores, el tuyo y el de Nora, y un registro del que se pueden bajar imágenes. Todo vacío.",
"Construyes la imagen con el programa del fallo. Docker le pone una pegatina que no has pedido: `latest`.",
"La subes con `docker push`. La huella que contesta es la misma que tienes tú.",
"Nora no tiene la imagen, así que se baja sola. Le sale 7, como a ti.",
"Corriges el fallo y construyes otra vez. Es otra imagen, con otra huella, y **la pegatina ha pasado a la nueva**.",
"La subes. En el registro, `latest` ya es la buena. A Nora no la ha avisado nadie.",
"**Le sigue saliendo 7.** `docker run` ha mirado si ya tiene una `academia:latest`. La tiene, y no pregunta más.",
"`docker pull` sí va a mirar al registro. Baja la nueva y le pone la pegatina. La vieja sigue ahí, sin nombre.",
"Ahora sí, 7.5. La orden es, letra por letra, la misma de antes.",
"`docker tag` pone una segunda pegatina en la misma imagen. No copia nada: la huella no cambia.",
"Y la subes también con ese nombre, `1.1`, que te comprometes a no mover."]}
```

Nora ha escrito tres veces la misma orden, y no siempre ha ejecutado lo mismo. En ningún momento ha salido un aviso.

:::{note} Cómo está hecho
El ordenador de Nora es aquí un segundo Docker, con su propio almacén, y el registro lo hemos puesto nosotros en `localhost:5000`. Con Docker Hub cambia el nombre de la imagen, que sería `tu-usuario/academia`. Lo demás es igual.
:::

### 2 · Qué quiere decir «latest»

*Latest* significa «la última». Pero Docker no mira cuál es la última. **`latest` es la etiqueta que pone cuando tú no pones ninguna**, y nada más.

Casi siempre apunta a algo reciente, y ese es el otro problema. Esto es lo que daban dos nombres muy parecidos el 26 de diciembre de 2026:

| En la receta | Lo que traía |
|---|---|
| `FROM python:slim` | Python 3.15.3 |
| `FROM python:3.14-slim` | Python 3.14.11 |

La primera línea, escrita unos meses antes, traía la 3.14. La receta no ha cambiado. El programa que sale de ella, sí.

:::{tip} Predice
Cuatro maneras de pedir Python. ¿Cuáles pueden traerte mañana otra cosa?
:::

```{anywidget} ../widgets/clasifica.mjs
{"titulo":"¿Será la misma mañana?","etiqueta":"2 · Nombres que se mueven","idea":"Piensa si alguien podría despegar esa pegatina y ponerla en otra imagen.",
"sitios":["Puede cambiar","Siempre la misma"],
"cosas":[
{"que":"`python`","va":0,"porque":"Es `python:latest`. Cambia cada vez que sale un Python nuevo, también los grandes."},
{"que":"`python:3.14`","va":0,"porque":"Se queda en la 3.14, pero cambia con cada arreglo: 3.14.10, 3.14.11…"},
{"que":"`python:3.14.11`","va":0,"porque":"El Python será siempre ese. El Linux que lleva debajo, no: la imagen se vuelve a hacer cuando hay que corregirle un fallo, y conserva el nombre."},
{"que":"`python@sha256:bc8edbf3f626…`","va":1,"porque":"Esto es la huella. Si cambia un solo byte, ya es otra. Es la única que no se mueve."}]}
```

Entonces, ¿qué escribes? Depende de lo que quieras:

| Para qué | Qué escribes |
|---|---|
| Probar algo cinco minutos | `python` |
| Un programa que vas a usar | `python:3.14-slim`. Recibe los arreglos y no cambia de Python |
| Algo que debe dar lo mismo dentro de diez años | La huella |

### 3 · De dónde viene

Cuando escribes `python`, Docker rellena lo que falta. El nombre entero es este:

```text
docker.io/library/python:latest
```

| La parte | Qué es |
|---|---|
| `docker.io` | El **registro**. Este es Docker Hub, el que usa si no dices otro |
| `library` | De quién es. Aquí están las imágenes oficiales |
| `python` | El nombre |
| `latest` | La etiqueta |

GitHub tiene otro registro, `ghcr.io`, y puedes montar uno tuyo, como el de este capítulo.

En Docker Hub, una imagen tuya se llama `tu-usuario/academia`. Subirla son tres órdenes:

```text
docker login
docker tag academia tu-usuario/academia:1.0
docker push tu-usuario/academia:1.0
```

:::{warning} Antes de subirla
Si es pública, la puede descargar cualquiera, con todo lo que copió `COPY . .`. Si el repositorio no existe, Docker Hub lo crea solo, con la privacidad que tengas puesta en *Settings → Default privacy*. Míralo antes. El plan gratuito permite uno privado (diciembre de 2026).
:::

:::{note} En un aula, todos sois el mismo
Docker Hub deja descargar **100 imágenes cada 6 horas** a quien no ha entrado con una cuenta, y las cuenta por conexión a internet. En una clase, todos los ordenadores suelen salir por la misma. Con 30 alumnos y cuatro imágenes cada uno, no llega.

Con una cuenta gratuita son 200 para cada persona. Son datos de diciembre de 2026: el límite de hoy está en [su página](https://docs.docker.com/docker-hub/usage/).
:::

### 4 · Probarlo en tu ordenador

| Qué quieres | Orden |
|---|---|
| Ver tus imágenes, con su etiqueta | `docker images` |
| Ver también las huellas | `docker images --digests` |
| Poner otra etiqueta | `docker tag academia academia:1.0` |
| Traer lo que haya ahora en el registro | `docker pull python:3.14-slim` |
| Mirar siempre antes de arrancar | `docker run --pull always --rm python:3.14-slim python --version` |
| Saber la huella de una sin bajarla | `docker buildx imagetools inspect python:3.14-slim` |

Prueba esto: `docker tag alpine python-falso`, y después `docker run --rm python-falso python --version`. Docker acepta el nombre sin protestar, y dentro no hay ningún Python. Un nombre no promete nada sobre lo que hay dentro.

::::{div}
:class: afondo
### 5 · Un nombre, ocho imágenes

Un programa compilado está hecho para una clase de procesador. Los Mac con chip M y las Raspberry Pi usan una, `arm64`. Casi todos los PC y muchos servidores, otra: `amd64`.

Por eso `python:3.14-slim` no es una imagen. Son ocho, una para cada procesador, y Docker baja la tuya sin decir nada. Si le pides otra en un Linux corriente, pasa esto:

```text
$ uname -m
x86_64
$ docker run --rm --platform linux/arm64 alpine uname -m
exec /bin/uname: exec format error
```

`exec format error` quiere decir «esto no es para mi procesador».

Le pasa a mucha gente con un Mac. Construyes la imagen en tu ordenador, y sale solo para `arm64`. Hemos hecho la prueba con un servidor `amd64`:

| Cómo llega la imagen | Qué contesta el servidor |
|---|---|
| Por un registro | `no matching manifest for linux/amd64` |
| En un archivo, con `docker save` y `docker load` | `exec format error` |

El primer mensaje dice que en el registro no hay ninguna para él. El segundo, que la tiene y no puede ejecutarla. Los dos se evitan construyendo para ambos:

```text
docker buildx build --platform linux/amd64,linux/arm64 -t tu-usuario/academia:1.0 --push .
```

Docker Desktop lleva un traductor que imita el otro procesador. Con él funciona, pero mucho más despacio.

### 6 · La huella, dentro de la receta

Se pueden escribir las dos cosas a la vez. El nombre es para quien lee, y la huella es la que manda:

```dockerfile
FROM python:3.14-slim@sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0
```

Con eso, tu receta parte siempre de la misma imagen. Tiene un precio: **los arreglos de seguridad tampoco llegan solos**. Tienes que cambiar la huella tú, o dejar que te lo proponga un robot. En GitHub lo hace Dependabot, con un *pull request* cada vez que hay una nueva.
::::

## Conexiones

- En Git hay la misma pareja. Una rama es un nombre que se mueve, y un commit se reconoce por su huella. `latest` se parece más a `main` que a una versión.
- En matemáticas, la etiqueta es una función del tiempo: el mismo nombre da una imagen en diciembre y otra en enero. La huella es una función del contenido, y ahí el tiempo no entra.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"git","ruta":"/capitulos/rama","texto":"Una rama es un nombre que se mueve: la misma idea, con commits."},
{"libro":"git","ruta":"/capitulos/versiones","texto":"Qué promete un número como 1.1, y qué no."},
{"libro":"ciberseguridad","ruta":"/capitulos/piezas","texto":"Usar piezas de otros, y saber de quién son."}
]}
```

## La grieta

Subes al registro la imagen de las medias por grupo. Nora la descarga y te escribe: «¿336 MB para hacer cuatro cuentas?».

Tu programa y sus datos ocupan unos pocos kB. ¿Qué es todo lo demás? ¿Hace falta?

## Ejercicios

1. **¿Quién tiene cuál?** Subes `tienda` con un fallo. Nora la ejecuta. Lo arreglas y la subes otra vez con el mismo nombre. Marc, que no la había usado nunca, la ejecuta. Después la vuelve a ejecutar Nora. ¿Cuál ha usado cada uno?

2. **Lee el nombre.** Di el registro, de quién es, el nombre y la etiqueta de `ghcr.io/instituto/notas:2.3`. Después escribe entero el de `alpine`.

3. **¿Qué pondrías?** Elige entre `python`, `python:3.14-slim` y la huella:
   - a) Quieres saber si una función existe en el último Python.
   - b) La web de la academia, que tiene que funcionar todo el curso.
   - c) Los cálculos de un artículo científico que otros tendrán que repetir.

4. **La clase.** Son 28 alumnos en la misma red, sin cuenta, y cada uno necesita cinco imágenes. ¿Cuántas descargas son? ¿Cuántas caben en las primeras seis horas? Da dos maneras de que nadie se quede sin la suya.

5. **«La mía es la última».** Nora dice que tiene `academia:latest`, y que por tanto tiene la buena. ¿Qué le pides que te enseñe para salir de dudas?

6. **¿Verdadero o falso?**
   - a) `latest` es siempre la versión más nueva.
   - b) Una imagen con dos etiquetas ocupa el doble.
   - c) Si dos imágenes tienen la misma huella, son la misma.
   - d) `docker run` comprueba cada vez si hay una más nueva.

::::{div}
:class: afondo
7. **En el mío va.** Construyes una imagen en tu Mac con chip M y funciona. La subes, un servidor intenta descargarla y contesta `no matching manifest for linux/amd64`. ¿Qué ha pasado? ¿Cómo lo arreglas?

8. **¿Y si coinciden?** Una huella tiene 256 bits. Si se repartieran al azar, la probabilidad de que entre $n$ imágenes distintas haya dos con la misma es, más o menos, $\dfrac{n^2}{2^{257}}$. Calcúlala para mil millones de imágenes. ¿Te preocupa?
::::

## Solucionario

1. Nora, la del fallo las dos veces: ya la tenía, y `docker run` no va a buscar otra. Marc, la arreglada, porque la ha bajado después. El que llega más tarde tiene la buena.

2. Registro, `ghcr.io`. De quién es, `instituto`. Nombre, `notas`. Etiqueta, `2.3`. El de `alpine` entero es `docker.io/library/alpine:latest`.

3. a) `python`: justo quieres el último. b) `python:3.14-slim`: recibe los arreglos sin cambiar de Python a mitad de curso. c) La huella.

4. Son 28 · 5 = **140** descargas, y caben **100**. Las otras 40 tendrán que esperar. Se puede pedir a cada alumno que entre con una cuenta gratuita, y entonces cada uno tiene su propio límite. O descargar las cinco una sola vez y repartirlas dentro de la clase, con un registro propio o en una memoria USB con `docker save` y `docker load`.

5. La huella, con `docker images --digests`. Si es igual que la del registro, tiene la buena. Si no, le falta un `docker pull`. El nombre no sirve para distinguirlas, porque es el mismo.

6. a) **Falso.** Es la etiqueta que se pone cuando no pones ninguna. b) **Falso.** Son dos nombres para lo mismo. c) **Verdadero.** Sale del contenido. d) **Falso.** Si ya tiene una con ese nombre, usa esa.

::::{div}
:class: afondo
7. La imagen está hecha para `arm64`, que es tu procesador, y el servidor es `amd64`. Se arregla construyéndola para los dos, con `docker buildx build --platform linux/amd64,linux/arm64`, y subiéndola otra vez.

8. $n = 10^9$, así que $n^2 = 10^{18}$. Y $2^{257} \approx 2{,}3 \cdot 10^{77}$. Sale $4 \cdot 10^{-60}$: un cero, una coma y cincuenta y nueve ceros antes del 4. No, no preocupa. Por eso se puede usar la huella como si fuera la imagen.
::::
