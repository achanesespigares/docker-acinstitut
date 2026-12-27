---
title: "Actualizar sin parar"
subtitle: ¿Y si la versión nueva está rota?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

En un relevo de guardia, el que llega se pone al lado del que está. Se miran. El nuevo dice «estoy». Y entonces, solo entonces, el otro se va.

Si el nuevo no dice nada, el viejo no se mueve.

## La pregunta

Son las doce de la mañana y la página está llena. Tienes la versión 2.

Con Compose hay unos segundos sin nadie. Con tres copias se pueden cambiar de una en una. Pero ¿cómo sabe Kubernetes que la nueva **sirve**?

## La idea

| En la guardia | Con Kubernetes |
|---|---|
| Entra uno nuevo antes de que salga uno viejo | La actualización **gradual**, *rolling update* |
| «Estoy» | La comprobación de **preparado**, *readiness* |
| Tomarle el pulso cada rato | La comprobación de **vivo**, *liveness* |
| Volver a llamar a los de antes | **`kubectl rollout undo`** |

**Encendido no es preparado.** Si no le dices cómo preguntar, Kubernetes da por bueno lo que solo está encendido.

## Construcción

### 1 · Cambiar una línea

Actualizar es cambiar la imagen del encargo. Se hace en el archivo y se aplica, o con una orden:

```bash
kubectl set image deployment/web web=academia-web:2
```

El Deployment crea **otro grupo** de pods con la imagen nueva. Sube uno, baja uno, y así hasta que no queda ninguno de los viejos. Recuerda los nombres del capítulo 21: el trozo de en medio cambia.

### 2 · Tres versiones, y solo una es buena

Hemos preparado tres versiones nuevas:

- La **2** está bien.
- La **3** tiene una errata en un `import`, y no llega a arrancar.
- La **4** arranca, pero se rompe cada vez que alguien le pregunta algo.

Y las hemos puesto de dos maneras: con el encargo del capítulo 21, tal cual, y con uno que explica cómo comprobar si una copia está preparada.

:::{tip} Predice
Preguntamos veinte veces por segundo mientras se cambia. ¿Qué nota la gente?
:::

```{anywidget} ../widgets/relevo.mjs
{"titulo":"¿Se nota el cambio?","etiqueta":"1 · Seis cambios","idea":"Cada columna es medio segundo, y el color dice quién contestó. El programa tarda dos segundos en cargar.","archivo":"datos/parte5/relevo.json",
"versiones":{"2":"La 2: está bien","3":"La 3: no arranca","4":"La 4: arranca y no contesta"},"maneras":{"sin":"Sin comprobar nada","con":"Comprobando"},
"notas":{
"sin/2":"La versión está bien, y aun así falla un rato. Tarda dos segundos en cargar, y Kubernetes le manda gente **nada más encenderla**. Nadie le ha dicho que pregunte.",
"con/2":"Espera a que cada copia nueva conteste, y entonces quita una vieja. Nadie nota nada.",
"sin/3":"No llega a funcionar nunca, pero Kubernetes la ve encendida un instante y la da por buena. Cuando se cae, ya ha quitado las viejas.",
"con/3":"La primera copia nueva no llega a estar preparada. Kubernetes se para ahí, con las tres viejas atendiendo. **El cambio ha fallado, y nadie se ha enterado.**",
"sin/4":"La peor. Parece sana, no contesta a nadie, y Kubernetes dice que todo ha ido bien: `successfully rolled out`.",
"con/4":"Está en marcha, pero no preparada. No le manda gente, y no quita las viejas. La versión rota no llega a tocar a nadie."}}
```

Las seis veces Kubernetes hizo lo mismo: cambiar de una en una. **Lo que lo salva es la comprobación.** Sin ella, solo rompe la página más despacio.

### 3 · Las dos preguntas

```{literalinclude} ../programas/23/web.yaml
:language: yaml
```

Se parecen, y sirven para cosas distintas:

| | `readinessProbe` | `livenessProbe` |
|---|---|---|
| Pregunta | ¿Puedes atender? | ¿Sigues vivo? |
| Si dice que no | Deja de mandarle gente | Lo **reinicia** |
| Úsala para | Arrancar, y momentos malos | Programas que se quedan colgados |

`preStop` es la despedida. Cuando un pod se va, espera tres segundos antes de cerrar, para que a todo el mundo le dé tiempo a enterarse de que ya no hay que llamarle.

:::{warning} Cuidado con la segunda
Si la comprobación de vivo es muy exigente, un programa que solo va **lento** porque hay mucha gente se reinicia. Entonces hay menos copias, las otras van más lentas, y se reinician también.

También estropea a los que tardan en cargar. Con la de arriba, un programa que necesita 40 segundos **no arranca nunca**: a los 15 sin contestar, lo reinicia. Para eso hay una tercera, `startupProbe`, que le da tiempo al principio.

Ante la duda, pon solo la primera.
:::

### 4 · Volver atrás

La versión 4 está puesta, y la página está caída. No busques el fallo ahora. Vuelve:

```bash
kubectl rollout undo deployment/web
```

Kubernetes guarda los encargos anteriores, así que solo tiene que volver a subir el grupo de antes.

Tres cosas que conviene saber:

- **Cambia el clúster, no tu archivo.** Si `web.yaml` sigue pidiendo la 4, el próximo `kubectl apply` la vuelve a poner. Corrígelo también. Kubernetes avisa de esto al volver.
- **No vuelve solo.** Si un cambio se atasca, pasados diez minutos lo apunta como fallido y ahí lo deja. La página sigue con la versión vieja, y alguien tiene que mirarlo.
- **Hay una orden que espera y te lo dice:** `kubectl rollout status deployment/web`. Si acaba mal, termina con un error. Es la que se pone al final del flujo del capítulo 17.

### 5 · Probarlo en tu ordenador

