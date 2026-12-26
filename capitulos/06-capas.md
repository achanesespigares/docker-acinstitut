---
title: "Las capas"
subtitle: ¿Por qué tarda, si solo cambié una palabra?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Dibujas un paisaje en láminas transparentes, una encima de otra. En la primera, las montañas. En la segunda, el río. En la tercera, una casa.

Cada lámina se dibuja mirando las que tiene debajo. Y cuando la tinta se seca, esa lámina ya no se toca.

Un día quieres mover el río. Las montañas te sirven tal cual. La lámina del río la dibujas de nuevo. ¿Y la casa? También: estaba dibujada a la orilla del río de antes.

## La pregunta

Tienes un programa que calcula la media de cada grupo, y una receta para meterlo en una imagen. La construyes y tarda casi veinte segundos.

Ves una errata en el título, cambias **una palabra** y construyes otra vez. Otra vez casi veinte segundos.

¿Qué ha estado haciendo Docker todo ese rato?

## La idea

| El dibujo | En Docker |
|---|---|
| Las instrucciones para dibujarlo | El **`Dockerfile`**, la receta del capítulo anterior |
| Una lámina | Una **capa**: lo que ha añadido o cambiado una línea de la receta |
| Las láminas, una encima de otra | La **imagen** |
| Una lámina seca no se toca | Una capa no cambia nunca. Si hace falta otra, se hace nueva |
| Las que aún te sirven | La **caché**: las capas guardadas, que se usan otra vez sin volver a hacerlas |

La regla cabe en una frase: **cuando cambia una línea, se rehace esa y todas las que van detrás.**

## Construcción

### 1 · Cada línea, una capa

Esta es la receta. Tiene seis líneas:

```{literalinclude} ../programas/06/receta-2/Dockerfile
:language: dockerfile
```

:::{tip} Predice
Una de esas líneas pesa más que todo lo demás junto. ¿Cuál dirías?
:::

```{anywidget} ../widgets/pila.mjs
{"modo":"crece","titulo":"La imagen, línea a línea","etiqueta":"1 · Capas","idea":"Cada paso ejecuta una línea de la receta. Los pesos son los que da `docker history`. Las capas grandes se dibujan más altas, aunque no en proporción.",
"notas":[
"La primera línea trae una imagen ya hecha: un Linux pequeño con Python. Es la base, y no la construyes tú.",
"`WORKDIR` crea la carpeta `/app` y se queda en ella. Es una capa casi vacía.",
"Se copia la lista de librerías. Una línea de texto.",
"Aquí está la pesada: pandas y lo que pandas necesita. **Pesa más que Python y Linux juntos.**",
"Ahora entra tu programa, con sus datos. Al lado de lo demás, no pesa nada.",
"`CMD` no añade archivos. Solo apunta qué se ejecuta al arrancar, y por eso va a trazos."]}
```

Tu programa son unos pocos kB encima de 336 MB. Casi todo lo que hay en una imagen lo ha hecho otra gente.

### 2 · Cambias una palabra

La receta lenta no era esa. Era esta otra, más corta. Parece igual de buena.

:::{tip} Predice
Cambias una palabra en `notas.py`. ¿Qué líneas se rehacen? Tócalas y pulsa «Construir».
:::

```{anywidget} ../widgets/rehace.mjs
{"titulo":"¿Qué se rehace?","etiqueta":"2 · La caché","idea":"Hemos construido la imagen con cada uno de estos cambios. Los tiempos son los de nuestra máquina: en la tuya serán otros.",
"recetas":["receta-1"],"cambios":["programa","nada","tocar"],
"notas":{
"programa":"`COPY . .` copia toda la carpeta, y en la carpeta algo ha cambiado: se rehace. Y detrás va `pip install`, así que también. **Por una palabra, has vuelto a descargar pandas.**",
"nada":"No ha cambiado nada, y Docker lo sabe. Usa las capas guardadas y acaba enseguida.",
"tocar":"Has guardado el archivo sin cambiar ni una letra. Tiene fecha nueva, pero **Docker mira lo que hay dentro, no la fecha.**"}}
```

`pip install` no ha cambiado. La lista de librerías, tampoco. Da igual: esa capa se dibujó encima de otra que ya no existe.

### 3 · El orden importa

Compara las dos recetas. La segunda tiene una línea más, y copia dos veces: primero la lista de librerías, y al final, todo lo demás.

:::{tip} Predice
Con la receta 2, ¿qué cambio obliga a instalar pandas otra vez?
:::

