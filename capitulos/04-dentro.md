---
title: "Por dentro y por fuera"
subtitle: ¿Es un ordenador dentro de otro?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Vives en un piso. Tienes tu puerta, tu buzón y tu cocina. Desde dentro parece una casa.

Pero los cimientos son los del edificio, y las tuberías también. Si cortan el agua del bloque, se corta en todos los pisos.

Una casa aparte es otra cosa: tiene sus propios cimientos. Cuesta más hacerla y ocupa más.

## La pregunta

Entras en un contenedor y parece otro ordenador. Tiene otro nombre, otras carpetas y otro sistema.

Pero ha arrancado en un cuarto de segundo, y ningún ordenador se enciende tan deprisa. ¿Qué es, entonces?

## La idea

| En el edificio | En el ordenador |
|---|---|
| Los cimientos y las tuberías | El **núcleo** de Linux, *kernel*. Es la parte que habla con la memoria, el disco y el procesador |
| Un piso | Un **contenedor**: sus propias paredes, sobre los cimientos de todos |
| Las paredes | Lo que Linux no le deja ver |
| Una casa aparte | Una **máquina virtual**: con su propio núcleo |

## Construcción

### 1 · Las mismas preguntas, dentro y fuera

Le preguntamos lo mismo al ordenador y a un contenedor de `alpine` que está dentro de él.

:::{tip} Predice
De las siete preguntas, tres tienen la misma respuesta dentro y fuera. ¿Cuáles?
:::

```{anywidget} ../widgets/vistas.mjs
{"titulo":"¿Contestan lo mismo?","etiqueta":"1 · Dentro y fuera","idea":"Elige una pregunta y di si la respuesta será la misma.",
"preguntas":{"nombre":"¿Cómo te llamas?","sistema":"¿Qué sistema eres?","nucleo":"¿Qué núcleo usas?","programas":"¿Cuántos programas hay en marcha?","archivos":"¿Qué hay en /home?","procesadores":"¿Cuántos procesadores?","memoria":"¿Cuánta memoria?"},
"notas":{
"nombre":"Tiene su propio nombre: el principio de su número de identidad.",
"sistema":"Fuera, Ubuntu. Dentro, Alpine. Es porque sus **archivos** son otros: han venido con la imagen.",
"nucleo":"**El mismo, letra por letra.** No se ha encendido un segundo Linux. Alpine ha puesto los archivos, y los cimientos son los de tu ordenador.",
"programas":"Fuera hay 83. Dentro solo se ven 3, los que hacían falta para contestar. Los otros existen, pero hay una pared delante.",
"archivos":"Fuera hay dos carpetas. Dentro, ninguna. **No ve tus archivos**, a no ser que tú se los enseñes.",
"procesadores":"Los mismos. Un contenedor no lleva procesadores: usa los que hay.",
"memoria":"Toda la del ordenador, y sin un límite puede gastarla entera. Cómo ponérselo está en el capítulo 16."}}
```

Lo que cambia es lo que **ve**. Lo que hay debajo es lo mismo.

:::{note} Si tienes un Mac o un Windows
Esto está grabado en un Linux. En tu caso, el «fuera» del contenedor es el Linux escondido de Docker Desktop, y no tu escritorio. Por eso `uname -r` te dará una cosa en tu terminal y otra dentro.
:::

### 2 · Un programa, dos números

Vuelve `siesta`, el contenedor que duerme. Le preguntamos a él qué programas tiene:

```text
$ docker exec siesta ps
PID   USER     TIME  COMMAND
    1 root      0:00 sleep 300
    6 root      0:00 ps
```

`sleep` es el número 1. Ahora lo buscamos **desde fuera**, sin Docker, entre los programas del ordenador:

```text
$ ps -C sleep -o pid,user,args
  PID USER     COMMAND
15540 root     sleep 300
```

Ahí está, con el número 15540.

:::{tip} Predice
Cortamos desde fuera el programa 15540, también sin Docker. ¿Qué le pasa al contenedor?
:::

```text
$ kill -9 15540
$ docker ps -a
NAMES     STATUS
siesta    Exited (137) 1 second ago
```

Se ha parado. No eran dos programas, uno dentro y otro fuera. Es **el mismo**, visto desde dos sitios.

Y esa es la respuesta. Un contenedor no es un ordenador dentro de otro. Es **un programa de tu ordenador con paredes alrededor**.

### 3 · Un piso y una casa

| | Contenedor | Máquina virtual |
|---|---|---|
| Núcleo | El del ordenador | El suyo |
| Al arrancar | Se pone en marcha un programa | Se enciende un sistema entero |
| Tarda | 0,24 segundos en nuestra máquina | De varios segundos a minutos |
| Lleva dentro | El programa y sus archivos | Eso, y un sistema operativo completo |
| Si lo que hay dentro es peligroso | Las paredes son más finas | Está más separado |
| Puede ser otro sistema | No: un contenedor de Linux necesita Linux | Sí |

*Los 0,24 segundos son la mediana de 11 arranques de `alpine`. La columna de la derecha no la hemos medido.*

Ninguno de los dos es mejor. Para tener veinte programas ordenados, contenedores. Para ejecutar algo de lo que no te fías, o un Windows en un Linux, una máquina virtual.

### 4 · Probarlo en tu ordenador

