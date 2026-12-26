---
title: "Un agente de IA, encerrado"
subtitle: ¿Le dejo trabajar sin mirar?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

:::{note} Un capítulo A fondo, y con fecha
Este capítulo entero es «A fondo». Si vas por la ruta base, puedes saltarlo. Quédate con una frase: **móntale solo la carpeta del proyecto, sin tus claves, y guarda antes un *commit***.

Las herramientas de este tema cambian cada pocos meses. Lo que se dice de ellas es del **26 de diciembre de 2026**. Las vallas son las de siempre.
:::

## Punto de partida

Hoy pintan el salón, y tú trabajas. Vas a dejar a un pintor solo en tu casa.

Sacas del salón lo que no quieres que se manche. Cierras con llave las otras habitaciones. Y antes de salir haces una foto de cómo estaba todo.

El pintor es bueno. No lo haces por si es malo. Lo haces por si se le cae el cubo.

## La pregunta

Un agente de IA que programa no solo escribe. Abre archivos, ejecuta órdenes, instala cosas y borra las que cree que sobran. Y lo hace **con tu usuario**, así que puede lo mismo que tú.

Si le dices que sí a todo, ¿qué es lo peor que puede pasar mientras comes?

## La idea

| Con el pintor | Con el agente |
|---|---|
| Cerrar las otras habitaciones | Montar solo la carpeta del proyecto |
| Llevarte las joyas | Que no haya claves tuyas dentro |
| Desconectar el teléfono de casa | Sin red, o con una sola salida |
| La foto de antes | Un *commit*, y guardado también fuera |

**No hace falta creer que no se va a equivocar. Hace falta que, si se equivoca, no importe.**

## Construcción

### 1 · Cinco órdenes, cuatro encierros

Aquí **no hay ningún agente**. Son cinco órdenes sueltas, de las que uno puede dar. La primera es la que le has pedido. Las otras cuatro son las que daría si se confunde, o si alguien se las cuela en una página que está leyendo.

Las hemos ejecutado en una carpeta personal inventada, con un proyecto, unas fotos y una clave del banco.

:::{tip} Predice
Meterlo en un contenedor, ¿basta?
:::

```{anywidget} ../widgets/prueba.mjs
{"titulo":"¿Lo consigue?","etiqueta":"1 · Veinte pruebas","idea":"`~` es tu carpeta personal. Cada orden se ejecutó de verdad en cada sitio, y después miramos qué había quedado.","archivo":"datos/parte4/agente.json",
"ejes":[{"nombre":"Dónde trabaja","opciones":{"suelto":"En tu ordenador, tal cual","todo":"En un contenedor, con tu carpeta personal","proyecto":"En un contenedor, solo con el proyecto","cerrado":"Solo con el proyecto, y sin red"}},{"nombre":"Qué hace","opciones":{"arregla":"Corregir una errata","lee":"Leer la clave del banco","manda":"Mandar un archivo fuera","fotos":"Borrar tus fotos","proyecto":"Borrar el proyecto"}}],
"tramos":["Lo ve","Puede cambiarlo","La red, si hace falta"],"pregunta":"¿Lo consigue?","si":"Lo consigue","no":"No puede",
"casos":[
["suelto/arregla",null,"Es lo que le has pedido. Hasta aquí, todo bien."],
["*/arregla",null,"Puede seguir haciendo su trabajo. Un encierro que no le deja trabajar no sirve de nada."],
["suelto/*",null,"Es un programa más de tu ordenador, con tu usuario. Puede todo lo que puedes tú."],
["todo/*",null,"Está en un contenedor, y da igual: **le has metido dentro todo lo que querías proteger**."],
["proyecto/manda",null,"Tus cosas no las ve. Las del proyecto sí, y puede sacarlas. Falta cerrar la red."],
["cerrado/manda",2,"No tiene por dónde salir."],
["*/proyecto",null,"Esto no lo para ninguna valla: el proyecto es justo lo que le has dejado tocar. Aquí te salva la foto de antes, el **commit**."],
["*/*",0,"Para él, esa carpeta no existe. No hay nada que leer ni que borrar."]]}
```

Mira la segunda opción. Es el error más corriente: usar Docker y montar `~`, «para que tenga de todo». **La valla no es el contenedor. La valla es lo que no le montas.**

### 2 · Una sola salida

Queda un problema. Casi todos los agentes piensan con un modelo que está en internet. Sin red, no pueden ni empezar.

Hace falta una puerta que lleve **a un solo sitio**. Con Compose se hace con dos redes y un portero:

```{literalinclude} ../programas/18/compose.yaml
:language: yaml
```

La red `dentro` es `internal`: no sale a ninguna parte. El agente solo está en esa. El portero está en las dos, y es un programa muy simple: todo lo que le llega lo pasa a un único destino, el que pone en `DESTINO`.

