---
title: "Límites y permisos"
subtitle: ¿Qué puede hacer en mi ordenador?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

:::{note} Un capítulo A fondo
Este capítulo entero es «A fondo». Si vas por la ruta base, puedes saltar al siguiente sin perderte nada. Quédate con una frase: **un contenedor sin límites puede gastar todo tu ordenador, y manda como administrador en las carpetas que le montas**.
:::

## Punto de partida

Te vas dos semanas, y una vecina te riega las plantas.

Le das la llave del portal y la de casa. No le das la del coche, ni la tarjeta del banco. No es que no te fíes. Es que para regar no le hacen falta.

## La pregunta

Has descargado una imagen de alguien que no conoces, y la has puesto en marcha.

¿Cuánta memoria puede gastar? ¿Puede leer tus archivos? ¿Puede llamar a alguien?

## La idea

| Con la vecina | Con el contenedor |
|---|---|
| La llave de casa, y no la del coche | `--user`: que no sea administrador |
| «No muevas los muebles» | `--read-only`: que no escriba en su disco |
| «No pongas la calefacción a 30» | `--memory` y `--cpus`: cuánto puede gastar |
| No le dejas tu teléfono | `--network none`: sin red |

**Dale lo que necesita para su trabajo, y nada más.**

## Construcción

### 1 · Cuánto puede gastar

Este programa pide memoria de diez en diez megas, hasta 200:

```{literalinclude} ../programas/16/memoria.py
:language: python
```

:::{tip} Predice
Con `-m 64m` le pones un tope de 64 MB. ¿Qué hará al llegar? ¿Esperar, dar un error, o algo peor?
:::

| Cómo arranca | Lo último que dice | Cómo acaba |
|---|---|---|
| Sin límite | `Llevo 200 MB` | Bien |
| `-m 64m --memory-swap 64m` | `Llevo 60 MB` | `137`: cortado de golpe |

No hay aviso ni error que puedas leer. Es la quinta avería del capítulo anterior. Docker sí lo apunta: en `docker inspect`, `OOMKilled` es `true`. Son las siglas de *out of memory*, sin memoria.

Con el procesador es más amable. No lo corta: **lo hace ir más despacio**. La misma cuenta, con cuatro topes:

| `--cpus` | Tarda |
|---|---|
| 0.25 | 4,25 s |
| 0.5 | 1,99 s |
| 1 | 0,97 s |
| 2 | 0,98 s |

Con la mitad de procesador, el doble de tiempo. Y con dos, lo mismo que con uno. No es un fallo: este programa hace una sola cosa a la vez, y no sabe qué hacer con el segundo.

Hay un tercer tope, `--pids-limit`: cuántos programas puede tener a la vez. Con 20, uno que intenta arrancar 40 se queda a medias: `can't fork: Resource temporarily unavailable`.

### 2 · Qué puede tocar

Recuerda el capítulo 4: dentro del contenedor eres `root`, y no hay pared entre ese `root` y el de fuera.

:::{tip} Predice
Hay cinco maneras de arrancarlo y cinco cosas que intenta. Cada valla cierra algo, y ninguna lo cierra todo. ¿Lo consigue?
:::

