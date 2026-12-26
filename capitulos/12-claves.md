---
title: "Ajustes y contraseñas"
subtitle: ¿Dónde escribo la clave?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Una compañía de teatro lleva la misma obra a tres ciudades. El texto no cambia.

Cambian la hora, la puerta por la que se entra y el código de la alarma. La hora y la puerta van en un cartel. El código de la alarma se lo dicen al oído a quien cierra.

Nadie lo imprime en el programa de mano.

## La pregunta

La web necesita la contraseña de la base de datos. Hay que dársela de alguna manera, y las hay a montones: en el código, en la receta, al construir, al arrancar, en un archivo.

Todas funcionan. ¿Quién más puede leerla en cada una?

## La idea

| En el teatro | En Docker |
|---|---|
| El texto de la obra | La **imagen**: igual en todas partes |
| El cartel de cada ciudad | Las **variables de entorno**, *environment variables*: ajustes que se dan al arrancar |
| El programa de mano, que se lleva cualquiera | Lo que viaja dentro de la imagen |
| El código, dicho al oído | Un **secreto**: un archivo que solo ve ese contenedor |

**Lo que cambia de un sitio a otro va fuera de la imagen. Y lo que no debe saber nadie, además, no se deja a la vista.**

## Construcción

### 1 · Cambiar sin construir

Este programa dice quién pasa el corte. El corte no está escrito en el código: lo lee de un ajuste, `CORTE`, y si no hay ninguno usa 5.

```{literalinclude} ../programas/12/aprobados.py
:language: python
```

La receta pone un valor de partida con `ENV CORTE=5`. Al arrancar se puede cambiar con **`-e`**, o con un archivo que tenga un ajuste por línea.

:::{tip} Predice
En `examen.env` pone `CORTE=9`. Si usas el archivo y también `-e CORTE=7`, ¿quién gana?
:::

| Al arrancar | Corte | Pasan |
|---|---|---|
| Nada | 5 | Lucía, Marc y Aisha |
| `-e CORTE=7` | 7 | Lucía y Aisha |
| `--env-file examen.env` | 9 | Aisha |
| `--env-file examen.env -e CORTE=7` | 7 | Lucía y Aisha |

Gana lo más cercano a la orden: `-e`, después el archivo, y al final la receta. Con una sola imagen tienes el examen de junio, el de julio y las pruebas.

Lo que llega por aquí **siempre es texto**. Por eso el programa lo convierte con `float`. Con `-e CORTE=mucho` falla nada más empezar: `could not convert string to float: 'mucho'`. Es mejor eso que seguir con un corte inventado.

### 2 · Dónde se queda la clave

Con una contraseña se puede hacer lo mismo, y funciona. La cuestión es quién la ve después. La nuestra es `azul-42-inventada`. La hemos dado de cinco maneras, y luego la hemos buscado en cuatro sitios.

:::{tip} Predice
En cada manera, toca los sitios en los que crees que se podrá leer.
:::

```{anywidget} ../widgets/fuga.mjs
{"titulo":"¿Quién puede leerla?","etiqueta":"2 · Cinco maneras","idea":"Lo que sale es lo que apareció al buscar la clave en cada sitio. Está marcada.",
"maneras":{
"env":{"nombre":"ENV, en la receta","nota":"La peor. Viaja dentro de la imagen, y **cualquiera que la descargue la tiene**. Además está en la receta, y la receta suele acabar en GitHub."},
"arg":{"nombre":"Al construir, con ARG","nota":"Parece más discreta, porque `ARG` solo existe mientras se construye. Pero Docker apunta con qué valor construyó cada capa, y `docker history` se lo enseña a cualquiera."},
"e":{"nombre":"Al arrancar, con -e","nota":"La imagen ya está limpia. Pero la has tecleado, y se queda en el historial de tu terminal. También la ve quien pueda usar Docker en ese ordenador."},
"envfile":{"nombre":"En un archivo .env","nota":"Fuera del historial y fuera de la imagen. Es lo más corriente mientras desarrollas. Dentro sigue siendo una variable: la ve cualquier programa del contenedor, y puede acabar escrita en sus mensajes cuando algo falla."},
"archivo":{"nombre":"Un archivo montado","nota":"**No aparece en ninguno de los cuatro.** Está en `/run/secrets/clave`, solo mientras el contenedor vive, y solo la lee quien abra ese archivo a propósito."}}}
```

Ninguna es invisible. Quien pueda ejecutar órdenes de Docker en ese ordenador puede entrar en el contenedor y abrir el archivo. Lo que cambia es **cuánta gente la ve sin querer**.

### 3 · Que la lea de un archivo

