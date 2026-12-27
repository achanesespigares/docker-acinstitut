---
title: "Ajustes, secretos y datos"
subtitle: ¿Un «Secret» es secreto?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

:::{note} Un capítulo A fondo
Este capítulo entero es «A fondo». Si vas por la ruta base, puedes saltar al siguiente sin perderte nada. Quédate con una frase: **un Secret no está cifrado, y lo que un pod escribe se pierde si no lo has pedido aparte**.
:::

## Punto de partida

De pequeño escribías mensajes del revés, para que no los leyera tu hermana.

*anugal al a somaV*. Parecía un código. Tardó cuatro segundos.

## La pregunta

Kubernetes tiene una cosa que se llama **Secret**. La abres, y dentro pone `YXp1bC00Mi1pbnZlbnRhZGE=`.

No se entiende nada. ¿Está a salvo?

## La idea

| Con Docker | Con Kubernetes |
|---|---|
| Un ajuste, con `-e` o en un archivo | Un **ConfigMap** |
| Un secreto, en un archivo montado | Un **Secret** |
| Un volumen con nombre | Una **reclamación**, *PersistentVolumeClaim* |
| La carpeta del contenedor | Lo mismo, y dura todavía menos |

**Un Secret está aparte, no cifrado.** Sirve para decidir quién puede pedirlo. No sirve para esconderlo de quien ya puede.

## Construcción

### 1 · Los ajustes, fuera del encargo

```{literalinclude} ../programas/24/ajustes.yaml
:language: yaml
```

Un pod puede recibir un ajuste de dos maneras: como variable de entorno, o como un archivo en una carpeta. Le hemos dado `CORTE` de las dos, a la vez, y luego lo hemos cambiado de 5 a 7.

:::{tip} Predice
El pod sigue en marcha. ¿Se entera del cambio? ¿Por las dos vías?
:::

| Cómo lo recibe | Se entera |
|---|---|
| Archivo | Sí, **a los 66 segundos** |
| Variable | No. Sigue en 5 hasta que se reinicia |

Las variables se dan al arrancar, y ahí se quedan. El archivo se actualiza solo, pero sin prisa: puede tardar más de un minuto. Y el programa tiene que volver a leerlo.

Lo más claro es cambiar el ajuste y pedir pods nuevos:

```bash
kubectl rollout restart deployment/notas
```

### 2 · ¿Es secreto?

La clave de siempre, `azul-42-inventada`, guardada en un Secret. La hemos buscado en cinco sitios:

| Dónde | Qué se ve |
|---|---|
| `kubectl describe secret clave` | `clave:  17 bytes` |
| `kubectl get secret clave -o yaml` | `YXp1bC00Mi1pbnZlbnRhZGE=` |
| Lo mismo, con `base64 -d` | `azul-42-inventada` |
| Dentro del pod que lo usa | `azul-42-inventada` |
| En `etcd`, el cuaderno del clúster | Tal cual, **sin cifrar** |

`YXp1bC00…` no es un cifrado. Es **base64**, una manera de escribir cualquier dato con letras corrientes. No hay clave: todo el mundo sabe leerlo.

¿Para qué sirve entonces? Para tres cosas, y no son poco:

- **No está en la imagen ni en el encargo.** Puedes enseñar los dos.
- **Se puede dar permiso por separado.** Unas personas ven los encargos, y otras, además, los secretos. Pero ojo: quien puede crear un pod en ese cajón puede leer sus secretos. Le basta con montarlo.
- **Solo va a las máquinas** donde hay un pod que lo usa.

:::{warning} El archivo no va a Git
`ajustes.yaml` tiene la clave escrita. Este es de mentira, y por eso está en el libro. En un proyecto de verdad, el Secret se crea con una orden, `kubectl create secret`, o lo pone un programa que lo saca de un almacén de claves. Y en un clúster serio se pide además que `etcd` cifre lo que guarda: no viene puesto.
:::

### 3 · ¿Dónde están las notas?

Un pod apunta «Nora 10» en tres sitios distintos:

