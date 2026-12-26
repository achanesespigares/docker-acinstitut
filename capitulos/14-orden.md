---
title: "El orden de arranque"
subtitle: ¿Por qué falla solo la primera vez?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Una pizzería enciende las luces a las ocho. El cocinero ya está dentro, con el delantal puesto.

Entras a las ocho y un minuto y pides una margarita. No puede ser: el horno tarda veinte minutos en calentarse.

Está abierto. Pero no está listo.

## La pregunta

La web de este capítulo pregunta a la base de datos nada más arrancar. Haces `docker compose up -d` y se para con un error.

Lo repites, sin tocar nada. Funciona. Se lo pasas a Nora, y a ella le falla.

¿Quién tiene razón?

## La idea

| En la pizzería | En Docker |
|---|---|
| El cocinero ha llegado | El contenedor está **en marcha**, *running* |
| El horno está caliente | El programa está **listo**: ya contesta |
| Asomarse y preguntar «¿ya?» | La **comprobación de salud**, *healthcheck* |
| Esperar un poco y volver a pedir | **Reintentar** |

**Estar en marcha no es estar listo.** Entre una cosa y otra pasa un rato, y ese rato no siempre dura lo mismo.

## Construcción

### 1 · La carrera

Los dos contenedores arrancan casi a la vez, y la web no espera:

```{literalinclude} ../programas/14/web.py
:language: python
```

La primera vez, Postgres tiene que crear sus archivos y leer `notas.sql`. La segunda, ya los encuentra en el volumen.

:::{tip} Predice
Hemos medido cuatro maneras de escribir el `compose.yaml`, la primera vez y la segunda. Antes de ver los tiempos, di si funciona.
:::

```{anywidget} ../widgets/arranque.mjs
{"titulo":"¿Quién llega antes?","etiqueta":"1 · La carrera","idea":"Segundos desde que arranca el primer contenedor. Cada caso se repitió tres veces, y las tres acabaron igual.","archivo":"datos/parte4/arranque.json",
"maneras":{
"nada":{"nombre":"Nada","primera":"La web pregunta enseguida, y la base de datos aún está creando sus archivos. Nadie contesta, y la web se para.","segunda":"Los archivos ya están en el volumen, así que la base de datos termina antes. **Funciona por unas décimas.** En un ordenador más lento podría fallar."},
"orden":{"nombre":"depends_on: [db]","primera":"Falla igual. Ahora `db` arranca antes, pero Compose solo espera a que esté **en marcha**. Nadie le ha dicho que espere a que esté lista.","segunda":"Funciona, como funcionaba sin nada. Por eso mucha gente cree que `depends_on` lo ha arreglado."},
"sana":{"nombre":"Esperar a que esté sana","primera":"Compose pregunta a la base de datos cada segundo, y no arranca la web hasta que le dice que sí. La web pregunta una vez, y acierta.","segunda":"También funciona, pero tarda más que sin nada. La base de datos está lista enseguida, y Compose no se entera hasta la siguiente comprobación."},
"insiste":{"nombre":"Que la web insista","primera":"Pregunta, espera un cuarto de segundo y vuelve a preguntar. Cada vez espera el doble. A la cuarta, le contestan.","segunda":"A la primera. Insistir no cuesta nada cuando no hace falta."}}}
```

Ya se entiende lo de Nora. En tu ordenador el volumen existía. En el suyo, no. **Los dos teníais razón.**

### 2 · Esperar a que esté sana

Son dos trozos. En la base de datos, cómo se le pregunta. En la web, que espere a la respuesta:

```yaml
  db:
    healthcheck:
      test: pg_isready -h localhost -U postgres
      interval: 1s
      retries: 30

  web:
    depends_on:
      db:
        condition: service_healthy
```

`pg_isready` viene con Postgres, y sirve justo para eso: dice si acepta conexiones.

El `-h localhost` parece un adorno. No lo es. Hemos preguntado de las dos maneras, muchas veces por segundo, mientras arrancaba la primera vez:

| Qué está haciendo Postgres | `pg_isready` | `pg_isready -h localhost` |
|---|---|---|
| Crear sus archivos | No | No |
| Leer `notas.sql`, a puerta cerrada | **Sí** | No |
| Pararse y arrancar de verdad | No | No |
| Ya está listo | Sí | Sí |

Para leer `notas.sql`, Postgres arranca un momento **sin abrir la red**. Desde dentro contesta. Desde la web, no. Con `-h localhost` preguntas por la red, que es por donde va a llegar la web.

La regla vale para cualquier programa: **comprueba lo mismo que va a necesitar quien espera**.

### 3 · Que el programa insista

Esperar al arrancar no lo arregla todo. La base de datos se puede reiniciar un martes a las tres de la tarde, y `depends_on` ya no mira.

Esta web sabe esperar sola:

```{literalinclude} ../programas/14/insiste.py
:language: python
```

Tres detalles hacen que sea una buena manera de insistir:

- **Espera cada vez más.** Si la base de datos está agobiada, preguntarle cien veces por segundo no ayuda.
- **Se rinde.** Al octavo intento para, y dice por qué.
- **Lo cuenta.** Cada intento queda escrito.

| | Esperar en Compose | Insistir en el programa |
|---|---|---|
| Hay que tocar el código | No | Sí |
| Vale al arrancar | Sí | Sí |
| Vale si la base de datos se cae después | **No** | Sí, si también insistes ahí |

Lo normal es poner las dos.

### 4 · Y si se para, ¿quién lo levanta?

Con `restart` le dices a Docker qué hacer cuando un contenedor se acaba. Hemos puesto uno que falla nada más empezar, y hemos mirado a los cuatro segundos:

| `restart:` | Cuántas veces lo ha vuelto a arrancar | Cómo está |
|---|---|---|
| `no`, lo de siempre | 0 | Parado |
| `on-failure:3` | 3 | Parado: se ha rendido |
| `unless-stopped` | 6, y sigue | `Restarting (1)` |

`unless-stopped` lo levanta siempre, menos si lo paraste tú. Es lo normal en un servidor.

Pero **volver a arrancar no arregla nada**. Si el programa está roto, lo tendrás fallando una y otra vez, y `docker compose ps` dirá `Restarting`. Esa palabra es un aviso: ve a los registros.

### 5 · Probarlo en tu ordenador