```{anywidget} ../widgets/prueba.mjs
{"titulo":"¿Lo consigue?","etiqueta":"2 · Cinco vallas","idea":"Las veinticinco combinaciones se han ejecutado con Alpine. Tu carpeta está montada en `/mia`, y es del usuario 1000.","archivo":"datos/parte4/permisos.json",
"ejes":[{"nombre":"Cómo lo arrancas","opciones":{"normal":"Tal cual","usuario":"`--user 1000:1000`","lectura":"`--read-only`","capas":"`--cap-drop ALL`","red":"`--network none`"}},{"nombre":"Qué intenta","opciones":{"etc":"Escribir en /etc","tmp":"Escribir en /tmp","dueno":"Cambiar un dueño","mia":"Escribir en tu carpeta","red":"Pedir una página"}}],
"tramos":["El usuario puede","El disco deja","La red, si hace falta"],"pregunta":"¿Lo consigue?","si":"Lo consigue","no":"No puede",
"casos":[
["normal/*",null,"Tal cual, dentro es administrador y puede con todo. Por eso no basta con que funcione: también funciona lo que no debería."],
["usuario/etc",0,"Ya no es administrador. `/etc` es del sistema, y no lo puede tocar."],
["usuario/dueno",0,"Solo un administrador puede cambiar el dueño de lo que no es suyo."],
["usuario/mia",null,"Tu carpeta es del usuario 1000, y es justo el que le has dado. Además, lo que cree será **tuyo**, y no de `root`."],
["usuario/*",null,"Esto puede hacerlo cualquiera. No hace falta ser administrador."],
["lectura/mia",null,"`--read-only` cierra el disco del contenedor, no las carpetas que le montas. Esa se cierra aparte, con `:ro`."],
["lectura/red",null,"Pedir una página no escribe nada en el disco."],
["lectura/*",1,"El disco no deja, ni siquiera al administrador. Si el programa necesita un sitio para sus cosas, se lo das con `--tmpfs /tmp`."],
["capas/dueno",0,"Se sigue llamando `root`, pero le hemos quitado los permisos especiales. Cambiar dueños era uno."],
["capas/mia",0,"Sorpresa. Un `root` sin permisos especiales es un usuario más, y esa carpeta es de otro."],
["capas/red",null,"Para pedir una página no hace falta ningún permiso especial."],
["capas/*",null,"Esas carpetas son de `root`, y él sigue siendo `root`. Para tocar lo suyo no necesita permisos especiales."],
["red/red",2,"No tiene red, ni para lo bueno ni para lo malo."],
["red/*",null,"Quedarse sin red no le impide tocar el disco. **Cada valla cierra una puerta, y solo una.**"]]}
```

### 3 · Todas a la vez

Como cada una cierra una cosa, se ponen juntas. Es la web del capítulo 13, con seis líneas más:

```yaml
  web:
    user: "1000:1000"
    read_only: true
    cap_drop: [ALL]
    mem_limit: 64m
    cpus: 0.5
    pids_limit: 20
```

La página contesta lo mismo de siempre, `La media es 7.13`, y gasta unos 25 MB de los 64. **No necesitaba nada de lo que le hemos quitado.** Casi ningún programa lo necesita.

Si algo deja de funcionar, no las quites todas. Quita una, mira cuál era, y piensa si de verdad le hace falta.

El usuario también se puede dejar escrito en la receta, para que nadie tenga que acordarse:

```dockerfile
FROM python:3.14-slim
RUN useradd --uid 1000 ana
USER ana
CMD ["whoami"]
```

Contesta `ana`.

### 4 · Lo que no se da nunca sin pensar

Hay tres opciones que saltan por encima de todas las vallas. Las verás en tutoriales:

| Opción | Qué le das |
|---|---|
| `-v /:/pc` | Todo tu disco, y como administrador |
| `-v /var/run/docker.sock:…` | Hablar con Docker. Y quien habla con Docker puede montar lo que quiera |
| `--privileged` | Casi todos los permisos que Docker quita |

Lo del administrador no es una manera de hablar. En Linux, montamos una carpeta en un contenedor normal y creamos un archivo desde dentro. Fuera, su dueño es `root`.

Por la misma razón, en Linux **apuntar a alguien al grupo `docker` es hacerlo administrador**. En tu portátil da igual. En un ordenador compartido, no.

:::{warning} Un contenedor no es una caja fuerte
Es una caja cerrada, con el mismo núcleo que tu ordenador. Sirve para que los programas no se molesten y para limitar los descuidos. Para ejecutar algo que crees **malo a propósito**, hace falta una pared más gruesa: otra máquina, aunque sea virtual.
:::

### 5 · Probarlo en tu ordenador