- En una carpeta suya, sin más.
- En un **emptyDir**: una carpeta que es del pod.
- En una **reclamación**: un trozo de disco que has pedido aparte.

:::{tip} Predice
Le pasan tres cosas. ¿Siguen ahí las notas? La primera tiene truco.
:::

```{anywidget} ../widgets/prueba.mjs
{"titulo":"¿Siguen ahí?","etiqueta":"1 · Tres sitios","idea":"Escribimos en los tres, provocamos el accidente y miramos qué quedaba.","archivo":"datos/parte5/guardado.json","motor":"kubernetes",
"ejes":[{"nombre":"Dónde escribe","opciones":{"caja":"En el contenedor","pod":"En un emptyDir","reclamado":"En una reclamación"}},{"nombre":"Qué pasa","opciones":{"cae":"El programa se cae","borra":"Se borra el pod","todo":"Se borra el encargo, y se crea otra vez"}}],
"tramos":[],"pregunta":"¿Siguen ahí las notas?","si":"Siguen","no":"Se han perdido",
"casos":[
["caja/cae",0,"Aquí está el truco. Con `docker restart` seguirían. Kubernetes no arranca otra vez el mismo contenedor: **crea uno nuevo** dentro del mismo pod."],
["caja/*",0,"Lo que escribe el contenedor se va con él."],
["pod/cae",null,"El pod es el mismo, y la carpeta es del pod. Va bien para cosas de paso, que se pueden volver a calcular."],
["pod/*",0,"Pod nuevo, carpeta vacía. Por eso se llama *empty*."],
["reclamado/*",null,"El disco está fuera del pod. El nuevo presenta la misma reclamación y se encuentra las notas."]]}
```

### 4 · Reclamar un disco

```yaml
kind: PersistentVolumeClaim
metadata:
  name: datos
spec:
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 100Mi
```

No dices **qué** disco, sino qué necesitas: 100 MB para una sola máquina a la vez. El clúster busca uno, o lo crea. En kind es una carpeta. En la nube, un disco de tu proveedor, y se paga.

Borrar el pod o el encargo no toca la reclamación. Borrar **la reclamación**, sí. Lo hicimos, la volvimos a crear, y las notas no estaban. Es el `down -v` de este lado.

¿Y una base de datos con tres copias? No basta con poner `replicas: 3`. Tres Postgres escribiendo en los mismos archivos los estropean, y tres con archivos propios son tres bases de datos distintas. Tienen que saber quién manda y copiarse entre ellas. Hay programas que lo organizan. Para empezar: **una copia**, una reclamación y copias de seguridad fuera.

### 5 · Probarlo en tu ordenador