Algunas imágenes ya están preparadas. En la de Postgres, si al nombre del ajuste le añades `_FILE`, en vez de la clave le das la ruta donde está:

```text
docker run -d --name db --network academia \
  -v ./clave.txt:/run/secrets/clave:ro \
  -e POSTGRES_PASSWORD_FILE=/run/secrets/clave \
  postgres:19-alpine
```

Entramos desde otro contenedor. Con la clave buena, deja pasar. Con otra, `password authentication failed for user "postgres"`. Y en `docker inspect db` la clave no sale: solo la ruta.

En un programa tuyo son dos líneas:

```python
import pathlib
clave = pathlib.Path("/run/secrets/clave").read_text().strip()
```

El `.strip()` no sobra. Casi todos los editores dejan un salto de línea al final, y con él la clave ya no es la misma.

### 4 · Que no salga de tu ordenador

`.env` y `clave.txt` están en la carpeta del proyecto, al lado del código, y ahí hay dos descuidos esperando:

| Descuido | Cómo se evita |
|---|---|
| `git add .` los sube a GitHub | Escribirlos en **`.gitignore`** |
| `COPY . .` los mete en la imagen | Escribirlos en **`.dockerignore`** |

Hacen falta los dos. Son archivos distintos, y ninguno sabe del otro.

Para que otra persona sepa qué ajustes hacen falta, se sube un `.env.ejemplo` con los nombres y sin los valores:

```text
CORTE=5
CLAVE=
```

:::{warning} Si ya se ha escapado
Borrarla no sirve. Sigue en la historia de Git y en las capas de la imagen. **Lo primero es cambiarla** donde se use. Después, con calma, limpias.
:::

:::{tip} Predice
¿Dónde pondrías cada cosa?
:::

```{anywidget} ../widgets/clasifica.mjs
{"titulo":"¿Dentro, fuera o escondido?","etiqueta":"3 · Cada cosa en su sitio","idea":"Dos preguntas: ¿cambia de un sitio a otro? ¿Pasa algo si se lee?",
"sitios":["En la imagen","Un ajuste","Un secreto"],
"cosas":[
{"que":"El código del programa","va":0,"porque":"Es lo mismo en todas partes. Para eso está la imagen."},
{"que":"La nota de corte de este examen","va":1,"porque":"Cambia de un examen a otro, y no pasa nada si se lee."},
{"que":"La contraseña de la base de datos","va":2,"porque":"Cambia, y además no la puede leer cualquiera."},
{"que":"El nombre de la base de datos, `db`","va":1,"porque":"En tu ordenador será `localhost` y aquí `db`. Saber cómo se llama no abre ninguna puerta."},
{"que":"La lista de librerías","va":0,"porque":"Forma parte del programa. Si cambia, es otra versión."},
{"que":"La clave de un servicio de IA que pagas tú","va":2,"porque":"Quien la tenga puede gastar tu dinero."}]}
```

### 5 · Probarlo en tu ordenador

