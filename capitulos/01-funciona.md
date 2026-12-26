---
title: "En mi ordenador funciona"
subtitle: ¿Y por qué en el tuyo no?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Haces el bizcocho de tu abuela y te sale siempre. Le pasas la receta a una amiga, y a ella no le sube.

La receta es la misma, palabra por palabra. Pero su horno calienta más, sus huevos son más pequeños y su levadura es de otra marca.

En el papel no pone nada de eso. A ti no te hacía falta: en tu cocina ya estaba todo.

## La pregunta

Escribes un programa y va perfecto. Se lo mandas a Nora, y te contesta: «A mí no me funciona».

Le mandas otra vez el mismo archivo. Tampoco. Y dices la frase que todo el mundo ha dicho alguna vez: «Pues en mi ordenador funciona».

Es verdad. ¿Qué tiene tu ordenador que no va en el archivo?

## La idea

| La receta | El programa |
|---|---|
| El papel | El **código** |
| La cocina | El **entorno**: el lenguaje y su versión, las librerías, los programas del sistema y los ajustes |
| Mandar solo el papel | Mandar el archivo, y que cada uno se apañe |
| Mandar la cocina, ya montada | Mandar un **contenedor** |

## Construcción

### 1 · El mismo archivo, cuatro ordenadores

Cuatro programas muy cortos. Los cuatro funcionan en tu ordenador.

:::{tip} Predice
En el servidor viejo, dos fallan y se nota. Los otros dos dan otra cosa **sin avisar**. ¿Cuáles?
:::

```{anywidget} ../widgets/ordenadores.mjs
{"titulo":"¿Dónde sale lo mismo?","etiqueta":"1 · El entorno","idea":"Cada ordenador tiene lo que pone debajo de su nombre. Para grabarlo hemos usado cuatro imágenes de Docker, una por ordenador.",
"programas":{"media":"La media","tabla":"Una tabla","dia":"El día","hora":"La hora"},
"notas":{
"media":"En el viejo sale 7, y la media de 7 y 8 es 7,5. No ha fallado: en Python 2, dividir dos números enteros daba un entero. **Es el peor caso, porque nadie se entera.**",
"tabla":"Solo el tuyo tiene pandas. En los demás falla, pero el mensaje lo dice claro: falta una librería.",
"dia":"`match` llegó con Python 3.10. El 3.9 y el 2.7 no entienden esa línea, y ni siquiera empiezan.",
"hora":"El código es el mismo, y el servidor va una hora por detrás. No es un fallo de Python. Es un **ajuste** del ordenador: tiene puesta la hora UTC."}}
```

Un programa que falla da rabia. Uno que da mal la media y no lo dice es mucho peor.

### 2 · Lo que no va en el archivo

Cuando dices «funciona», hablas del código y de cuatro cosas más:

- **El lenguaje, y su versión.** Lo que has visto con `match` y con la división.
- **Las librerías, y su versión.** pandas en tu ordenador, y en el de Nora no.
- **Los programas del sistema.** Una base de datos, un conversor de PDF, un tipo de letra.
- **Los ajustes.** La hora, el idioma, dónde está cada carpeta, una contraseña.

Las cuatro juntas son el **entorno**. Casi nunca están escritas en ningún sitio, y tú no las ves porque en tu ordenador ya están.

### 3 · Cuatro maneras de arreglarlo

No todo se arregla con Docker. Depende de lo que necesites.

:::{tip} Predice
Toca «Que lleve su versión de Python». ¿Cuántas de las cuatro se quedarán encendidas?
:::

