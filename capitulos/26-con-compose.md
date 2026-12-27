---
title: "La academia, con Compose"
subtitle: ¿Arranca en cualquier ordenador?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Un grupo de música toca cada noche en una ciudad distinta. No sabe cómo será la sala.

Por eso viaja con su caja: los cables, los adaptadores y una hoja que dice dónde va cada cosa. Llegan, abren la caja, siguen la hoja, y en una hora suena igual que ayer.

Lo que no va en la caja, falta.

## La pregunta

En el libro de SQL diseñaste la base de datos de una academia: once tablas que se defienden solas. Ahora tiene una web delante.

En tu ordenador funciona. En el de Nora no hay Python, ni Postgres, ni ganas de instalarlos. ¿Funcionará?

## La idea

Ya tienes todas las piezas. Hoy solo hay que ponerlas en la misma caja:

| Pieza | De qué se ocupa | Dónde la viste |
|---|---|---|
| Una receta corta | Que la web se construya igual en todas partes | 5, 6 y 8 |
| Un volumen | Que las notas sigan ahí mañana | 9 |
| Un puerto solo para ti | Que nadie más entre | 10 |
| Dos redes | Que a la base solo llegue la web | 11 y 18 |
| Un archivo con la clave | Que no esté escrita en ningún otro sitio | 12 |
| Esperar y reiniciar | Que arranque en orden y se levante si se cae | 14 |
| Las vallas | Que un fallo no llegue lejos | 16 |

**Un proyecto está terminado cuando otra persona lo levanta con una orden, sin preguntarte nada.**

## Construcción

### 1 · Así es por fuera

Es una web pequeña. Enseña los grupos, los horarios y los boletines, y deja guardar una nota.

Paséate por ella. Busca a Nora, que tiene un examen sin nota, y pónsela. Prueba también a ponerle un 11.

```{anywidget} ../widgets/visita.mjs
{"titulo":"La web de la academia","etiqueta":"1 · De visita","idea":"Son las páginas de verdad, guardadas una a una. Toca los enlaces.","archivo":"datos/parte6/visita.json",
"notas":{
"/":"Los dos grupos, con sus alumnos. Toca un grupo para ver su horario, o un nombre para ver su boletín.",
"/horario":"Sale de la vista `horario_grupos`, que ya estaba en la base de datos. La web solo la pinta.",
"/boletin":"Sale de la vista `boletin`. La media tiene en cuenta cuánto pesa cada examen.",
"falta":"Aquí falta una nota. Guárdala con uno de los dos botones, y mira qué pasa.",
"no_vale":"La web no comprueba nada: **quien ha dicho que no es la base de datos**. Es la regla que escribiste en la tabla, y vale para cualquiera que llame.",
"guardada":"Guardada. Vuelve a la academia y busca otra vez el boletín.",
"despues":"La media de esa asignatura ha cambiado, y ya no falta ninguna nota."}}
```

### 2 · Así es por dentro

```text
academia/
├── compose.yaml        la hoja que dice dónde va cada cosa
├── clave.txt           la contraseña: la escribes tú, y no viene en la caja
├── web/                la receta, el programa y la lista de librerías
├── base/               los cuatro archivos del libro de SQL, tal cual
├── k8s/                para el capítulo siguiente
└── kustomization.yaml  también
```