Los programas están en [la carpeta `programas/16`](https://github.com/achanesespigares/docker-acinstitut/tree/main/programas/16) del libro.

| Qué quieres | Orden |
|---|---|
| Ver cuánto gasta cada uno | `docker stats` |
| Ponerle un tope de memoria | `docker run --rm -m 64m --memory-swap 64m …` |
| Saber si murió por memoria | `docker inspect web --format '{{.State.OOMKilled}}'` |
| Saber quién eres dentro | `docker compose exec web id` |
| Levantar la web con las seis vallas | `docker compose up -d` |

Haz `docker stats` con algo tuyo en marcha y mira la columna `LIMIT`. Si es toda la memoria de tu ordenador, no tiene ninguno.

## Conexiones

- Cada valla deja pasar un conjunto de cosas, y con todas puestas solo pasa la intersección, $A \cap B \cap C$. Por eso añadir una nunca da más permisos. Y por eso basta con quitar una para perder lo que cerraba.
- Con el procesador, tiempo y reparto son inversamente proporcionales, $t = k / c$, mientras $c \le 1$. Después, el programa ya no sabe aprovecharlo.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"ciberseguridad","ruta":"/capitulos/permisos","texto":"Comprobar quién pide cada cosa, también dentro de tu programa."},
{"libro":"ciberseguridad","ruta":"/capitulos/piezas","texto":"Qué te traes cuando usas algo hecho por otros."}
]}
```

## La grieta

Ya sabes construir, probar, poner límites y publicar. Son ocho órdenes, y un viernes con prisa te saltas la de probar.

¿Quién puede hacerlo por ti, siempre igual, sin prisa?

## Ejercicios

1. **¿Qué le das?** Di qué opciones pondrías a cada uno: a) un programa que descarga una página cada mañana y la guarda en una carpeta; b) uno que calcula notas a partir de un archivo que le montas, y las imprime; c) uno que no conoces y quieres probar.

2. **La cuenta.** Con `--cpus 1`, un programa de los que hacen una sola cosa a la vez tarda 12 s. ¿Cuánto tardará con `--cpus 0.25`? ¿Y con `--cpus 4`?

3. **¿De quién es?** Un compañero ejecuta `docker run -v ./salida:/salida informe` en Linux, y luego no puede borrar los archivos de `salida`. ¿Por qué? ¿Cómo se evita?

4. **La que falta.** Un contenedor arranca con `--read-only` y con tu carpeta de fotos montada en `/fotos`. ¿Están a salvo? ¿Qué cambiarías?

5. **El tutorial.** Un tutorial dice: «si te da un error de permisos, añade `--privileged`». ¿Qué está arreglando? ¿Qué harías tú?

6. **¿Verdadero o falso?**
   - a) Un contenedor sin `-m` tiene un límite prudente que pone Docker.
   - b) Cuando se pasa del límite de memoria, el programa puede guardar antes de cerrarse.
   - c) `--network none` impide que borre archivos.
   - d) Con `USER` en la receta, el contenedor ya no arranca como `root`.

7. **Repartir.** Un servidor tiene 8 GB, y el sistema necesita 1. Quieres poner una base de datos con un tope de 2 GB y todas las webs que quepan, con 256 MB cada una. ¿Cuántas webs? Mirándolo, ves que cada una gasta unos 60 MB. ¿Qué harías?

8. **Tres vallas.** Un programa malo necesita tres cosas para robarte un archivo: verlo, leerlo y mandarlo fuera. Si cada valla falla una vez de cada diez, y fallan por separado, ¿con qué probabilidad lo consigue con las tres puestas? ¿Y con una sola? ¿Qué pasa si las tres fallan por el mismo motivo?

## Solucionario

1. a) Su usuario, disco de solo lectura, sin permisos especiales y límites. La carpeta sí, y la red también: las necesita. b) Lo mismo, y además `--network none`. El archivo, montado con `:ro`. c) Todo: sin red, sin carpetas tuyas, con límites. Y si sospechas que es malo a propósito, no en tu ordenador.

2. Con un cuarto, 48 s. Con cuatro, 12 s: solo usa uno.

3. Los ha creado `root`, porque dentro era `root`. Se evita con `--user 1000:1000`, o con su número, que sale con `id -u`.

4. No. `--read-only` cierra el disco del contenedor, no lo que montas. Hay que montarla con `:ro`, o no montarla.

5. No arregla el permiso que falta: los da casi todos. Mejor averiguar qué necesita, y dar solo eso. Muchas veces es que la carpeta es de otro usuario.

6. a) **Falso.** Sin `-m` puede gastarla toda. b) **Falso.** Lo cortan de golpe. c) **Falso.** Solo cierra la red. d) **Verdadero.**

7. Quedan $8 - 1 - 2 = 5$ GB, que son 5120 MB. Entre 256, **20 webs**. Si gastan 60, puedes bajar el tope a 128 MB y caben 40, todavía con el doble de lo que usan. Mejor medir en un día de mucho trabajo antes de apurar.

8. Con las tres, $0{,}1^3 = 0{,}001$: una vez de cada mil. Con una, una de cada diez. Pero la cuenta solo vale si fallan **por separado**. Si las tres dependen de lo mismo, por ejemplo de un fallo del núcleo, vuelve a ser una de cada diez.