```{anywidget} ../widgets/elige.mjs
{"titulo":"¿Con cuál te basta?","etiqueta":"3 · Elegir","idea":"Toca lo que necesitas. Las que no lo cumplen se apagan, y dicen por qué.",
"pide":{"lib":"Que cada proyecto tenga sus librerías","ver":"Que lleve su versión de Python","sis":"Que lleve también una base de datos","rap":"Que arranque en menos de un segundo","otro":"Un Windows dentro de un Mac"},
"formas":[
{"nombre":"Una lista de pasos","como":"Escribes lo que hay que instalar, y cada uno lo hace a mano.","no":{"lib":"lo instalado es de todo el ordenador, y dos proyectos se pisan","ver":"cada uno tendrá la que tenga","sis":"cada uno tiene que instalarla y configurarla","otro":"una lista no cambia el ordenador"},"si":{"rap":"no hay nada que arrancar"}},
{"nombre":"Un entorno virtual","como":"Una carpeta con las librerías de un proyecto. En Python se hace con `venv`.","no":{"ver":"`venv` usa el Python que ya hay en el ordenador","sis":"solo guarda librerías de Python","otro":"es una carpeta, no un ordenador"},"si":{"rap":"no hay nada que arrancar"}},
{"nombre":"Un contenedor","como":"Una caja con el programa y todo lo que necesita. Es de lo que trata este libro.","no":{"otro":"no es un ordenador entero, y el capítulo 4 cuenta por qué"},"si":{"sis":"en su propio contenedor, al lado","rap":"los del capítulo 4 tardaron 0,24 segundos"}},
{"nombre":"Una máquina virtual","como":"Un ordenador entero, simulado dentro del tuyo.","no":{"rap":"tiene que encender un sistema operativo completo"},"si":{"otro":"para eso está"}}],
"notas":["Las cuatro se usan, y ninguna es siempre la mejor.","Solo te sirve una.","# te sirven. Elige la más sencilla de ellas.","Ninguna lo cumple todo a la vez. Toca renunciar a algo, o combinar dos."]}
```

Si solo te hacen falta librerías de Python, un entorno virtual es más sencillo que Docker. Úsalo sin pena.

### 4 · Mandar la cocina entera

Con Docker no le mandas a Nora el archivo. Le mandas una **imagen**: el archivo, Python 3.14, pandas y los ajustes, todo junto y cerrado.

Ella no instala Python ni pandas. Solo necesita Docker, y escribe una línea:

```bash
docker run la-tabla-de-ana
```

:::{note} Lo que un contenedor no hace
No arregla el programa. Si tiene un fallo, lo tendrá en todas partes. Pero será **el mismo fallo** en todas, y un fallo que se repite se puede buscar.
:::

### 5 · Probarlo en tu ordenador

Aún no hace falta Docker. Pídele a otra persona que escriba lo mismo que tú, y comparad:

| Qué miras | Orden |
|---|---|
| La versión de Python | `python3 --version` |
| Las librerías instaladas | `python3 -m pip list` |
| La hora, con su zona | `date` |

Es raro que coincidan las tres.

::::{div}
:class: afondo
### 6 · ¿Y es idéntico de verdad?

Casi. Una imagen deja fijos los **archivos**: el lenguaje, las librerías y los programas del sistema. Hay cosas que siguen viniendo de fuera:

- **El procesador.** Un Mac con chip de Apple y un PC con uno de Intel no entienden las mismas instrucciones. Se resuelve en el capítulo 7.
- **El núcleo del sistema.** El contenedor usa el del ordenador donde está. Es el capítulo 4.
- **El reloj y la red.** Si tu programa pregunta la hora o pide datos a internet, la respuesta cambia.

Así que la promesa exacta es esta: **los mismos archivos en todas partes**. Con eso desaparecen casi todos los «en mi ordenador funciona».
::::

## Conexiones