Los programas están en [la carpeta `programas/12`](https://github.com/achanesespigares/docker-acinstitut/tree/main/programas/12) del libro.

| Qué quieres | Orden |
|---|---|
| Construir la imagen | `docker build -t aprobados .` |
| Cambiar el corte | `docker run --rm -e CORTE=7 aprobados` |
| Leerlo de un archivo | `docker run --rm --env-file examen.env aprobados` |
| Ver los ajustes de un contenedor | `docker exec db env` |
| Buscar una clave en una imagen | `docker history --no-trunc aprobados` |

Haz la última con alguna imagen tuya de hace tiempo. Es un buen momento para enterarse.

::::{div}
:class: afondo
### 6 · Una clave solo para construir

A veces la clave hace falta **mientras se construye**: para descargar una librería privada, por ejemplo. `ARG` la deja escrita. Lo que hay que usar es un secreto de construcción:

```dockerfile
FROM alpine
RUN --mount=type=secret,id=clave wc -c < /run/secrets/clave
RUN ls /run/secrets
```

```text
docker build --secret id=clave,src=clave.txt -t caja .
```

La primera línea `RUN` la lee, y cuenta sus 17 letras. La segunda ya no la encuentra: `ls: /run/secrets: No such file or directory`. Solo existe durante la línea que la pide.

Lo hemos comprobado por fuera. Guardamos la imagen con `docker save`, abrimos todas sus capas y buscamos la clave. No está. En la historia tampoco.
::::

## Conexiones

- En matemáticas, la imagen es una función con parámetros, $f(x;\,\theta)$. La función es la misma para todos, y cada uno pone su $\theta$ al usarla. Quien escribe el parámetro dentro de la función tiene que hacer otra función para cambiarlo.
- Es el mismo cuidado que con un secreto en Git: lo peligroso no es donde lo escribes, sino todos los sitios en los que se copia después.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"git","ruta":"/capitulos/secretos","texto":"Qué haces cuando una clave se escapa a la historia."},
{"libro":"ciberseguridad","ruta":"/capitulos/claves","texto":"Cómo guarda una web las claves de los demás sin saberlas."}
]}
```

## La grieta

Para tener la academia en marcha hacen falta una red, un volumen, un archivo con la clave, dos órdenes `docker run` llenas de opciones, y acordarse del orden.

Nora te pide que se lo pases. ¿Le mandas un mensaje con todo eso?

## Ejercicios

1. **¿Qué corte?** En la receta pone `ENV CORTE=5`, y en `julio.env`, `CORTE=4`. Di qué corte usa cada orden:
   - a) `docker run --rm aprobados`
   - b) `docker run --rm --env-file julio.env aprobados`
   - c) `docker run --rm --env-file julio.env -e CORTE=6 aprobados`

2. **Tres errores.** Encuentra tres cosas que cambiarías en esta receta, y di por qué.

   ```dockerfile
   FROM python:latest
   ENV CLAVE=la-de-siempre
   COPY . .
   CMD python web.py
   ```

3. **Casi igual.** Un programa lee la clave de un archivo y la base de datos contesta `password authentication failed`. La clave está bien escrita. ¿Qué mirarías?

4. **La captura.** Quieres enseñar en clase cómo se arranca Postgres sin que nadie vea la clave. ¿De qué manera la darías? ¿Qué orden no deberías ejecutar delante de todos?

5. **Dos listas.** Un proyecto tiene `.env` en `.gitignore`, y no tiene `.dockerignore`. La receta lleva `COPY . .`, y la imagen es pública. ¿Está a salvo la clave? ¿Quién la puede leer?

6. **¿Verdadero o falso?**
   - a) Para cambiar un ajuste hay que construir otra imagen.
   - b) Una variable que se da con `-e` queda guardada en la imagen.
   - c) `ARG` es un buen sitio para una clave, porque desaparece al acabar de construir.
   - d) Si la clave está en un archivo montado, nadie más que el programa puede leerla.

::::{div}
:class: afondo
7. **Texto o número.** Un programa en Python hace `if os.environ["CORTE"] > "10"`. Con `CORTE=9`, ¿qué contesta? ¿Por qué? ¿Cómo se arregla?

8. **¿Cuánto aguanta?** Una clave de 12 caracteres se elige al azar entre 62 símbolos: letras y cifras. ¿Cuántas hay? Si alguien prueba mil millones por segundo, ¿cuántos años tarda en probarlas todas? ¿De qué sirve eso si la clave sale en `docker history`?
::::

## Solucionario

1. a) 5. b) 4. c) 6.

2. La clave en `ENV` viaja en la imagen: va fuera, en un secreto. `python:latest` traerá otro Python cualquier día: mejor `python:3.14-slim`. Y `COPY . .` copia también el `.env` si no hay un `.dockerignore`. Hay una cuarta: `CMD` sin corchetes hace que el programa no se entere cuando le piden que pare.

3. Si el archivo acaba en un salto de línea. El programa lo lee como parte de la clave. Se quita con `.strip()`. También puede ser que el volumen ya existiera: Postgres solo pone la contraseña la primera vez, cuando crea la base de datos.

4. Con un archivo montado y `POSTGRES_PASSWORD_FILE`: en la orden solo se ve la ruta. La que no hay que ejecutar delante de todos es `cat clave.txt`, ni abrir ese archivo en el editor.

5. No. `.gitignore` solo vale para Git. `COPY . .` ha metido `.env` en la imagen, y como es pública, la puede leer cualquiera que la descargue. Hay que cambiar la clave, crear el `.dockerignore` y construir de nuevo.

6. a) **Falso.** Para eso están los ajustes. b) **Falso.** Queda en el contenedor, y en tu historial. c) **Falso.** El valor se ve en `docker history`. d) **Falso.** También quien pueda usar Docker en ese ordenador, y quien tenga el archivo.

::::{div}
:class: afondo
7. Contesta que sí, que `"9" > "10"`. Compara textos, letra a letra, y el `9` va después del `1`. Se arregla convirtiéndolo: `float(os.environ["CORTE"]) > 10`.

8. $62^{12} \approx 3{,}2 \cdot 10^{21}$. A $10^9$ por segundo son $3{,}2 \cdot 10^{12}$ segundos, unos **100 000 años**. Y no sirve de nada: quien la lee no necesita adivinarla.
::::