```{anywidget} ../widgets/rehace.mjs
{"titulo":"Dos recetas, los mismos cambios","etiqueta":"3 · El orden","idea":"Elige receta, elige cambio y di qué se rehace. Prueba el mismo cambio en las dos.",
"recetas":["receta-2","receta-1"],"cambios":["programa","datos","lista"],
"notas":{
"receta-2/programa":"Solo se rehace la última copia. pandas va antes, y nada de lo que tiene debajo ha cambiado.",
"receta-2/datos":"Lo mismo: los datos entran al final, con el programa.",
"receta-2/lista":"Ahora sí. Ha cambiado la lista, y con ella todo lo que va detrás. **Es justo cuando quieres que se instale.**",
"receta-1/programa":"Cambia la carpeta, se rehace la copia, y detrás va la instalación.",
"receta-1/datos":"Una nota corregida, y pandas otra vez.",
"receta-1/lista":"Aquí las dos recetas tardan lo mismo. La diferencia está en los otros días, que son casi todos."}}
```

De ahí sale el consejo que verás en todas partes, y ahora sabes por qué: **en la receta, primero lo que cambia poco y al final lo que cambia mucho.**

Vale para cualquier lenguaje. En vez de `requirements.txt` será `package.json` o `go.mod`, pero la idea es la misma: la lista va antes que tu código.

### 4 · Lo que copias sin querer

`COPY . .` copia **toda** la carpeta. También lo que el programa no usa.

:::{tip} Predice
En la carpeta hay un `apuntes.txt` tuyo, con recados. El programa no lo abre nunca. Cambias un recado. ¿Se rehace algo?
:::

```{anywidget} ../widgets/rehace.mjs
{"titulo":"Un recado que cuesta casi veinte segundos","etiqueta":"4 · .dockerignore","idea":"El mismo cambio, dos veces: tal como está, y después de decirle a Docker que no mire ese archivo.",
"recetas":["receta-1"],"cambios":["apuntes","ignora"],
"notas":{
"apuntes":"Docker no sabe para qué sirve cada archivo. Ha cambiado algo de lo que copia, y eso le basta.",
"ignora":"Los apuntes ya no entran en la copia. Para la receta, no ha cambiado nada."}}
```

Se arregla con un archivo que se llama `.dockerignore`, al lado del `Dockerfile`. Dentro, un nombre por línea:

```text
apuntes.txt
.git
.env
```

Las dos últimas no son un adorno. `.git` guarda toda la historia del proyecto y cambia con cada commit. Y en `.env` suelen vivir las contraseñas.

### 5 · Borrar no adelgaza

Necesitas un archivo de 50 MB solo un momento: lo descargas, lo usas y lo borras. En nuestra prueba es un archivo inventado, para no depender de internet.

:::{tip} Predice
Activa «Predicción». Cuando la segunda línea borre el archivo, ¿cuánto pesará la imagen?
:::

```{anywidget} ../widgets/pila.mjs
{"modo":"borra","titulo":"Descargar y borrar","etiqueta":"5 · Una lámina seca no se toca","idea":"A la izquierda, dos líneas: descargar y borrar. A la derecha, las dos órdenes en la misma línea.",
"notas":[
"Las dos empiezan en la misma base.",
"A la izquierda, la primera línea trae el archivo. Se seca la capa, con sus 50 MB dentro.",
"La segunda línea lo borra, pero lo hace **en una capa nueva**, que solo dice «ese archivo ya no está». La de abajo sigue pesando lo mismo. A la derecha, el archivo se ha ido antes de que la capa se seque.",
"Si entras en un contenedor de cualquiera de las dos, no hay ningún `datos.zip`. Desde dentro son iguales. **Desde fuera, una lleva 50 MB que nadie puede usar.**"]}
```

Es como tapar un dibujo con una lámina blanca. Ya no se ve, pero está.

Por eso en muchas recetas verás órdenes larguísimas unidas con `&&`: instalan, usan y limpian **en la misma capa**.

:::{warning} Con una contraseña es peor
Hemos hecho la prueba con una clave inventada: una línea la copia y la siguiente la borra. Dentro del contenedor, `cat clave.txt` contesta `No such file or directory`.

Después hemos guardado la imagen en un archivo con `docker save` y hemos mirado sus capas una a una. Ahí estaba, entera: `clave-inventada-1234`.

Quien tenga tu imagen tiene todas sus capas. Una clave no se copia nunca dentro. En el capítulo 12 verás dónde va.
:::

