---
title: "Una dirección que no cambia"
subtitle: ¿Con cuál de las tres hablo?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

Para pedir un taxi no llamas a un taxista. Llamas a la emisora.

El número es siempre el mismo. Los taxis cambian: uno acaba el turno, otro está lleno, otro ha pinchado. Tú no te enteras. Te mandan uno de los que están libres.

## La pregunta

Hay tres copias de la página, en dos máquinas. Cada una tiene su dirección, y la pierde al morir.

¿Qué dirección le das a quien quiere entrar?

## La idea

| Con los taxis | Con Kubernetes |
|---|---|
| El número de la emisora | Un **servicio**, *Service*: un nombre y una dirección que no cambian |
| Los taxis de hoy | Los pods, que van y vienen |
| «Los que llevan nuestra pegatina» | El `selector`: los que tengan esa etiqueta |
| El que está libre | Uno de los que están **listos** |

**Nunca hables con un pod. Habla con su servicio.**

## Construcción

### 1 · Las direcciones se pierden

Apuntamos las direcciones, borramos los tres pods y miramos otra vez:

| | Antes | Después |
|---|---|---|
| El servicio `web` | `10.96.114.88` | `10.96.114.88` |
| Un pod | `10.244.2.46` | `10.244.1.43` |
| Otro | `10.244.1.41` | `10.244.1.42` |
| Otro | `10.244.2.45` | `10.244.2.47` |

Quien se hubiera apuntado la de un pod estaría llamando a nadie. El servicio, además, tiene **nombre**: dentro del clúster basta con `http://web`.

### 2 · Pedirlo

```{literalinclude} ../programas/22/servicio.yaml
:language: yaml
```

| Trozo | Qué dice |
|---|---|
| `selector` | A quién reparte: a los pods con `app: web` |
| `port: 80` | El puerto del servicio |
| `targetPort: 8000` | El puerto donde escucha el programa |
| `type: NodePort` y `nodePort: 30080` | Que se pueda entrar también desde fuera, por ese puerto de cualquier máquina |

Fíjate en que no nombra al Deployment. **Lo único que une las dos cosas es la etiqueta.**

### 3 · ¿A quién le toca?

:::{tip} Predice
Hay tres copias. ¿Irán por turnos, una, dos, tres, una, dos, tres?
:::

```{anywidget} ../widgets/reparto.mjs
{"titulo":"¿Quién contesta?","etiqueta":"1 · 300 peticiones","idea":"Son las respuestas de verdad, en el orden en que llegaron. Cada rayita es una petición.","archivo":"datos/parte5/direccion.json","series":{"reparto":"Por el servicio"},
"nota":"Más o menos un tercio cada una, pero **no por turnos: al azar**. Busca en las rayitas trozos seguidos del mismo color. No es un fallo: es lo que hace el azar."}
```

Por eso el programa no puede guardar nada importante en su memoria. La petición siguiente de la misma persona puede ir a otra copia.

Un detalle: lo que se reparte son las **conexiones**. Aquí abrimos una nueva cada vez. Un navegador que deja la suya abierta sigue un rato con la misma copia.

### 4 · ¿Desde dónde?

Hay cuatro maneras de llamar, y tres sitios desde los que hacerlo. Uno es otro **espacio de nombres**, *namespace*: un cajón aparte dentro del mismo clúster, para no mezclar proyectos.

:::{tip} Predice
Doce combinaciones. ¿Contesta?
:::

