---
title: "Para qué sirve"
subtitle: ¿Lo necesito?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

En un restaurante grande hay una persona que no cocina ni sirve mesas. Es el jefe de sala, y tiene una orden: **siempre tres camareros**.

Si uno se marcha, llama a otro. Si llega más gente, pide más. Nadie tiene que avisarle: cuenta cuántos hay, una y otra vez.

En el bar de la esquina no hay jefe de sala. Y no hace falta.

## La pregunta

La academia ya funciona con Docker Compose. Se levanta con una orden, y si el programa se cae, vuelve solo.

Todo el mundo habla de **Kubernetes**. ¿Qué te da que no tengas ya? ¿Y qué te pide a cambio?

## La idea

| En el restaurante | Con contenedores |
|---|---|
| El jefe de sala | **Kubernetes** |
| «Siempre tres camareros» | Las copias que pides de cada programa |
| Si uno se va, llama a otro | Repone la copia que falta |
| Su sueldo, también los días vacíos | Memoria, y tiempo para aprenderlo |

**Kubernetes no hace que tu programa funcione mejor. Vigila que lo que hay sea lo que pediste.**

## Construcción

### 1 · Cinco accidentes

La misma página, cuidada de tres maneras:

- Con un `docker run` y nada más.
- Con Compose, `restart: unless-stopped` y una comprobación de salud.
- Con Kubernetes: tres copias, repartidas en dos máquinas.

Le hemos preguntado diez veces por segundo. A los cinco segundos provocamos un accidente, y seguimos preguntando.

:::{tip} Predice
Piensa en quien está usando la página. ¿Lo nota? ¿Vuelve sola?
:::

```{anywidget} ../widgets/caidas.mjs
{"titulo":"¿Lo nota alguien?","etiqueta":"1 · Quince accidentes","idea":"Cada columna es medio segundo. El programa tarda dos segundos en cargar, como muchos de verdad.","archivo":"datos/parte5/caidas.json",
"sistemas":{"docker":"docker run","compose":"Compose","kubernetes":"Kubernetes"},
"accidentes":{"programa":"El programa se cae","borrar":"Alguien borra el contenedor","colgar":"Se queda colgado","version":"Pones una versión nueva","apagar":"Se apaga la máquina"},
"notas":{
"docker/programa":["vuelves","Se para y parada se queda. Si no se lo pides, Docker no vuelve a arrancar nada."],
"docker/borrar":["vuelves","Ya no existe, y nadie sabe que tenía que existir."],
"docker/colgar":["vuelves","El programa sigue encendido, así que para Docker todo va bien. Pero no contesta a nadie."],
"docker/version":["rato","Se quita la vieja y se pone la nueva. En medio no hay ninguna, y eso dura lo que tarda en cargar."],
"docker/apagar":["vuelves","Apagamos el ordenador y lo encendimos a los 20 segundos. El contenedor siguió parado."],
"compose/programa":["rato","`restart` lo levanta enseguida. Falla lo que tarda el programa en cargar."],
"compose/borrar":["vuelves","`restart` levanta lo que se para, no lo que se borra. Hasta que alguien repita `docker compose up`, nada."],
"compose/colgar":["vuelves","Tiene una comprobación de salud, y Compose la marca `unhealthy`. Y ahí se queda: lo dice, pero **no la reinicia**."],
"compose/version":["rato","Hay una sola copia. Mientras se cambia, no hay ninguna."],
"compose/apagar":["rato","Falla mientras está apagado, y al encenderse vuelve sola. Para mucha gente, con esto basta."],
"kubernetes/programa":["rato","Fallan dos o tres peticiones sueltas, las que iban a esa copia en ese momento. Las otras dos copias siguen atendiendo."],
"kubernetes/borrar":["nada","Ni una petición perdida. Dos copias atienden mientras llega la nueva."],
"kubernetes/colgar":["rato","Kubernetes pregunta a cada copia una vez por segundo. Cuando esta deja de contestar, manda a la gente a las otras. Después la reinicia."],
"kubernetes/version":["nada","Las cambia de una en una, y no quita una vieja hasta que la nueva contesta."],
"kubernetes/apagar":["rato","Aquí sí se nota: durante unos 50 segundos fallan las que van a parar a esa máquina, hasta que Kubernetes se convence de que no vuelve. Después, alguna suelta."]}}
```