### 6 · Lo que se comparte

Tienes las dos imágenes, la de la receta 1 y la de la receta 2. Cada una pesa 336 MB.

:::{tip} Predice
¿Cuánto ocupan las dos juntas en tu disco? No es 672 MB.
:::

```{anywidget} ../widgets/pila.mjs
{"modo":"comparte","titulo":"Dos imágenes, un solo Python","etiqueta":"6 · Compartir","idea":"Hemos comparado las huellas de sus capas. En verde, las que son la misma.",
"notas":[
"La primera imagen, con sus capas.",
"La segunda. También lleva pandas, pero mira **sobre qué** está dibujado.",
"La base y la carpeta se guardan una sola vez. pandas, dos: son los mismos archivos, pero cada uno se instaló encima de una capa distinta. En total, 536 MB."]}
```

Si diez programas tuyos salen de `python:3.14-slim`, esos 136 MB están una vez en tu disco. Y al descargar una imagen, solo bajan las capas que aún no tienes.

### 7 · Probarlo en tu ordenador

Crea una carpeta con `notas.py`, `notas.csv`, `requirements.txt` y el `Dockerfile` de la receta 2. Ábrela en una terminal:

| Qué quieres | Orden |
|---|---|
| Construir la imagen | `docker build -t academia .` |
| Ejecutarla | `docker run --rm academia` |
| Ver sus capas y lo que pesan | `docker history academia` |
| Construir sin usar nada guardado | `docker build --no-cache -t academia .` |
| Ver cuánto ocupa todo | `docker system df` |

Cambia una palabra de `notas.py` y construye otra vez. En lo que escribe Docker, busca la palabra `CACHED`: son las capas que ha aprovechado.

:::{note} Si `docker images` te da un número mayor
Es normal. En la columna «DISK USAGE», `python:3.14-slim` sale con unos 180 MB, y aquí decimos 136. Docker suma dos cosas: las capas listas para usar y la copia comprimida con la que viajaron por internet. En este capítulo contamos solo las primeras, que es lo que enseña `docker history`.
:::

::::{div}
:class: afondo
### 8 · Cómo sabe que no ha cambiado

Depende de la línea.

- En un **`COPY`**, calcula una huella de los archivos. No cuenta la fecha en que se guardaron, y por eso en el apartado 2 no se rehizo nada.
- En un **`RUN`**, solo mira **el texto de la orden**. Si está escrita igual, da por hecho que el resultado sería el mismo.

Lo segundo tiene una consecuencia rara. Esta receta apunta la hora a la que se construye:

```{literalinclude} ../programas/06/fecha/Dockerfile
:language: dockerfile
```

La construimos, esperamos unos segundos y la construimos otra vez. Las dos veces, la misma hora:

```text
Sat Dec 26 15:02:33 UTC 2026
Sat Dec 26 15:02:33 UTC 2026
```

La orden no había cambiado, así que Docker no la ejecutó. Usó la capa guardada.

Con `date` hace gracia. Con `RUN apt-get update`, que actualiza la lista de programas del sistema, puedes pasar semanas instalando versiones viejas sin enterarte. Para obligarle a empezar de cero está `--no-cache`.
::::

## Conexiones

