---
title: "La academia, en Kubernetes"
subtitle: ¿Aguanta si apago una parte?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

En un teatro, cada actor tiene un suplente. Si uno se pone enfermo, sale el otro, y la función sigue.

El teatro tiene una sola persona con las llaves. Un día no puede venir. Hay doce actores en la calle, todos sanos, con sus suplentes.

## La pregunta

La academia del capítulo anterior cabe en un ordenador. Ahora la ponemos en el clúster: una máquina que manda, dos que trabajan y tres copias de la web.

Vamos a apagar cosas. ¿Qué se nota? ¿Y habrá valido la pena?

## La idea

| En el teatro | En la academia |
|---|---|
| Los actores | Las copias de la web. Da igual cuál salga |
| Los suplentes | Las otras dos |
| La persona de las llaves | La base de datos. Solo hay una, y tiene **sus** datos |
| ¿Hay función esta noche? | Lo decide la pieza que no tiene suplente |

**Un sistema aguanta lo que aguante su pieza sin repetir.**

## Construcción

### 1 · De un idioma al otro

La carpeta es la misma, y la imagen, también. Solo cambia la hoja. Casi todo tiene su pareja:

| En `compose.yaml` | En Kubernetes | Dónde lo viste |
|---|---|---|
| El servicio `web` | Un Deployment, y un Service para llegar a él | 21 y 22 |
| `ports` | El `nodePort` del Service | 22 |
| `volumes: datos` | Una reclamación de disco | 24 |
| `./base:/docker-…` | Un ConfigMap con los cuatro archivos | 24 |
| `secrets` | Un Secret | 24 |
| `healthcheck` y `depends_on` | Las comprobaciones de cada pod | 23 |
| `restart: unless-stopped` | No se escribe: es lo que hace siempre | 21 |
| `mem_limit` | `resources.limits.memory` | 16 |
| `read_only`, `cap_drop` | `securityContext` | 16 |
| `internal: true` | No tiene pareja directa. Hace falta una regla de red aparte | |

### 2 · Todo de una vez

Con Compose bastaba una orden. Aquí también se puede. Este archivo dice de qué se compone la academia:

```{literalinclude} ../programas/26/kustomization.yaml
:language: yaml
```

Se llama **Kustomize**, y viene dentro de `kubectl`. Las dos últimas partes son **generadores**: hacen el ConfigMap y el Secret a partir de tus archivos, y no hay que copiar nada dentro de un YAML.

```text
$ kubectl apply -k .
configmap/base-gf6chhdtbm created
secret/clave-m5c7dg6g5b created
service/db created
service/web created
persistentvolumeclaim/datos created
deployment.apps/db created
deployment.apps/web created
```

A los 10 segundos estaba en marcha. Fíjate en los dos primeros nombres: llevan detrás unas letras que **salen del contenido**. Si cambias un archivo, cambia el nombre, y Kubernetes renueva los pods que lo usan. Es la solución al problema del capítulo 24, donde un ajuste nuevo no llegaba hasta reiniciar.

### 3 · Tres preguntas distintas

```{literalinclude} ../programas/26/k8s/web.yaml
:language: yaml
```

Es largo, pero casi todo lo has visto ya, aquí o en Compose. Lo nuevo:

- **`topologySpreadConstraints`** pide que las copias se repartan entre las máquinas. Tres copias en la misma no sirven de mucho.
- **`startupProbe`** es la tercera comprobación, la que se nombraba en el capítulo 23. Solo pregunta al arrancar.
- **`securityContext`** son las vallas del capítulo 16, con otro nombre.
- **`subPath`** pone un archivo suelto donde lo busca el programa, y no una carpeta.

Y cada comprobación pregunta una cosa distinta. `/viva` contesta si el programa funciona. `/lista` entra en la base de datos y cuenta los alumnos.

| Cuándo | Qué pregunta | Por qué |
|---|---|---|
| Al arrancar | `/lista` | No sirve de nada una web que no llega a la base |
| Todo el rato, para mandarle gente | `/viva` | Si la base se cae, que siga en pie y lo explique |
| Todo el rato, para reiniciarla | `/viva` | Reiniciar la web no arregla la base |

Aquí no hay `depends_on`. Las dos piezas arrancan a la vez, y la web pregunta cada segundo hasta que la base contesta.

### 4 · Apagar una parte

La misma academia, con Compose en un ordenador y con Kubernetes en el clúster. Pedimos el boletín de Nora diez veces por segundo.

:::{tip} Predice
Kubernetes tiene tres copias de la web y **una** de la base. ¿En qué accidentes gana? ¿Gana en todos?
:::