Los archivos están en [la carpeta `programas/23`](https://github.com/achanesespigares/docker-acinstitut/tree/main/programas/23) del libro. Para tener la versión 2, cambia `VERSION = 1` en `programas/19/web.py`, construye `academia-web:2` y cárgala con `kind load`. Para la 3, escribe mal un `import`.

| Qué quieres | Orden |
|---|---|
| Preguntar sin parar, en otra terminal | `while true; do curl -s -m 2 localhost:8080; sleep 0.1; done` |
| Cambiar de versión | `kubectl set image deployment/web web=academia-web:2` |
| Ver cómo va | `kubectl rollout status deployment/web` |
| Ver los dos grupos | `kubectl get replicasets` |
| Volver atrás | `kubectl rollout undo deployment/web` |

::::{div}
:class: afondo
### 6 · ¿Cuántas a la vez?

Dos números mandan en el relevo. Si no dices nada, los dos son el **25 %**:

| | Qué limita | Cómo redondea |
|---|---|---|
| `maxSurge` | Cuántas puede haber **de más** | Hacia arriba |
| `maxUnavailable` | Cuántas pueden **faltar** | Hacia abajo |

Con tres copias, el 25 % es 0,75. De más, una. De menos, ninguna. Por eso nunca hay más de cuatro ni menos de tres preparadas.

El redondeo no es casual: los dos van hacia el lado prudente.
::::

## Conexiones

- Con $n$ copias, durante el cambio hay como mucho $n + \lceil 0{,}25\,n \rceil$, y preparadas, como poco, $n - \lfloor 0{,}25\,n \rfloor$. Con 10 son 13 y 8. Techo y suelo, cada uno donde protege.
- La comprobación es una prueba, con sus dos errores. Si dice «mal» a una copia sana, tienes menos copias. Si dice «bien» a una rota, tienes la versión 4. Pregunta algo que solo conteste bien si el programa **funciona de verdad**.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"git","ruta":"/capitulos/deshacer","texto":"Volver atrás sin borrar lo que pasó."},
{"libro":"git","ruta":"/capitulos/actions","texto":"Que el cambio lo ponga un flujo, y se pare si va mal."}
]}
```

## La grieta

La imagen es la misma en tu ordenador, en pruebas y en la tienda. La contraseña de la base de datos, no.

¿Dónde se escribe, si hay tres copias en dos máquinas y ninguna es tuya?

## Ejercicios

1. **¿Qué ve la gente?** Hay tres copias de la versión 1, con comprobación. Pones una versión nueva. Di quién atiende al cabo de un minuto: a) la nueva funciona; b) la nueva no arranca; c) la nueva tarda 40 segundos en cargar, y solo tiene `readinessProbe`.

2. **¿Cuál de las dos?** Di si usarías `readinessProbe`, `livenessProbe` o las dos: a) un programa que tarda un minuto en cargar sus datos; b) uno que una vez al mes se queda colgado; c) uno que a ratos no puede atender, porque está rehaciendo un índice.

3. **La comprobación perezosa.** La versión 4 tiene `readinessProbe` en `/salud`, una página que siempre contesta «ok» sin mirar nada. ¿Qué pasa al ponerla? ¿Qué debería mirar?

4. **El viernes.** A las siete de la tarde pones una versión nueva, y la página empieza a fallar. ¿Qué haces primero, buscar el error o volver atrás? ¿Con qué orden? ¿Qué haces el lunes?

5. **«Ha ido bien».** El flujo acaba con `kubectl set image …` y sale en verde. La página está caída. ¿Qué línea falta en el flujo? ¿Basta con eso si el encargo no tiene comprobaciones?

6. **¿Verdadero o falso?**
   - a) Kubernetes vuelve solo a la versión anterior si la nueva falla.
   - b) Durante el cambio conviven las dos versiones.
   - c) Sin comprobaciones, una versión que no arranca puede tirar la página.
   - d) Si `readinessProbe` falla, el pod se reinicia.

::::{div}
:class: afondo
7. **Techo y suelo.** Con el 25 % en los dos números, ¿cuántas copias hay como mucho, y cuántas preparadas como poco, durante el cambio, si $n = 1$, $n = 4$ y $n = 7$?

8. **¿Cuánto tarda?** Cada copia tarda 6 s en estar preparada. Supón que se cambian de $\lceil 0{,}25\,n \rceil$ en $\lceil 0{,}25\,n \rceil$, esperando a cada tanda. ¿Cuánto tarda el cambio con 3, 8 y 40 copias? ¿Qué observas?
::::

## Solucionario

1. a) La nueva. b) La versión 1, con sus tres copias. c) Las dos a la vez. A los 40 segundos entra la primera nueva y se va una vieja, y la siguiente está cargando. Siempre hay tres preparadas.

2. a) La primera. b) La segunda, y mejor también la primera. c) La primera: no está muerto, solo ocupado. Reiniciarlo le haría empezar de nuevo.

3. Lo mismo que sin comprobar: dice «ok», quita las viejas y la página se cae. Debería hacer algo parecido a lo que hace una visita, por ejemplo pedir una página de verdad.

4. Volver atrás: `kubectl rollout undo deployment/web`. El lunes, con calma, buscas el error y añades una prueba para que no vuelva.

5. `kubectl rollout status deployment/web`, que espera y falla si el cambio falla. No basta: con la versión 4 y sin comprobaciones, Kubernetes dijo `successfully rolled out`.

6. a) **Falso.** Se para, pero no vuelve. b) **Verdadero.** Por eso las dos tienen que entenderse con la misma base de datos. c) **Verdadero.** Lo has visto con la 3. d) **Falso.** Solo deja de recibir gente. Lo reinicia la otra.

::::{div}
:class: afondo
7. $n = 1$: 2 y 1. $n = 4$: 5 y 3. $n = 7$: $7 + 2 = 9$ y $7 - 1 = 6$.

8. Con 3, de una en una: 3 tandas, 18 s. Con 8, de dos en dos: 4 tandas, 24 s. Con 40, de diez en diez: 4 tandas, **24 s**. En cuanto $n$ es múltiplo de 4, siempre son cuatro tandas: no depende de cuántas copias tengas. En la práctica va algo más rápido, porque también puede quitar algunas viejas por adelantado.
::::