- Una capa se reconoce por su **huella**, un número que sale de su contenido. Si cambia una letra, cambia la huella. Con un commit de Git pasa exactamente igual, y por lo mismo: tampoco se puede cambiar por dentro.
- En matemáticas, cada línea es una función que recibe la imagen de antes y devuelve la siguiente. La imagen final es la composición de todas. Si cambias una función del medio, lo de antes te vale y lo de después hay que volver a calcularlo.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"git","ruta":"/capitulos/commit","texto":"Un commit tampoco cambia nunca. Y lo que has borrado sigue en la historia."},
{"libro":"ciberseguridad","ruta":"/capitulos/huella","texto":"Qué es la huella de un archivo, y por qué cambia entera con una letra."}
]}
```

## La grieta

Has construido la imagen cinco veces esta tarde, y las cinco se llaman igual: `academia`.

Una compañera te dice: «Me da otra media. Yo tengo `academia`, la tuya». ¿Cuál de las cinco tiene?

## Ejercicios

1. **¿Qué se rehace?** Una receta tiene estas líneas. Cambias `estilo.css`. ¿Cuáles se rehacen? ¿Y si cambias `package.json`?

   ```dockerfile
   FROM node:24-slim
   WORKDIR /web
   COPY package.json .
   RUN npm install
   COPY . .
   RUN npm run build
   ```

2. **Ordénala.** Esta receta funciona, pero cada cambio en `programa.py` cuesta un minuto. Escríbela para que cueste un segundo.

   ```dockerfile
   FROM python:3.14-slim
   COPY . /app
   WORKDIR /app
   RUN pip install -r requirements.txt
   ```

3. **La cuenta.** Una imagen tiene una base de 136 MB. Una línea descarga 300 MB, la siguiente los descomprime en 700 MB y la última borra los 300 del principio. ¿Cuánto pesa la imagen? ¿Cuánto pesaría con todo en una sola línea?

4. **Tres imágenes.** Tres programas tuyos salen de la misma base, de 136 MB. Lo que añade cada uno pesa 200, 50 y 10 MB. ¿Cuánto suman si las cuentas por separado? ¿Cuánto ocupan de verdad en tu disco?

5. **«Ya la he quitado».** Un compañero subió una imagen con el archivo `claves.env` dentro. Al darse cuenta, añadió `RUN rm claves.env`, construyó de nuevo y la volvió a subir. ¿Está arreglado? ¿Qué tiene que hacer?

6. **¿Verdadero o falso?**
   - a) Si guardas un archivo sin cambiar nada, la capa se rehace.
   - b) Una capa puede pesar cero.
   - c) Con la receta 2, cambiar `requirements.txt` rehace también la última copia.
   - d) Borrar un archivo en la última línea hace la imagen más pequeña.

::::{div}
:class: afondo
7. **La lista vieja.** Una receta empieza con estas dos líneas. Hoy añades `git` al final de la segunda, y la instalación falla porque no encuentra la versión que busca. ¿Qué ha pasado? ¿Cómo lo evitas?

   ```dockerfile
   RUN apt-get update
   RUN apt-get install -y curl
   ```

8. **Composición.** Llama $f_1, f_2, \dots, f_n$ a las líneas de una receta, y $t_i$ a lo que tarda cada una. Cambias la línea $k$. Escribe lo que tarda la construcción. Ahora supón que cada vez cambia una sola línea, y que es la $i$ con probabilidad $p_i$. ¿En qué orden conviene ponerlas, cuando se pueda elegir?
::::

## Solucionario

1. Con `estilo.css`, las dos últimas: `COPY . .` y `RUN npm run build`. Con `package.json`, las cuatro últimas, desde `COPY package.json .`.

2. La lista, antes que el programa:

   ```dockerfile
   FROM python:3.14-slim
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install -r requirements.txt
   COPY . .
   ```

3. En tres líneas, 136 + 300 + 700 = **1136 MB**. El borrado no quita nada. En una sola, 136 + 700 = **836 MB**.

4. Por separado, (136 + 200) + (136 + 50) + (136 + 10) = **668 MB**. En el disco, la base va una vez: 136 + 200 + 50 + 10 = **396 MB**.

5. No. La clave sigue en la capa de abajo, y cualquiera que descargue la imagen puede sacarla. Lo primero es **cambiar esa clave** donde se use, porque ya no es secreta. Después, quitar el `COPY` de la receta, poner `claves.env` en `.dockerignore` y construir otra vez.

6. a) **Falso.** Mira el contenido, no la fecha. b) **Verdadero.** Es lo que pasa con `CMD`. c) **Verdadero.** Va detrás. d) **Falso.** El archivo sigue en su capa.

::::{div}
:class: afondo
7. La primera línea no ha cambiado, así que Docker ha usado la capa guardada, con la lista de programas de hace semanas. Esa lista nombra versiones que ya no están en el servidor. Se evita poniendo las dos órdenes en la misma línea: `RUN apt-get update && apt-get install -y curl git`. Así, al cambiar lo que instalas, también se renueva la lista.

8. Se rehacen la $k$ y las siguientes: $t_k + t_{k+1} + \dots + t_n$. Lo que se espera tardar es $\sum_k p_k \sum_{i \ge k} t_i$, o lo que es lo mismo, $\sum_i t_i \,(p_1 + \dots + p_i)$. Conviene que las líneas lentas tengan delante la menor probabilidad de cambio posible. Al intercambiar dos vecinas, $i$ y $j$, sale mejor poner antes la $i$ cuando $\dfrac{p_i}{t_i} < \dfrac{p_j}{t_j}$: primero las que cambian poco y tardan mucho.
::::