```{anywidget} ../widgets/caidas.mjs
{"titulo":"¿Se ve el boletín?","etiqueta":"1 · Ocho accidentes","idea":"Cada columna es medio segundo. Cuenta como bueno si llega el boletín con sus notas.","archivo":"datos/parte6/caidas.json",
"sistemas":{"compose":"Compose","kubernetes":"Kubernetes"},
"accidentes":{"web":"Se cae una web","base":"Se cae la base de datos","version":"Pones una versión nueva","apagar":"Se apaga la máquina de la base, 20 segundos"},
"notas":{
"compose/web":["rato","Solo hay una web. Menos de un segundo después está otra vez en pie."],
"compose/base":["rato","Medio segundo. La web sigue ahí, y mientras tanto explica lo que pasa."],
"compose/version":["rato","Menos de un segundo. Con Compose, cambiar de versión siempre tiene un hueco, aunque sea pequeño."],
"compose/apagar":["rato","Es el único ordenador, así que se apaga todo. Vuelve en cuanto se enciende."],
"kubernetes/web":["rato","Se pierden cuatro peticiones, las que atendía esa copia. Las otras dos siguen."],
"kubernetes/base":["rato","Tres webs en pie, y ninguna puede enseñar el boletín. **Las copias de la web no ayudan a la base.**"],
"kubernetes/version":["nada","Aquí sí. Se cambian de una en una, y nadie nota nada."],
"kubernetes/apagar":["rato","¡Tarda más que Compose! La base no se puede ir a otra máquina, porque su disco está en esa. Hay que esperar a que vuelva, y volver cuesta más: arrancan Kubernetes, la red y la base."]}}
```

En los ocho casos la nota de Nora seguía allí al terminar. Eso lo consigue el disco reclamado, no las copias.

### 5 · ¿Ha valido la pena?

Para **esta** academia, no. Mira los números:

| | Compose | Kubernetes |
|---|---|---|
| Se cae una web | 0,7 s | Cuatro peticiones sueltas |
| Se cae la base | 0,4 s | 1,4 s |
| Versión nueva | 0,7 s | Nada |
| Se apaga la máquina de la base | 21 s | 34 s |
| Memoria, además de la de Docker | Nada | 1 GB |

Kubernetes gana donde hay copias, y pierde donde no las hay. Para que gane en todo hay que repetir también la base de datos, y eso no se consigue escribiendo un 3: hacen falta varias Postgres que se copien entre ellas y se pongan de acuerdo en quién manda. Hay dos caminos:

- **Que la lleve otro.** Los proveedores de la nube alquilan bases de datos ya repetidas. Es lo que hace mucha gente.
- **Un operador**: un programa para el clúster que sabe cuidar Postgres. Es el siguiente paso si quieres seguir aprendiendo.

Y si un día la academia tiene diez mil alumnos y diez personas cambiándola cada día, la web ya está preparada. **La imagen es la misma.** Eso es lo que te llevas de este libro.

### 6 · Probarlo en tu ordenador

Necesitas el clúster del capítulo 20 y la carpeta `academia` del capítulo 26, con tu `clave.txt`. Si tienes la academia abierta con Compose, párala antes: usan el mismo puerto.

| Qué quieres | Orden |
|---|---|
| Construir la web y llevarla al clúster | `docker build -t academia:1 web` y `kind load docker-image academia:1 --name academia` |
| Ponerla en marcha | `kubectl apply -k .` |
| Esperar a que esté | `kubectl rollout status deployment/web` |
| Abrirla | <http://localhost:8080> |
| Ver dónde ha caído cada pieza | `kubectl get pods -o wide` |
| Ver el YAML que genera, sin aplicarlo | `kubectl kustomize .` |
| Guardar una copia | `kubectl exec deploy/db -- pg_dump -U postgres --clean --if-exists academia > copia.sql` |
| Recuperarla | `kubectl exec -i deploy/db -- psql -q -U postgres academia < copia.sql` |
| Quitarla, **con sus datos** | `kubectl delete -k .` |

Haz la copia antes de la última: borra también el disco reclamado. La hemos hecho, lo hemos quitado todo, lo hemos vuelto a poner, y el 7,28 de Nora ha vuelto.

Recarga la página unas cuantas veces y mira la última línea: «te atiende…». Cambia el nombre, y el boletín es el mismo.

::::{div}
:class: afondo
### 7 · ¿Y si `/viva` y `/lista` fueran la misma?

Parece más seguro que la comprobación de preparado pregunte también por la base. Lo hemos probado de las dos maneras. Con la academia en marcha, paramos la base y abrimos el boletín:

| La comprobación pregunta | Qué ve la gente |
|---|---|
| `/viva` | «La base de datos no contesta. Prueba otra vez en unos segundos.» |
| `/lista` | Nada. La página no se abre |

Con `/lista`, las tres copias dicen a la vez que no están preparadas, y Kubernetes deja de mandarles gente. Un fallo de la base se ha convertido en un fallo de todo.

La regla: que cada pieza conteste **por ella misma**, y no por las que necesita.
::::

## Conexiones