```{anywidget} ../widgets/prueba.mjs
{"titulo":"¿Contesta?","etiqueta":"2 · Doce llamadas","idea":"El servicio se llama `web` y está en el cajón `default`. El puerto 8080 de tu ordenador lo abrimos al crear el clúster.","archivo":"datos/parte5/direccion.json","motor":"kubernetes",
"ejes":[{"nombre":"Llamas desde","opciones":{"mismo":"Un pod del mismo cajón","otro":"Un pod de otro cajón","tu":"Tu ordenador"}},{"nombre":"Y marcas","opciones":{"ip":"La dirección de un pod","corto":"`http://web`","largo":"`http://web.default`","puerto":"`localhost:8080`"}}],
"tramos":["Sabe quién es","Llega hasta él"],"pregunta":"¿Contesta la página?","si":"Contesta","no":"No contesta",
"casos":[
["tu/ip",1,"La red de los pods está dentro del clúster. Desde tu ordenador no hay camino."],
["*/ip",null,"Funciona, hoy. Dentro del clúster cualquier pod llega a cualquier otro, también a los de otro cajón. Pero esa dirección se perderá cuando muera."],
["mismo/corto",null,"La manera normal. Dentro del mismo cajón basta con el nombre."],
["otro/corto",0,"En su cajón no hay nadie que se llame `web`. Los nombres cortos solo valen en casa."],
["otro/largo",null,"Con el apellido, el nombre del cajón, ya sabe a cuál te refieres."],
["mismo/largo",null,"El nombre completo vale desde cualquier sitio del clúster."],
["tu/puerto",null,"Ese puerto lleva al 30080 de la máquina que manda, y de ahí al servicio. Es el camino de `NodePort`."],
["*/puerto",1,"Dentro de un pod, `localhost` es **ese pod**. Ya te pasó en el capítulo 11."],
["tu/*",0,"Esos nombres solo los conoce la agenda del clúster. Tu ordenador pregunta en internet, y allí nadie sabe quién es."]]}
```

### 5 · Cuando no contesta nadie

El fallo más corriente es una errata en el `selector`. Escribimos `wed` en vez de `web`. No sale ningún error al aplicarlo: el servicio existe, y tiene su dirección. Pero al llamar:

```text
wget: can't connect to remote host (10.96.114.88): Connection refused
```

La pista está en la lista de a quién reparte:

```bash
kubectl get endpointslices -l kubernetes.io/service-name=web
```

Si en `ENDPOINTS` sale `<unset>`, no hay ningún pod con esa etiqueta, o ninguno está listo. **Es lo primero que hay que mirar.**

### 6 · Tres maneras de abrirlo

| `type` | Quién puede entrar | Cuándo |
|---|---|---|
| `ClusterIP`, el de siempre si no dices nada | Solo desde dentro | Una base de datos, un programa interno |
| `NodePort` | Quien llegue a una de las máquinas | Pruebas, como aquí |
| `LoadBalancer` | Todo el mundo, por una dirección pública | En la nube: la pone tu proveedor |

En kind no hay proveedor. Si pides un `LoadBalancer`, se queda esperando para siempre: `EXTERNAL-IP` pone `<pending>`. No es un error. Es que no hay nadie que lo atienda. El capítulo 25 pone a alguien.

### 7 · Probarlo en tu ordenador

El servicio está en [la carpeta `programas/22`](https://github.com/achanesespigares/docker-acinstitut/tree/main/programas/22) del libro.

| Qué quieres | Orden |
|---|---|
| Crear el servicio | `kubectl apply -f servicio.yaml` |
| Ver su dirección | `kubectl get service web` |
| Ver a quién reparte | `kubectl get endpointslices` |
| Llamar desde fuera | `curl http://localhost:8080`, varias veces |
| Llamar desde dentro | `kubectl run curioso --rm -it --image=alpine -- sh` |

Dentro del último, prueba `wget -qO- http://web`. Mira quién contesta, y repite.

::::{div}
:class: afondo
### 8 · Un atajo que engaña

Para echar un vistazo rápido hay una orden que no necesita abrir puertos:

```bash
kubectl port-forward service/web 9090:80
```

Pone el servicio en `localhost:9090`. Hicimos 30 peticiones por ahí, y contestó **siempre la misma copia**, las 30 veces. Aunque escribas `service/web`, el atajo elige un pod al empezar y se queda con él. Si ese pod muere, se corta.

Va bien para mirar algo un momento. No sirve para comprobar si el reparto funciona.
::::

## Conexiones