La carpeta se descarga entera: [academia.zip](https://docker.antonychanes.com/datos/proyectos/academia.zip).

El programa, `web/web.py`, no llega a cien líneas. No hace falta entenderlo para seguir. Lo que importa hoy es la hoja:

```{literalinclude} ../programas/26/compose.yaml
:language: yaml
```

Hay dos cosas nuevas, y son pequeñas:

- **`image` y `build` juntos.** Constrúyela con esa receta, y llámala así. En el capítulo que viene hará falta el nombre.
- **`start_interval`.** Mientras arranca, pregunta cada segundo. Después, cada medio minuto. Así está lista enseguida y luego no molesta.

### 3 · Quita una línea

La mejor manera de saber para qué sirve una línea es quitarla. Hemos quitado ocho, de una en una.

:::{tip} Predice
Algunas se notan al momento. Otras no se notan, y esas son las peores.
:::

```{anywidget} ../widgets/prueba.mjs
{"titulo":"¿Qué pasa si no está?","etiqueta":"2 · Ocho líneas","idea":"El archivo es el de arriba, sin una línea. De las páginas enseñamos solo el texto.","archivo":"datos/parte6/lineas.json",
"ejes":[{"nombre":"Quitas","opciones":{"clave":"`secrets: [clave]` de la base","base":"`- ./base:/docker-…`","red":"`dentro`, en la web","restart":"`restart` de la web","datos":"`- datos:/var/…`","local":"`127.0.0.1:`","lectura":"`read_only: true`","dentro":"`internal: true`"}}],
"tramos":[],"pregunta":"¿Qué pasa sin esa línea?","respuestas":{"no":"No funciona","luego":"Funciona, y fallará otro día","peligro":"Funciona, y es más peligroso"},
"casos":[
["clave",0,"Postgres no se pone en marcha sin contraseña, y se para. Compose no llega a arrancar la web, porque tenía que esperar a la base."],
["base",0,"Hay base de datos, pero está vacía. Nadie le ha dado las tablas."],
["red",0,"La web está en una red, y la base, en otra. No se ven. La web lo cuenta con educación, y Compose la marca como enferma."],
["restart",0,"Todo va bien hasta que el programa se cae. Seis segundos después seguía caído, y así se quedaría."],
["datos",0,"La nota estaba guardada, y con un `down` y un `up` ha desaparecido. Nadie ha avisado de nada."],
["local",0,"La página se abre también desde fuera, con la dirección de tu ordenador en la red. Y en esta web cualquiera puede poner notas."],
["lectura",0,"Alguien que se cuele en la web puede escribir programas dentro. Con la línea puesta, contesta `Read-only file system`."],
["dentro",0,"La primera línea que contesta es una salida a internet. Una base de datos no la necesita, y es por donde se irían los datos."]]}
```

Las tres primeras las arreglas el primer día, porque no funciona nada. Las otras cinco **funcionan**, y por eso se quedan mal puestas durante años.

### 4 · En el ordenador de Nora

Nora tiene Docker y nada más. Descomprime la carpeta, escribe una clave y da una orden:

```bash
cd academia
echo "una-clave-suya" > clave.txt
docker compose up -d --wait
```

`--wait` hace que la orden no termine hasta que todo contesta. Así se sabe si ha ido bien.

:::{tip} Predice
Su Docker está vacío: no tiene ni una imagen. ¿Cuánto tardará la primera vez? ¿Y la segunda?
:::

| | La primera vez | La segunda |
|---|---|---|
| Descargar Postgres y Python | 20,6 s | |
| Construir la web | 5,7 s | |
| Arrancar, cargar las tablas y esperar | 4,6 s | 3,6 s |

Medio minuto, y casi todo es descargar. Después comparamos diez páginas de su academia con las de la tuya. **Las diez eran iguales**, letra por letra, salvo la última línea, que dice qué contenedor ha contestado.

¿Y si se olvida de la clave? No arranca nada, y el mensaje dice qué falta:

```text
bind source path does not exist: …/academia/clave.txt
```

### 5 · La copia

Todo lo importante está en el volumen `datos`. Si se pierde, se pierden las notas. Se guarda una copia así:

```bash
docker compose exec -T db pg_dump -U postgres --clean --if-exists academia > copia.sql
```

Es un archivo de texto, con las órdenes para volver a crearlo todo. Aquí ocupa 19 kB.

Y ahora, la parte que casi nadie hace: **comprobar que sirve**. Hemos puesto un 8,0 a Nora, hemos hecho la copia y lo hemos borrado todo, a propósito:

| Qué hacemos | La media de Nora en Matemáticas |
|---|---|
| Al empezar | 6,80 |
| Le ponemos el 8,0 que faltaba | 7,28 |
| Copia, `docker compose down -v` y `up` otra vez | 6,80 |
| Recuperamos la copia | 7,28 |

```bash
docker compose exec -T db psql -q -U postgres academia < copia.sql
```

:::{note} Si tienes Windows
Escribe la clave con el Bloc de notas, y da estas dos órdenes en el símbolo del sistema (`cmd`). PowerShell no tiene el `<`, y según la versión guarda los archivos de otra manera. Esto no lo hemos grabado: nuestras pruebas son en Linux.
:::

**Una copia que no has recuperado nunca no es una copia. Es una esperanza.** Y guárdala en otro sitio: si está en el mismo ordenador, se perderán las dos a la vez.

### 6 · Lo que le falta

:::{warning} No la abras a internet
Esta web **no pregunta quién eres**. Cualquiera que llegue a la página puede guardar una nota. En tu ordenador no importa. En internet, con datos de personas de verdad, sería muy grave.
:::

Para usarla de verdad harían falta, por este orden: que cada uno entre con su usuario, el candado de HTTPS, copias automáticas fuera del ordenador, y alguien que ponga al día las imágenes. Los contenedores no dan ninguna de esas cosas. Solo te dan un sitio ordenado donde ponerlas.

### 7 · Probarlo en tu ordenador

| Qué quieres | Orden |
|---|---|
| Levantarla | `docker compose up -d --wait` |
| Abrirla | <http://localhost:8080> |
| Ver cómo está | `docker compose ps` |
| Leer lo que dice la base | `docker compose logs db` |
| Hablar con la base | `docker compose exec db psql -U postgres academia` |
| Cambiar el programa y ver el cambio | `docker compose up -d --build` |
| Pararla, sin perder las notas | `docker compose down` |

Si puedes, haz la prueba de verdad: dale la carpeta a alguien y no le ayudes. Apunta lo primero que te pregunte. Eso es lo que falta en la caja.

## Conexiones

- La media es una media ponderada: $0{,}4 \cdot 8 + 0{,}6 \cdot 6{,}8 = 7{,}28$. La calcula la base de datos, y por eso sale igual en todas partes.
- La carpeta funciona como una función: con la misma entrada, la misma salida. Lo que la rompe es lo de siempre: una entrada que no estaba escrita, como la versión de un programa, un archivo que solo tenías tú o la hora del ordenador.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"sql","ruta":"/capitulos/proyecto-academia","texto":"De dónde salen estas once tablas y sus reglas."},
{"libro":"git","ruta":"/capitulos/secretos","texto":"Cómo guardar la carpeta sin que la clave vaya detrás."},
{"libro":"ciberseguridad","ruta":"/capitulos/copias","texto":"Dónde guardar la copia para que sobreviva."}
]}
```

## La grieta

Funciona en cualquier ordenador. Pero en **uno**.

Lo hemos apagado con la gente dentro, y lo hemos encendido a los 20 segundos. La academia volvió sola, y estuvo 21 segundos cerrada. ¿Y si no se enciende?

## Ejercicios

1. **¿Qué línea?** Di qué línea de `compose.yaml` se encarga de cada cosa: a) la web no arranca antes de que la base esté lista; b) la base de datos no puede salir a internet; c) las notas siguen ahí después de un `down`; d) si la web gasta más memoria de la cuenta, la para Docker, y no se lleva por delante el ordenador.

2. **La clave nueva.** Nora lleva una semana usando la academia. Un día cambia lo que pone en `clave.txt` y reinicia. La web dice que la base de datos no contesta. ¿Por qué? ¿Qué falta por cambiar?

3. **Una tabla más.** Añades una tabla al final de `base/1-tablas.sql` y haces `docker compose up -d`. La tabla no aparece. ¿Por qué? Di dos maneras de tenerla, y cuál usarías si ya hay notas guardadas.

4. **Dos academias.** Quieres otra academia, para hacer pruebas, en el mismo ordenador: `docker compose -p pruebas up -d`. ¿Qué choca? ¿Qué no se mezcla?

5. **La copia del viernes.** Un compañero hace la copia cada viernes, y la deja en la carpeta del proyecto. Di dos maneras de quedarse sin notas, y cómo se evita cada una.

6. **¿Verdadero o falso?**
   - a) Para usar la academia, Nora necesita instalar Python.
   - b) `docker compose down` borra las notas.
   - c) La regla que rechaza el 11 está en el programa de la web.
   - d) Si la web se cae, la base de datos se cae también.

::::{div}
:class: afondo
7. **Lo que necesita Nora.** El examen que falta vale 0,4 y el otro, donde sacó un 6,8, vale 0,6. ¿Qué nota mínima, con un decimal, necesita para llegar a un 7,50? ¿Puede llegar a un 9?

8. **¿Quién se rehace?** Cambias una palabra de `web.py` y haces `docker compose up -d --build`. De lo que tardó Nora la primera vez, ¿qué partes se repiten? ¿Y si lo que cambias es `requirements.txt`? ¿Y si es `base/2-datos.sql`?
::::

## Solucionario

1. a) `condition: service_healthy`. b) `internal: true`. c) `- datos:/var/lib/postgresql`, junto con `datos:` al final. d) `mem_limit: 64m`.

2. Postgres apuntó la contraseña **en el volumen** la primera vez que arrancó, y ya no vuelve a mirar el archivo. La web usa la nueva, y la base espera la vieja. Hay que cambiarla también dentro, con `ALTER ROLE postgres PASSWORD '…'`.

3. Los archivos de `base/` solo se ejecutan cuando el volumen está vacío. Puedes borrarlo con `docker compose down -v` y empezar de cero, o crear la tabla a mano con `psql`. Si ya hay notas, lo segundo.

4. Choca el puerto: los dos quieren el 8080. Hay que cambiar uno. No se mezclan ni las redes ni los volúmenes, porque cada proyecto tiene los suyos: las notas de prueba no tocan las de verdad.

5. Que se estropee el disco: se van las notas y las copias. Se evita guardándolas en otro sitio. Y que la copia esté mal y nadie lo sepa hasta el día que hace falta: se evita recuperándola de vez en cuando en una academia de pruebas, como la del ejercicio 4.

6. a) **Falso.** Está dentro de la imagen. b) **Falso.** Las borra `down -v`. c) **Falso.** Está en la tabla `notas`. d) **Falso.** La base sigue, y cuando la web vuelve, se conecta.

::::{div}
:class: afondo
7. $0{,}4x + 0{,}6 \cdot 6{,}8 \geq 7{,}5$, de donde $x \geq 8{,}55$: necesita un **8,6**. A un 9 no llega: haría falta un $\dfrac{9 - 4{,}08}{0{,}4} = 12{,}3$. Con un 10 se queda en 8,08.

8. Con `web.py`, solo copiar el archivo y arrancar: las librerías se instalan antes, y esa capa vale. Con `requirements.txt`, se vuelven a instalar, y todo lo que va detrás. Con `2-datos.sql`, nada: no está en la imagen, y el volumen ya tiene datos.
::::