Mira bien la última. Kubernetes **no es magia**: cuando se pierde una máquina entera, también hay un rato malo. La diferencia es que casi todo se arregla solo, sin que nadie se levante de la cama.

### 2 · Lo que cuesta

Hemos montado un Kubernetes de prácticas, con tres máquinas, y lo hemos dejado **vacío**:

| Máquina | Memoria sin hacer nada |
|---|---|
| La que manda | 661 MB |
| La primera que trabaja | 226 MB |
| La segunda | 142 MB |

Cerca de **1 GB** antes de poner tu programa. La página del ejemplo gasta 14 MB.

Y la memoria es lo barato. Hay que aprender un idioma nuevo, escribir más archivos, y mantenerlo al día: sale una versión nueva varias veces al año.

### 3 · ¿Lo necesito?

:::{tip} Predice
Decide antes de leer el porqué. No siempre hay una respuesta única.
:::

```{anywidget} ../widgets/clasifica.mjs
{"titulo":"¿Con cuál empezarías?","etiqueta":"2 · Seis casos","idea":"Piensa en qué pasa si deja de contestar un minuto, y en cuánta gente lo cambia.",
"sitios":["Compose","Kubernetes"],
"cosas":[
{"que":"La web de una academia, en un servidor","va":0,"porque":"Si se cae, `restart` la levanta. Los dos segundos de una actualización, de noche, no los nota nadie."},
{"que":"Una tienda que vende a todas horas, con diez personas publicando cambios cada día","va":1,"porque":"Cada cambio con Compose son unos segundos sin tienda. Aquí se cambia sin que se note."},
{"que":"Un proyecto de clase","va":0,"porque":"Lo importante es el proyecto. Con un archivo y una orden lo levanta cualquiera."},
{"que":"Un servicio que cada lunes a las nueve recibe veinte veces más gente","va":1,"porque":"Pasar de 3 copias a 60 es cambiar un número. Y volver a 3, también."},
{"que":"Una base de datos sola","va":0,"porque":"Una base de datos no se multiplica por escribir un 3. Lo verás en el capítulo 24."},
{"que":"Treinta programas pequeños repartidos en ocho máquinas","va":1,"porque":"Decidir a mano en qué máquina va cada uno, y moverlos cuando una falla, es justo el trabajo del jefe de sala."}]}
```

Hay una tercera respuesta, y es muy corriente: **que lo lleve otro**. Muchas empresas te ejecutan un contenedor sin que veas ninguna máquina. Por dentro, algunas usan Kubernetes. Tú solo les das la imagen, y para eso ya has leído bastante.

:::{note} Entonces, ¿para qué seguir?
Porque te lo vas a encontrar: en ofertas de trabajo, en documentación, en el servidor de alguien. Y porque sus ideas (pedir un estado, reponer, preguntar si está listo) sirven aunque no lo uses nunca. Son siete capítulos, y se practica gratis en tu ordenador.
:::

## Conexiones