- Con 300 peticiones y tres copias, las de una copia siguen una **binomial** con $n = 300$ y $p = \frac13$. La media es 100, y la desviación típica, $\sqrt{300 \cdot \frac13 \cdot \frac23} \approx 8{,}2$. Salieron 109, 101 y 90: dentro de lo que se espera.
- Es la agenda del capítulo 11, con una diferencia. Allí un nombre llevaba a un contenedor. Aquí lleva a un grupo que cambia.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"ciberseguridad","ruta":"/capitulos/abrir","texto":"Cómo un nombre se convierte en una dirección."},
{"libro":"ciberseguridad","ruta":"/capitulos/puertas","texto":"Qué abres cuando abres un puerto."}
]}
```

## La grieta

El servicio manda gente a los pods que están **listos**. Pero ¿quién decide que uno está listo?

Vas a poner una versión nueva con la página llena. Y la nueva, sin que lo sepas, está rota.

## Ejercicios

1. **¿Qué marcas?** Di qué dirección usarías: a) la web, para hablar con el servicio `db` del mismo cajón; b) un programa del cajón `pruebas`, para hablar con el `web` de `default`; c) tú, desde el navegador.

2. **El teléfono apuntado.** Un programa guarda en un ajuste la dirección `10.244.2.46`, y funciona dos semanas. Un lunes deja de funcionar. ¿Qué ha pasado? ¿Qué tenía que haber escrito?

3. **Dos puertos.** En `servicio.yaml` cambias `targetPort: 8000` por `targetPort: 80`. ¿Se aplica sin errores? ¿Contesta? ¿Por qué?

4. **La sesión que se pierde.** Una web guarda en memoria quién ha entrado. Con una copia va bien. Con tres, la gente tiene que entrar a cada rato. Si las peticiones se reparten al azar, ¿qué parte irá a la copia donde entraste?

5. **¿Quién falla?** `curl localhost:8080` no contesta. `kubectl get pods` enseña tres pods en `Running`, y `kubectl get endpointslices` enseña `<unset>`. ¿Qué dos cosas pueden ser?

6. **¿Verdadero o falso?**
   - a) El servicio reparte por turnos estrictos.
   - b) Si borras los pods, el servicio cambia de dirección.
   - c) Un servicio puede existir sin ningún pod detrás.
   - d) `ClusterIP` es el tipo adecuado para una base de datos.

::::{div}
:class: afondo
7. **¿Es raro?** En 300 peticiones, a una copia le tocan 125. Con media 100 y desviación típica 8,2, ¿a cuántas desviaciones está? ¿Sospecharías? ¿Y si le tocan 110?

8. **Todas a la misma.** Con tres copias al azar, ¿qué probabilidad hay de que 5 peticiones seguidas vayan a la misma copia? En 300 peticiones hay 296 grupos de 5 seguidas. ¿Cuántas veces esperas verlo?
::::

## Solucionario

1. a) `db`, y su puerto. b) `web.default`. c) `localhost:8080`, el puerto que abrimos al crear el clúster.

2. Era la dirección de un pod, y el pod ya no existe: se cayó la máquina, o alguien actualizó. Tenía que haber escrito el nombre del servicio.

3. Se aplica sin errores, y no contesta. El servicio llama al puerto 80 del pod, y ahí no escucha nadie: el programa está en el 8000.

4. Una de cada tres. Dos de cada tres veces irás a una copia que no te conoce. Hay que guardarlo fuera: en una base de datos.

5. Que el `selector` no coincida con la etiqueta de los pods, o que ninguno esté listo. En `kubectl get pods`, `READY` pondría `0/1`.

6. a) **Falso.** Aquí ha sido al azar. b) **Falso.** Es justo lo que no cambia. c) **Verdadero.** No contesta nadie, pero existe. d) **Verdadero.** Nadie de fuera tiene que llegar a ella.

::::{div}
:class: afondo
7. $\dfrac{125 - 100}{8{,}2} \approx 3$ desviaciones. Pasa unas dos o tres veces de cada mil: miraría si las otras copias están sanas. Con 110 son 1,2 desviaciones, y es de lo más normal.

8. La primera va a cualquiera, y las otras cuatro tienen que repetir: $\left(\frac13\right)^4 = \frac{1}{81}$. En 296 grupos esperas verlo $\frac{296}{81} \approx 3{,}7$ veces. Verlo no significa que el reparto esté mal.
::::