Los archivos están en [la carpeta `programas/24`](https://github.com/achanesespigares/docker-acinstitut/tree/main/programas/24) del libro.

| Qué quieres | Orden |
|---|---|
| Crear los ajustes y el programa | `kubectl apply -f ajustes.yaml -f notas.yaml` |
| Leer el secreto | `kubectl get secret clave -o jsonpath='{.data.clave}' \| base64 -d` |
| Cambiar un ajuste | `kubectl edit configmap ajustes` |
| Mirar el archivo desde dentro | `kubectl exec deployment/notas -- cat /ajustes/CORTE` |
| Ver los discos reclamados | `kubectl get pvc` |

Cambia el ajuste y mira el archivo cada diez segundos. Cuenta cuánto tarda en enterarse.

## Conexiones

- base64 toma los datos de 3 en 3 bytes, que son 24 bits, y los reparte en 4 letras de 6 bits. Hay $2^6 = 64$ letras posibles, y de ahí el nombre. Con $n$ bytes salen $4\lceil n/3 \rceil$ letras: con 17, 24. Es una biyección que conoce todo el mundo. Un cifrado también lo es, pero hay muchas, y **solo tú sabes cuál** has usado.
- Es el capítulo 9 otra vez. Lo que cambia es la pregunta: no «¿en qué carpeta?», sino «¿de quién es la carpeta?».

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"ciberseguridad","ruta":"/capitulos/llave","texto":"Qué es cifrar de verdad, y por qué hace falta una llave."},
{"libro":"git","ruta":"/capitulos/secretos","texto":"Qué hacer si un secreto acaba en el repositorio."},
{"libro":"ciberseguridad","ruta":"/capitulos/copias","texto":"Copias que sobreviven, también a un borrado."}
]}
```

## La grieta

La página está en marcha, se repone, se actualiza y recuerda sus datos. Y está en `localhost:8080`.

¿Cómo entra alguien desde su casa, escribiendo `academia` y con el candado puesto?

## Ejercicios

1. **¿Dónde va?** Di si es ConfigMap, Secret o reclamación: a) la nota de corte; b) la clave de la base de datos; c) las fotos que sube la gente; d) el nombre del servicio de la base de datos.

2. **¿Se entera?** Un programa lee `CORTE` de una variable al arrancar. Cambias el ConfigMap. ¿Qué ve el programa dentro de cinco minutos? ¿Qué haces? ¿Y si lo leyera de un archivo, una sola vez, al arrancar?

3. **Sin llave.** En un Secret pone `Tm9yYQ==`. ¿Cuántos bytes tiene el dato? Léelo con `echo Tm9yYQ== | base64 -d`. ¿Has necesitado alguna clave?

4. **«Está en un Secret».** Un compañero sube al repositorio público el YAML de un Secret, con la clave en base64, y dice que no pasa nada porque no se lee. ¿Qué le contestas? ¿Qué es lo primero que tiene que hacer?

5. **Las fotos.** Una web guarda las fotos en `/app/fotos`, sin reclamar nada. Funciona tres semanas. ¿Qué dos cosas corrientes las borrarían?

6. **¿Verdadero o falso?**
   - a) Si el programa se cae, lo que había en un `emptyDir` se pierde.
   - b) Quien puede crear pods en un cajón puede leer sus secretos.
   - c) Borrar un Deployment borra también su reclamación.
   - d) Con `replicas: 3`, Postgres tiene tres copias de los datos.

7. **¿Cuánto crece?** Un Secret no puede pasar de 1 MB. Si lo que guardas ocupa $n$ bytes, ¿cuánto ocupa en base64, más o menos? ¿Qué parte es de más?

8. **El orden importa.** Quieres cambiar la contraseña de la base de datos sin que la página falle. Tienes tres copias de la web. ¿En qué orden harías estos pasos, y qué falla en cada momento? Cambiar el Secret, cambiarla en Postgres, renovar los pods.

## Solucionario

1. a) ConfigMap. b) Secret. c) Reclamación. d) ConfigMap: no pasa nada si se lee.

2. El valor antiguo, siempre. `kubectl rollout restart`. Con el archivo leído una sola vez pasa lo mismo: el archivo cambia, pero nadie vuelve a mirarlo.

3. Ocho letras con dos `=` son $2 \cdot 3 - 2 = 4$ bytes. Pone `Nora`. Y no: ninguna.

4. Que cualquiera lo lee con una orden. Lo primero es **cambiar la clave** donde se use. Después, quitarla del repositorio y de su historia.

5. Que el programa se caiga y se reinicie, y cualquier actualización, porque crea pods nuevos.

6. a) **Falso.** El pod es el mismo. Se pierde si se borra el pod. b) **Verdadero.** Le basta con montarlo. c) **Falso.** Hay que borrarla aparte. d) **Falso.** Serían tres programas, no tres copias de los datos que se entiendan.

7. Unos $\frac43 n$: un tercio más.

8. No hay un orden perfecto con una sola clave. Si cambias primero Postgres, fallan todas las copias hasta que se renuevan. Si renuevas primero los pods, los nuevos fallan hasta que cambies Postgres. Con comprobaciones, los nuevos no llegarían a estar preparados, y seguirían los viejos. Lo que se hace es crear **un segundo usuario** con la clave nueva, renovar los pods, y borrar el antiguo cuando nadie lo use.