| Qué quieres ver | Orden |
|---|---|
| El sistema de dentro | `docker run --rm alpine cat /etc/os-release` |
| El núcleo, dentro | `docker run --rm alpine uname -r` |
| El mismo núcleo, con otra imagen | `docker run --rm debian:13-slim uname -r` |
| Los programas de un contenedor en marcha | `docker exec siesta ps` |
| Lo mismo, con los números de fuera | `docker top siesta` |
| Lo que tarda en arrancar | `time docker run --rm alpine true` |

::::{div}
:class: afondo
### 5 · De qué están hechas las paredes

De una pieza de Linux que se llama **espacio de nombres**, *namespace*. Hay uno para cada cosa que se puede ver. Dos programas que están en el mismo espacio ven lo mismo.

Cada espacio tiene un número. Los hemos leído fuera y dentro:

| Qué separa | Fuera | Dentro | |
|---|---|---|---|
| Los programas, `pid` | 4026531836 | 4026532266 | Pared |
| Los archivos, `mnt` | 4026531832 | 4026532263 | Pared |
| La red, `net` | 4026531833 | 4026532267 | Pared |
| El nombre, `uts` | 4026531838 | 4026532264 | Pared |
| Los usuarios, `user` | 4026531837 | 4026531837 | **Sin pared** |

El último es el que importa. Dentro del contenedor, `whoami` contesta `root`. Y como no hay pared en los usuarios, es el **mismo** `root` que manda en el ordenador. Lo único que lo frena son las otras paredes, y unos cuantos permisos que Docker le quita. El capítulo 16 trata de esto.

Los espacios deciden qué **ve** un contenedor. Cuánto puede **gastar** lo decide otra pieza, los *cgroups*. Docker no inventó ninguna de las dos: las juntó y les puso una orden fácil.
::::

## Conexiones

- En álgebra, un mismo vector tiene unas coordenadas en una base y otras en otra. No son dos vectores. El programa `sleep` es el 1 dentro y el 15540 fuera, y no son dos programas.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"r","ruta":"/capitulos/entornos","texto":"Un mismo nombre puede valer una cosa dentro y otra fuera. Dónde busca R."},
{"libro":"go","ruta":"/capitulos/planificador","texto":"Muchas tareas y pocos procesadores. Quién los reparte."}
]}
```

## La grieta

Todo lo que has puesto en marcha hasta ahora lo ha hecho otra gente: `hello-world`, `alpine`, `python`.

Tienes un programa tuyo que calcula medias. ¿Cómo lo metes en una caja?

## Ejercicios

1. **¿Dentro, fuera o igual?** Ejecutas cada orden en un Linux y en un contenedor suyo. ¿Contestan lo mismo?
   - a) `uname -r`
   - b) `hostname`
   - c) `nproc`
   - d) `cat /etc/os-release`

2. **Dos cajas distintas.** En el mismo ordenador pones en marcha un contenedor de `alpine` y otro de `debian:13-slim`. ¿Qué contesta cada uno a `uname -r`? ¿Y a `cat /etc/os-release`?

3. **¿Piso o casa?**
   - a) Veinte copias de la misma página web.
   - b) Un programa que te ha llegado por correo y del que no te fías.
   - c) Una aplicación de Windows, en un Linux.
   - d) Una base de datos para probar una tarde.

4. **La cuenta.** Un servidor tiene 8000 MB libres. Tu programa gasta 200 MB. Supón que una máquina virtual necesita además 1000 MB para su sistema, y un contenedor, 10 MB. ¿Cuántas copias caben de cada manera?

5. **¿Verdadero o falso?**
   - a) Cada contenedor enciende su propio núcleo.
   - b) Desde el ordenador se ven los programas de los contenedores.
   - c) Desde un contenedor se ven los programas del ordenador.
   - d) Si se cuelga el núcleo, se caen todos los contenedores.

::::{div}
:class: afondo
6. **La pared que falta.** Un contenedor tiene acceso a la carpeta `/etc` de tu ordenador, y dentro es `root`. ¿Puede cambiar tus archivos de `/etc`? ¿Qué fila de la tabla del apartado 5 lo explica?
::::

## Solucionario

1. a) **Igual.** b) **Distinto.** c) **Igual**, si no le has puesto un límite. d) **Distinto**, salvo que la imagen sea del mismo sistema.

2. A `uname -r`, **lo mismo** los dos: es el núcleo del ordenador. A lo otro, `Alpine Linux v3.25` y `Debian GNU/Linux 13`. Lo hemos ejecutado, y así contestan.

3. a) **Contenedores.** b) **Máquina virtual**: está más separada. c) **Máquina virtual**: hace falta otro sistema. d) **Contenedor**: en un momento está, y en otro ya no.

4. Máquinas virtuales: $8000 / 1200 = 6{,}67$, así que caben **6**. Contenedores: $8000 / 210 = 38{,}1$, y caben **38**.

5. a) **Falso.** Usan el del ordenador. b) **Verdadero.** Es lo que hemos hecho con `sleep`. c) **Falso.** Hay una pared. d) **Verdadero.** Son los cimientos.

::::{div}
:class: afondo
6. Sí. La de los **usuarios**: no hay pared, así que su `root` es el tuyo. Al darle la carpeta has abierto una puerta en la pared de los archivos, y ya no queda nada que lo pare.
::::