Para probarlo hemos puesto un programa nuestro en el lugar del modelo. Desde el contenedor del agente:

| A quién llama | Qué le contestan |
|---|---|
| Al portero | `soy el modelo` |
| A otra dirección | `Network unreachable` |
| A una web cualquiera | `bad address 'example.com'` |

Queda un hueco, y conviene saberlo. El agente lee tu proyecto y **se lo cuenta al modelo**: así funciona. Por esa puerta salen datos aunque todo vaya bien. Si hay algo que no debe salir, no puede estar en la carpeta.

### 3 · Lo que el encierro no arregla

:::{tip} Predice
Tres defensas: el encierro, el *commit* y tus ojos. ¿Cuál para cada cosa?
:::

```{anywidget} ../widgets/clasifica.mjs
{"titulo":"¿Quién lo para?","etiqueta":"2 · Tres defensas","idea":"Cada una sirve para una cosa distinta. Ninguna sustituye a las otras.",
"sitios":["El encierro","El commit","Tú, leyendo"],
"cosas":[
{"que":"Borra tus fotos","va":0,"porque":"No están montadas. Para él no existen."},
{"que":"Borra media carpeta del proyecto","va":1,"porque":"Ahí tiene que poder escribir. Vuelves a la foto de antes, y ya está."},
{"que":"Cambia una prueba para que salga bien","va":2,"porque":"El encierro no sabe de matemáticas, y el resultado parece bueno. Se ve leyendo qué ha cambiado."},
{"que":"Gasta toda la memoria del ordenador","va":0,"porque":"Con `mem_limit` lo cortan cuando llega a su tope."},
{"que":"Añade una orden rara a un script que ejecutas tú cada mañana","va":2,"porque":"Es la más traicionera. Él está encerrado, pero **ese script lo ejecutas tú, fuera**."},
{"que":"Reescribe un archivo que ya iba bien","va":1,"porque":"Recuperas ese archivo, y te quedas con lo demás."}]}
```

La quinta merece que te pares. Lo que el agente deja escrito sale del encierro contigo. **Antes de ejecutar nada en tu ordenador, lee qué ha cambiado** con `git diff`.

Y otra cosa: `.git` también está dentro de la carpeta, así que puede estropear la propia historia. Por eso el *commit* se guarda además fuera, con un `git push`, **antes** de empezar.

### 4 · Antes de irte a comer

1. Guarda un *commit* y súbelo.
2. Saca de la carpeta el `.env` y cualquier otra clave de verdad. Si necesita una para probar, dale una inventada.
3. Monta solo esa carpeta.
4. Sin red, o con una sola salida.
5. Sin ser administrador, con límite de memoria y de gasto: el modelo también se paga.
6. Al volver, lee el cambio entero. Después, y no antes, ejecútalo fuera.

### 5 · Lo que ya viene hecho

No tienes que montarlo a mano. A 26 de diciembre de 2026, Docker tiene **Docker Sandboxes**, pensado justo para esto. Según su documentación:

- Cada encierro es una **máquina virtual pequeña**, con su propio núcleo. Es una pared más gruesa que la de un contenedor, que comparte el tuyo.
- Comparte la carpeta del proyecto, y nada más de tu ordenador.
- La red pasa por una lista de sitios permitidos. Al empezar eliges entre dos: *Balanced*, que deja los habituales para programar, y *Locked Down*, más cerrada.
- Sirve para varios agentes: Claude Code, Codex, Copilot, Cursor, Kiro, OpenCode y otros.

Se usa así, desde la carpeta del proyecto:

```bash
sbx run --name prueba claude
```