- Si una copia falla una parte $p$ del tiempo, y las copias fallan **por separado**, que fallen las tres a la vez es $p^3$. Con $p = 0{,}01$, es una millonésima. Pero si las tres están en la misma máquina, no fallan por separado: caen juntas. Por eso las reparte.
- Tres copias del programa no son una copia de seguridad. Si borras un dato, lo borras para las tres.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"ciberseguridad","ruta":"/capitulos/copias","texto":"Qué es de verdad una copia de seguridad."},
{"libro":"go","ruta":"/","texto":"El lenguaje en el que están escritos Docker y Kubernetes."}
]}
```

## La grieta

Para ver todo esto hacen falta varias máquinas. Alquilarlas cuesta dinero, y equivocarse en ellas, también.

¿Dónde se practica?

## Ejercicios

1. **¿Quién se da cuenta?** Con Compose, di qué pasa en cada caso y quién tiene que hacer algo: a) el programa falla y se para; b) el programa se queda colgado; c) alguien borra el contenedor.

2. **Un año de actualizaciones.** Con Compose, cada actualización deja la página unos 2,5 s sin contestar. Si publicas cuatro cambios al día, todos los días, ¿cuánto tiempo al año está sin contestar? ¿Te parece mucho?

3. **El carrito.** Una tienda guarda el carrito de cada cliente en la memoria del programa. Funciona. Le ponen tres copias, y los clientes dicen que el carrito aparece y desaparece. ¿Qué pasa? ¿Cómo se arregla?

4. **¿Cuál elegirías?** Di qué usarías y por qué: a) un blog personal; b) la web de matrícula de una universidad, que un día al año recibe a todos a la vez; c) un programa que se ejecuta una vez al mes y acaba.

5. **La presentación.** Alguien dice en una reunión: «Con Kubernetes no se cae nunca». Mira el accidente de la máquina apagada. ¿Qué le contestas?

6. **¿Verdadero o falso?**
   - a) Kubernetes hace que cada petición vaya más rápida.
   - b) Con Compose, un programa que se cae puede volver solo.
   - c) Para usar Kubernetes hay que hacer la imagen de otra manera.
   - d) Con tres copias en la misma máquina, da igual que se apague.

::::{div}
:class: afondo
7. **Una, dos, tres.** Cada copia está disponible el 99 % del tiempo, y fallan por separado. ¿Qué parte del tiempo no contesta ninguna, con una, dos y tres copias? Las tres están en una sola máquina que falla el 0,5 % del tiempo. ¿Qué cambia?

8. **El sueldo del jefe.** El clúster vacío gasta 1029 MB, y cada página, 14 MB. ¿Con cuántas páginas el gasto fijo es la mitad del total? ¿Y la décima parte?
::::

## Solucionario

1. a) `restart` lo levanta: nadie. b) Sigue colgado, aunque Compose lo marque `unhealthy`: tú, reiniciándolo. c) No vuelve: tú, con `docker compose up -d`.

2. $4 \cdot 365 \cdot 2{,}5 = 3650$ s, **una hora al año**, en trocitos de dos segundos y medio. Para casi todo el mundo es muy poco. Para una tienda grande, no.

3. Cada copia tiene su propia memoria, y cada petición puede ir a una distinta. Hay que guardar el carrito fuera del programa: en una base de datos. Es lo primero que hay que cambiar para poder tener copias.

4. a) Compose, o que lo lleve otro. b) Kubernetes tiene sentido, si alguien lo mantiene el resto del año. Si no, un servicio que ponga y quite copias por ti. c) Ninguno de los dos hace falta: un `docker run` programado.

5. Que se nota menos y se arregla solo, que ya es mucho. Pero al apagar una máquina, la página falló a ratos durante unos 50 segundos.

6. a) **Falso.** Puede atender a más gente a la vez, pero cada petición tarda lo mismo. b) **Verdadero**, con `restart`. c) **Falso.** Es la misma imagen. d) **Falso.** Se apagan las tres.

::::{div}
:class: afondo
7. El 1 %, el 0,01 % y el 0,0001 %. En una sola máquina, no puede bajar del 0,5 % por muchas copias que pongas: cuando ella cae, caen todas.

8. La mitad: $14n = 1029$, unas **74** páginas. La décima parte: $1029 = 0{,}1\,(1029 + 14n)$, que da $n \approx 662$. Con dos o tres páginas, casi todo lo que pagas es jefe.
::::