- En matemáticas escribimos $y = f(x)$: el resultado depende solo de $x$. Un programa es más bien $y = f(x, e)$, y $e$ es el entorno. Mientras $e$ no cambia, no te das cuenta de que está. Un contenedor lo deja fijo.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"librerias","ruta":"/capitulos/instalar","texto":"Cómo se hace un entorno virtual, y por qué dos proyectos se pisan sin él."},
{"libro":"c","ruta":"/capitulos/compilar","texto":"Un programa en C se traduce a las instrucciones de un procesador. En otro distinto no sirve."}
]}
```

## La grieta

La caja lleva dentro el lenguaje, las librerías y hasta los programas del sistema. Parece un ordenador entero. Y arranca en un cuarto de segundo.

Las dos cosas a la vez no cuadran. Lo resolverás en el capítulo 4. Antes hace falta tener Docker.

## Ejercicios

1. **¿Qué falta?** Cada mensaje señala una de las cuatro cosas: lenguaje, librerías, programas del sistema o ajustes. ¿Cuál?
   - a) `ModuleNotFoundError: No module named 'openpyxl'`
   - b) `SyntaxError: invalid syntax`, en una línea con `match`
   - c) `psql: command not found`
   - d) El informe sale con la fecha de ayer.

2. **El más peligroso.** De los cuatro programas del apartado 1, ¿cuál darías por bueno en el servidor viejo sin darte cuenta? ¿Por qué los otros tres no?

3. **Arréglalo sin Docker.** Cambia una sola línea de `media.py` para que dé 7,5 en los cuatro ordenadores.

4. **¿Cuál elegirías?**
   - a) Dos proyectos tuyos de Python, en el mismo ordenador, con versiones distintas de pandas.
   - b) Una página web con su base de datos, que tiene que funcionar en tu portátil y en un servidor.
   - c) Un programa que solo existe para Windows, y tienes un Linux.
   - d) Diez líneas de Python que solo vas a usar tú, hoy.

5. **¿Verdadero o falso?**
   - a) Si un programa no da ningún error, da lo mismo en todas partes.
   - b) `venv` instala la versión de Python que le pidas.
   - c) Un contenedor corrige los fallos del programa.
   - d) Dos ordenadores con la misma versión de Python pueden dar resultados distintos.

6. **El mensaje para Nora.** Escribe lo que le dirías para que pueda ejecutar `tabla.py` sin contenedor. Que no le falte nada.

::::{div}
:class: afondo
7. **Cuántas pruebas.** Tu programa tiene que funcionar con 3 versiones de Python, 2 de pandas y 2 zonas horarias. ¿Cuántas combinaciones hay que probar? ¿Y si añades 2 sistemas operativos? ¿Cuántas quedan si lo repartes en un contenedor?
::::

## Solucionario

1. a) Una **librería**. b) La **versión del lenguaje**: `match` necesita Python 3.10. c) Un **programa del sistema**, el cliente de PostgreSQL. d) Un **ajuste**: la zona horaria.

2. `media.py`: contesta 7, y un 7 parece una nota normal. `tabla.py` y `dia.py` fallan y se ve. La hora está mal, pero cualquiera que mire un reloj lo nota.

3. Basta con que uno de los dos números no sea entero. Lo hemos ejecutado, y da 7.5 en Python 2.7, 3.9 y 3.14:

   ```python
   print(sum(notas) / float(len(notas)))
   ```

4. a) Un **entorno virtual** para cada uno. b) **Contenedores**: uno para la web y otro para la base de datos. c) Una **máquina virtual** con Windows. d) **Nada**. Ejecútalo y ya está.

5. a) **Falso.** Es lo que pasa con la media. b) **Falso.** Usa la que ya hay. c) **Falso.** Los lleva dentro. d) **Verdadero.** Por las librerías o por los ajustes, como la hora.

6. Tres cosas: qué versión de Python, qué librería **y qué versión**, y cómo se ejecuta. Por ejemplo: «Necesitas Python 3.14. Instala la librería con `python3 -m pip install pandas==3.1.2` y ejecuta `python3 tabla.py`».

::::{div}
:class: afondo
7. $3 \cdot 2 \cdot 2 = 12$. Con dos sistemas operativos, el doble: $24$. En un contenedor eliges una de cada, y queda **una**. Los entornos se multiplican, y por eso crecen tan deprisa.
::::
