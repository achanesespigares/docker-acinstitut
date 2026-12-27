---
title: "Pedir tres copias"
subtitle: ¿Quién repone la que falta?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

En casa pones el termostato a 21 grados. No le dices «enciende la caldera». Le dices **cómo quieres estar**.

Él mira el termómetro. Si hay 19, enciende. Si hay 22, apaga. Y vuelve a mirar. Si alguien abre la ventana, tampoco tienes que avisarle.

## La pregunta

Quieres tres copias de la página, siempre.

Con lo que sabes, harías tres `docker run`. ¿Y a las cuatro de la mañana, cuando se caiga una?

## La idea

| Con el termostato | Con Kubernetes |
|---|---|
| Los 21 grados de la rueda | `replicas: 3` |
| Cada radiador encendido | Un **pod**: tu contenedor, en marcha |
| El termostato | El **Deployment**: el encargado de que haya tres |
| Mirar, comparar y corregir | Lo que hace todo el rato, sin que nadie se lo pida |

**Tú escribes el número. Él cuenta, compara y corrige la diferencia.**

## Construcción

### 1 · El encargo, por escrito

```{literalinclude} ../programas/21/web.yaml
:language: yaml
```

Parece mucho para decir «tres». Pero solo hay tres ideas:

| Trozo | Qué dice |
|---|---|
| `replicas: 3` | Cuántas |
| `template` | Cómo es cada una: qué contenedor, con qué imagen y qué **etiqueta** lleva |
| `selector` | Cómo sabe cuáles son las suyas: las que lleven `app: web` |

La etiqueta sale dos veces porque son dos cosas distintas. En `template` se la pone. En `selector` la busca.

```bash
kubectl apply -f web.yaml
```

### 2 · Intenta que haya dos

Ahora haremos lo posible por estropearlo.

:::{tip} Predice
Activa «Predicción». Antes de cada orden, di cuántos pods **nuevos** habrá después.
:::

```{anywidget} ../widgets/copias.mjs
{"titulo":"¿Cuántas quedan?","etiqueta":"1 · Tú contra el encargado","idea":"Cada tarjeta es un pod, con las últimas letras de su nombre. Es lo que había cuando todo se quedó quieto.","archivo":"datos/parte5/copias.json",
"notas":[
"Dos máquinas, y nada en ellas.",
"Pides tres, y aparecen tres. No has dicho en qué máquina: lo decide el que reparte.",
"Borras una. El encargado cuenta dos, compara con tres y crea **otra nueva**, con otro nombre. No ha resucitado la que has borrado.",
"Esta vez se cae el programa, no el pod. El pod es el mismo, con el mismo nombre. Solo se ha vuelto a arrancar el contenedor de dentro.",
"Cambias la rueda a 5. Faltan dos, y las crea.",
"La cambias a 2. Sobran tres, y las quita. Es la misma cuenta, con otro signo.",
"Las borras **todas**. Da igual: vuelve a haber dos, y son nuevas.",
"Así sí. No borras las copias: borras **el encargo**. Ya nadie quiere que haya ninguna.",
"Este pod lo has creado tú a mano, sin encargado.",
"Lo borras, y no vuelve. Nadie había pedido que existiera."]}
```

De aquí salen dos reglas que ahorran muchos disgustos:

- **No se crean pods sueltos.** Se pide un Deployment, aunque sea con una copia. Es lo que hace que vuelva.
- **Para quitarlos se borra el Deployment.** Borrar los pods solo consigue que nazcan otros.

### 3 · Cómo leer el nombre

Los pods tienen nombres raros, pero no son al azar del todo: `web-7f6bc6ffc7-7wpnc`.

| Trozo | Qué es |
|---|---|
| `web` | El Deployment |
| `7f6bc6ffc7` | La **versión del encargo**. Si cambias la imagen, cambia |
| `7wpnc` | Este pod, y ningún otro |

Cuando veas pods con dos trozos de en medio distintos, es que hay dos versiones conviviendo. Lo usarás en el capítulo 23.

### 4 · Cuando no arranca

Casi siempre es una de estas dos cosas. Se ven en la columna `STATUS`:

| Estado | Qué ha pasado | Dónde se lee el porqué |
|---|---|---|
| `ErrImagePull` o `ImagePullBackOff` | No encuentra la imagen. Falta un `kind load`, o el nombre está mal | `kubectl describe pod web-…`, al final |
| `Error` o `CrashLoopBackOff`, y `RESTARTS` no para de subir | La encuentra, arranca y se cae. La vuelve a arrancar, y se cae otra vez | `kubectl logs web-…` |

Las hemos provocado las dos. Para la segunda usamos una versión con una errata en un `import`. Los registros lo decían en la última línea: `ModuleNotFoundError: No module named 'soket'`.

*BackOff* quiere decir que **espera cada vez más** entre un intento y otro. En un minuto la arrancó cuatro veces, y cada espera fue más larga que la anterior. Ya lo hacías tú en el capítulo 14.

### 5 · Probarlo en tu ordenador