En [la carpeta `programas/14`](https://github.com/achanesespigares/docker-acinstitut/tree/main/programas/14) están las cuatro versiones. Crea primero la clave, como en el capítulo anterior.

| Qué quieres | Orden |
|---|---|
| Verlo fallar | `docker compose -f nada.yaml up -d` |
| Ver quién se ha parado | `docker compose -f nada.yaml ps -a` |
| Repetir | `docker compose -f nada.yaml up -d` |
| Volver al principio | `docker compose -f nada.yaml down -v` |
| La que espera | `docker compose -f sana.yaml up -d` |

Fíjate en la última: la orden tarda un poco más en devolverte la terminal. Está esperando a que `db` diga que sí.

::::{div}
:class: afondo
### 6 · Lo que tiene que acabar antes

A veces no esperas a que algo esté listo, sino a que **termine**: crear las tablas, por ejemplo. Es otra condición:

```yaml
  web:
    depends_on:
      prepara:
        condition: service_completed_successfully
```

Si `prepara` acaba bien, arranca la web. Si acaba con un error, la web no arranca, y Compose dice por qué: `service "prepara" didn't complete successfully: exit 1`.
::::

## Conexiones

- Hay dos tiempos: $D$, lo que tarda la base de datos en estar lista, y $W$, lo que tarda la web en preguntar. Funciona si $D < W$. Los dos cambian un poco cada vez, así que lo que tienes es una probabilidad, $P(D < W)$. Que haya ido bien diez veces no la convierte en 1. Con `service_healthy` ya no es una carrera.
- Las esperas de la web, $0{,}25$; $0{,}5$; $1$; $2$…, son una progresión geométrica.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"go","ruta":"/capitulos/goroutines","texto":"La misma carrera, dentro de un solo programa."},
{"libro":"librerias","ruta":"/capitulos/internet","texto":"Pedir algo por la red, y qué hacer si no contestan."}
]}
```

## La grieta

Todo está en marcha, `docker compose ps` dice que los dos están bien y la página sale en blanco.

¿Por dónde empiezas?

## Ejercicios

1. **Leer la carrera.** La base de datos está lista a los 3 s. La web pregunta a los 0,5 s. Di qué pasa si: a) no hay nada más; b) la web insiste, y espera 0,25 s, 0,5 s, 1 s, 2 s…; ¿a qué intento le contestan?

2. **¿En marcha o listo?** Di de qué habla cada frase: a) `Up 3 seconds`; b) `ready to accept connections`; c) `depends_on: [db]`; d) `condition: service_healthy`.

3. **Solo en el ordenador de Nora.** «En el mío funciona, así que es cosa de tu ordenador». ¿Qué le pides que haga, en el suyo, para que vea el fallo?

4. **Una mala pregunta.** Alguien escribe `test: echo ok` en la comprobación de salud de la base de datos. ¿Qué contesta siempre? ¿Para qué sirve?

5. **¿Qué política?** Elige `no`, `on-failure:3` o `unless-stopped` para: a) la web de la academia, en el servidor; b) un programa que hace una copia de seguridad y acaba; c) una prueba tuya de cinco minutos.

6. **¿Verdadero o falso?**
   - a) `depends_on: [db]` espera a que la base de datos conteste.
   - b) Si funciona a la segunda, el proyecto está bien.
   - c) Un contenedor que pone `Restarting` se está arreglando solo.
   - d) Si la web insiste, también aguanta que la base de datos tarde más de lo normal.

::::{div}
:class: afondo
7. **¿Cuánto aguanta?** `insiste.py` hace ocho intentos. Empieza esperando 0,25 s, cada vez el doble, y nunca más de 5 s. ¿Cuánto espera en total entre el primer intento y el último?

8. **La probabilidad de la carrera.** La base de datos tarda en estar lista un tiempo repartido por igual entre 0,2 s y 0,6 s. La web pregunta siempre a los 0,5 s. ¿Con qué probabilidad funciona? ¿Y que funcione las diez veces que lo pruebas?
::::

## Solucionario

1. a) Falla: pregunta demasiado pronto. b) Pregunta a los 0,5; 0,75; 1,25; 2,25 y 4,25 s. Le contestan **al quinto**.

2. a) En marcha. b) Listo. c) En marcha: solo mira que el contenedor haya arrancado. d) Listo.

3. Que haga `docker compose down -v` y lo levante otra vez. Así su base de datos también será nueva. Que avise antes si tiene datos que quiera guardar.

4. Siempre que sí, esté como esté la base de datos. No sirve para nada, y es peor que no tenerla: parece que alguien lo está mirando.

5. a) `unless-stopped`: tiene que estar siempre. b) `on-failure:3`: si acaba bien, no hay que repetirla, y si falla se intenta alguna vez más. c) `no`: si falla, quieres verlo.

6. a) **Falso.** Espera a que esté en marcha. b) **Falso.** La primera vez de cualquier otro ordenador será como tu primera vez. c) **Falso.** Está fallando una y otra vez. d) **Verdadero**, hasta que se rinde.

::::{div}
:class: afondo
7. Entre ocho intentos hay siete esperas: $0{,}25 + 0{,}5 + 1 + 2 + 4 + 5 + 5 = 17{,}75$ s. A eso se le suma lo que tarde cada intento.

8. Funciona si está lista antes de los 0,5 s: $\dfrac{0{,}5 - 0{,}2}{0{,}6 - 0{,}2} = 0{,}75$. Las diez seguidas, $0{,}75^{10} \approx 0{,}056$, un **5,6 %**. Con diez pruebas lo normal es verlo fallar. Pero si la probabilidad fuera 0,99, verías diez aciertos el 90 % de las veces, y seguiría estando mal.
::::