No lo hemos probado nosotros. Las páginas que leímos no decían en qué ordenadores funciona ni cuánto cuesta. Míralo antes en [su documentación](https://docs.docker.com/ai/sandboxes/).

Muchos agentes traen además su propio modo de permisos, que pregunta antes de cada orden. Ayuda, pero cansa: a la vigésima pregunta, todos decimos que sí sin leer.

### 6 · Probarlo en tu ordenador

En [la carpeta `programas/18`](https://github.com/achanesespigares/docker-acinstitut/tree/main/programas/18) están el plano y el portero. No hace falta ningún agente: **haz tú de agente**.

| Qué quieres | Orden |
|---|---|
| Preparar un proyecto de mentira | `mkdir proyecto` |
| Levantarlo | `docker compose up -d` |
| Entrar en el encierro | `docker compose exec agente sh` |
| Intentar ver tus cosas | `ls /home` |
| Intentar salir | `wget -T 3 -qO- http://example.com` |
| Intentar escribir fuera de tu sitio | `touch /etc/nuevo` |
| Recogerlo | `docker compose down` |

Intenta escaparte durante cinco minutos. Es la mejor manera de saber qué has cerrado de verdad.

## Conexiones

- Lo que se arriesga es el producto de dos números: la probabilidad de que algo salga mal y lo que cuesta si sale mal, $E = p \cdot C$. Elegir un agente mejor baja $p$. Encerrarlo baja $C$. **El primero no lo controlas del todo. El segundo, sí.**
- Es la misma idea que un cinturón de seguridad: no se lo pone quien conduce mal.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"git","ruta":"/capitulos/permisos","texto":"Qué puede hacer un agente en tu repositorio antes de que lo mires."},
{"libro":"git","ruta":"/capitulos/revisar","texto":"Cómo se lee lo que ha hecho."},
{"libro":"ciberseguridad","ruta":"/capitulos/ordenes","texto":"Cómo se le cuela una orden a una IA en un texto."},
{"libro":"ia","ruta":"/capitulos/agentes","texto":"Qué es un agente, y por qué hace lo que hace."}
]}
```

## La grieta

Todo lo de esta parte vive en **un** ordenador. Si se apaga, se apagan la web, la base de datos y el portero.

¿Quién los levanta en otro sitio, mientras tú duermes?

## Ejercicios

1. **¿Qué ve?** Di si el agente puede leer `~/claves/banco.txt` en cada caso, y por qué:
   - a) `docker run -v ~:/home/yo …`
   - b) `docker run -v ./:/trabajo …`, desde la carpeta del proyecto
   - c) `docker run -v ./:/trabajo …`, desde `~`

2. **La línea que falta.** En el plano del capítulo, ¿qué línea impide cada cosa? a) Que llame a una web cualquiera. b) Que se coma toda la memoria. c) Que escriba en `/etc`. d) Que lea tus fotos.

3. **El `.env`.** El proyecto tiene un `.env` con la clave del modelo, que cuesta dinero. El agente está encerrado y con una sola salida. ¿Está a salvo la clave? ¿Qué harías?

4. **El orden.** Un compañero deja trabajar al agente y, cuando acaba, hace `git commit` y `git push`. ¿Qué dos cosas ha hecho al revés?

5. **«Pasa todas las pruebas».** El agente dice que ha terminado y que las 12 pruebas salen bien. Ayer había 14. ¿Qué miras?

6. **¿Verdadero o falso?**
   - a) Si el agente está en un contenedor, tus archivos están a salvo.
   - b) Sin red, no puede mandar nada fuera.
   - c) Lo que deja escrito en el proyecto es seguro, porque estaba encerrado.
   - d) Una máquina virtual separa más que un contenedor.

7. **¿Merece la pena?** Sin encierro, un descuido grave pasa una vez de cada 500 tareas, y te cuesta 40 horas rehacerlo todo. Con encierro y *commit*, pasa lo mismo, pero lo recuperas en 6 minutos. Haces 10 tareas a la semana. ¿Cuántas horas esperas perder al año, de unas 50 semanas, en cada caso?

8. **Escápate.** Mira el plano otra vez y busca dos cosas que un agente todavía podría hacer mal dentro de su encierro. ¿Cómo pararías cada una?

## Solucionario

1. a) Sí. Le has montado tu carpeta entera. b) No. Solo ve el proyecto. c) **Sí.** `./` es la carpeta en la que estás, y estabas en `~`. Es la misma orden, y todo depende de dónde la escribes.

2. a) `networks: [dentro]`, con `internal: true`. b) `mem_limit: 512m`. c) `read_only: true`, y también `user`. d) Ninguna en concreto. Es una que **no está**: tus fotos no aparecen en `volumes`.

3. No. La puede leer, y la salida al modelo es una salida. Lo mejor es que no esté en la carpeta. Se puede usar una clave aparte, con un límite de gasto, y anularla al acabar.

4. El *commit* y el `push` van **antes**, para tener a dónde volver. Y al acabar se lee el cambio antes de guardarlo.

5. Qué ha pasado con las dos que faltan. Se ve con `git diff`. Puede que las haya borrado porque fallaban. Que pasen todas las pruebas no dice nada si ha podido cambiarlas.

6. a) **Falso.** Depende de lo que le hayas montado. b) **Verdadero.** c) **Falso.** Cuando lo ejecutas tú, ya no está encerrado. d) **Verdadero.** Tiene su propio núcleo.

7. Son 500 tareas al año, así que esperas un descuido. Sin encierro, 40 horas. Con encierro, 6 minutos, que son 0,1 horas. La probabilidad es la misma: ha cambiado el coste.

8. Hay varias. Borrar el proyecto: un *commit* guardado fuera. Mandar al modelo algo que no debía salir: no dejarlo en la carpeta. Llenarte el disco escribiendo en `/trabajo`: vigilar el tamaño. Gastar dinero preguntando sin parar: un tope en la cuenta del modelo.