El encargo está en [la carpeta `programas/21`](https://github.com/achanesespigares/docker-acinstitut/tree/main/programas/21) del libro. Hacen falta el clúster del capítulo anterior y la imagen `academia-web:1`, cargada.

| Qué quieres | Orden |
|---|---|
| Hacer el encargo | `kubectl apply -f web.yaml` |
| Ver las copias, y en qué máquina | `kubectl get pods -o wide` |
| Quedarte mirando los cambios | `kubectl get pods --watch` |
| Cambiar el número | `kubectl scale deployment/web --replicas=5` |
| Saber qué le pasa a una | `kubectl describe pod web-…` |
| Retirar el encargo | `kubectl delete deployment web` |

Pon `--watch` en una terminal y borra pods en otra. Verás nacer el nuevo casi a la vez que se va el viejo.

::::{div}
:class: afondo
### 6 · El castigado

Una de las tres copias hace cosas raras, y quieres estudiarla sin que atienda a nadie. Si la borras, pierdes la prueba. Cámbiale la etiqueta:

```bash
kubectl label pod web-7f6bc6ffc7-6vx9r app=castigado --overwrite
```

El encargado cuenta las que llevan `app: web`, y le salen dos. Crea otra. Ahora hay **cuatro** pods: tres que atienden, y uno apartado, en marcha, para mirarlo con calma.

Para saber cuáles son las suyas, mira las etiquetas. El trozo de en medio del nombre también es una, y por eso no mezcla los de dos versiones.
::::

## Conexiones

- Es un bucle de control. Hay un valor deseado, $r$, uno medido, $y$, y un error, $e = r - y$. Si $e > 0$, crea; si $e < 0$, quita; si $e = 0$, no hace nada. El sistema se queda quieto justo cuando lo real coincide con lo pedido: un **punto fijo**.
- `kubectl apply` es idempotente, como `docker compose up`. Los dos parten de lo mismo: un archivo que dice cómo tiene que quedar.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"frontend","ruta":"/capitulos/estado","texto":"La misma idea en una página: dices el estado, y se pinta solo."},
{"libro":"go","ruta":"/capitulos/planificador","texto":"Repartir trabajo entre los que hay."}
]}
```

## La grieta

Cada copia que nace tiene otro nombre y **otra dirección**.

La web quiere preguntar algo a `notas`. Hay tres, y ninguna es la de hace un rato. ¿A cuál llama?

## Ejercicios

1. **¿Qué hará?** Hay `replicas: 3` y tres pods en marcha. Di cuántos crea o quita: a) se apaga la máquina con dos de ellos, y pasa un buen rato; b) cambias a `replicas: 1`; c) a uno de los pods le cambias la etiqueta `app`; d) repites `kubectl apply` sin cambiar nada.

2. **¿El mismo o otro?** Un pod se llama `web-7f6bc6ffc7-c6llt`. Di si después sigue siendo el mismo: a) el programa falla y se reinicia; b) lo borras; c) cambias la imagen del Deployment.

3. **No se dejan borrar.** Un compañero borra los pods de `web` una y otra vez, y siempre vuelven. Está a punto de borrar el clúster. ¿Qué le dices?

4. **Dos palabras.** Di qué orden ejecutarías primero y qué esperas encontrar: a) `ImagePullBackOff`; b) `CrashLoopBackOff`.

5. **Encuentra el error.** Este trozo no funciona. ¿Por qué?

   ```yaml
   spec:
     replicas: 2
     selector:
       matchLabels:
         app: notas
     template:
       metadata:
         labels:
           app: web
   ```

6. **¿Verdadero o falso?**
   - a) Cuando borras un pod, Kubernetes arranca otra vez ese mismo pod.
   - b) Un pod creado con `kubectl run` se repone si lo borras.
   - c) `RESTARTS` cuenta las veces que se ha reiniciado el contenedor de ese pod.
   - d) Tú decides en qué máquina va cada copia.

::::{div}
:class: afondo
7. **El termostato nervioso.** El encargado tarda un segundo en contar, y un pod tarda dos en aparecer. Si creara uno nuevo cada vez que cuenta y le faltan, ¿cuántos crearía de más al faltar uno? ¿Cómo se evita?

8. **El castigado, al revés.** Tienes el pod castigado y tres sanos. Le devuelves la etiqueta `app=web`. ¿Cuántos habrá? ¿Puedes asegurar cuál desaparece?
::::

## Solucionario

1. a) Crea dos, en la otra máquina. b) Quita dos. c) Crea uno: para él, ese ya no es de los suyos. d) Nada.

2. a) El mismo: solo se reinicia el contenedor de dentro. b) Otro. c) Otro, y además cambia el trozo de en medio.

3. Que borre el encargo, y no las copias: `kubectl delete deployment web`.

4. a) `kubectl describe pod`: al final dice qué imagen ha buscado y por qué no la tiene. b) `kubectl logs`: lo último que dijo el programa antes de caerse.

5. El Deployment busca pods con `app: notas`, y los crea con `app: web`. No encontraría nunca los suyos. Kubernetes lo comprueba al aplicarlo, y lo rechaza.

6. a) **Falso.** Crea otro. b) **Falso.** No tiene quien lo reponga. c) **Verdadero.** d) **Falso.** Lo decide el que reparte, aunque se le pueden dar pistas.

::::{div}
:class: afondo
7. Al primer segundo falta uno, y crea uno. Al siguiente todavía no se ve, y crearía otro: **uno de más**, por lo menos. Se evita contando también los que ya ha pedido y aún no han llegado. Es lo que hace Kubernetes: un pod en `Pending` ya cuenta.

8. Tres. Al volver la etiqueta cuenta cuatro, y le sobra uno. No puedes asegurarlo: elige él, con sus propias reglas, y suele quitar antes los que no están listos y los más nuevos.
::::