- Las copias están **en paralelo**: basta con que una funcione. La web y la base están **en serie**: hacen falta las dos. Si cada copia de la web está disponible una parte $w$ del tiempo, y la base, una parte $b$, la academia lo está $\left(1 - (1-w)^3\right) \cdot b$. Eso **nunca pasa de $b$**, por muchas copias de la web que pongas.
- Es la cadena y su eslabón más débil, con números.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"sql","ruta":"/capitulos/proyecto-academia","texto":"La base de datos que hay detrás, desde cero."},
{"libro":"ciberseguridad","ruta":"/capitulos/copias","texto":"Lo que protege de verdad los datos: las copias."},
{"libro":"git","ruta":"/capitulos/actions","texto":"Que todo esto lo haga un flujo al guardar un cambio."}
]}
```

## La grieta

Aquí se acaba el libro, y te queda un programa que no pregunta quién eres.

Lo siguiente no va de contenedores: usuarios, permisos, copias y avisos. Lo que ya sabes es **dónde** poner cada cosa. Vuelve al capítulo 1, y mira la frase con la que empezó todo: «en mi ordenador funciona». Ahora sabes qué contestar.

## Ejercicios

1. **¿Quién se encarga?** Di qué objeto de Kubernetes hace cada cosa: a) que haya tres webs; b) que la web encuentre a la base por el nombre `db`; c) que las notas sigan ahí al borrar el pod de la base; d) que la web reciba la contraseña.

2. **Más copias.** La academia va lenta los lunes. Alguien pasa la web de 3 copias a 30, y va peor. ¿Qué puede estar pasando?

3. **La clave nueva, otra vez.** Cambias `clave.txt` y haces `kubectl apply -k .`. Al cabo de un rato hay tres webs viejas atendiendo y una nueva que no llega a estar preparada. Y la página funciona. Explica las tres cosas: por qué hay pods nuevos, por qué la web nueva no llega a estar preparada y por qué la página sigue funcionando.

4. **Antes del examen.** Mañana hay que apagar una máquina para cambiarle el disco. Es la que tiene la base de datos. ¿Qué haces antes? ¿Y si fuera la otra?

5. **La reunión.** «Lo pasamos a Kubernetes y así no se cae nunca». Con la tabla del apartado 5 delante, contesta en tres frases.

6. **¿Verdadero o falso?**
   - a) La imagen de la web es distinta en Compose y en Kubernetes.
   - b) Con tres copias de la web, la academia aguanta que se caiga la base.
   - c) `kubectl apply -k .`, repetido sin cambiar nada, no toca nada.
   - d) Poner `replicas: 3` en la base la haría más segura.

::::{div}
:class: afondo
7. **El eslabón.** Cada copia de la web está disponible el 99 % del tiempo, y la base, también. Calcula la disponibilidad de la academia con una web, con tres y con diez. ¿Cuántas horas al año está cerrada en cada caso? ¿Qué cambiarías?

8. **Diseña tú.** Tienes que poner en marcha el programa de una biblioteca pequeña, con un solo ordenador y sin nadie que lo cuide. Elige entre Compose y Kubernetes, y escribe las cinco líneas que no pueden faltar en el archivo. Di qué accidente cubre cada una.
::::

## Solucionario

1. a) El Deployment `web`. b) El Service `db`. c) La reclamación `datos`. d) El Secret, montado como archivo.

2. Que el problema esté en la base de datos. Treinta webs le preguntan a la vez, y sigue habiendo una. Antes de poner copias hay que saber **qué** pieza va lenta.

3. Hay pods nuevos porque el Secret ha cambiado de nombre, y Kubernetes renueva lo que lo usa. La nueva no llega a estar preparada porque Postgres guardó la contraseña en el disco la primera vez, y sigue con la vieja: `/lista` falla. Y la página funciona porque no se quita ninguna web vieja hasta que la nueva está preparada. Falta cambiar la contraseña dentro, con `ALTER ROLE`.

4. Una copia de los datos, y recuperarla en otro sitio para comprobar que sirve. Y avisar: la academia estará cerrada mientras tanto. Si es la otra máquina, casi nada: las copias de la web que estén allí se repondrán en la que queda.

5. Por ejemplo: «Las actualizaciones no se notarán, y eso es bueno. Pero la base de datos sigue siendo una, y si se apaga su máquina, estaremos cerrados igual, o más rato. Si queremos que no se caiga, lo primero es repetir la base, no la web».

6. a) **Falso.** Es la misma. b) **Falso.** Sin base no hay boletines. c) **Verdadero.** Contesta `unchanged` en todo. d) **Falso.** Tres Postgres sobre el mismo disco lo estropean, y sobre discos distintos son tres academias distintas.

::::{div}
:class: afondo
7. Con una, $0{,}99 \cdot 0{,}99 = 0{,}9801$: unas 174 horas al año. Con tres, $0{,}999999 \cdot 0{,}99 \approx 0{,}99$: unas 88. Con diez, las mismas 88. De la tercera en adelante no se gana nada: hay que mejorar la base.

8. Compose. Por ejemplo: `restart: unless-stopped`, para que vuelva si se cae o si se apaga el ordenador; un volumen con nombre, para que los datos sobrevivan; `127.0.0.1:` en el puerto, para que no entre cualquiera; la clave en un archivo, para que no acabe en el repositorio; y `condition: service_healthy`, para que arranque en orden. Y una cosa que no va en el archivo: una copia, fuera, que alguien haya recuperado alguna vez.
::::
