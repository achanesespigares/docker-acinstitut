---
title: "Un clúster en tu ordenador"
subtitle: ¿Dónde practico sin pagar?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

:::{note} Este capítulo lleva fecha
Las herramientas de prácticas cambian. Lo que lees es del **27 de diciembre de 2026**, con kind 0.33 y Kubernetes 1.37.
:::

## Punto de partida

Nadie aprende a aterrizar con un avión lleno de gente. Hay simuladores.

La cabina es de verdad: los mismos botones, los mismos avisos. Lo que no es de verdad es el avión. Si te estrellas, lo apagas y empiezas otra vez.

## La pregunta

Un **clúster** es un grupo de máquinas que trabajan juntas. Tú tienes un ordenador.

¿Se puede tener un Kubernetes de verdad sin tener las máquinas?

## La idea

| En el simulador | En tu ordenador |
|---|---|
| La cabina es de verdad | El Kubernetes que usas es el de verdad |
| El avión no lo es | Cada «máquina» es un contenedor de Docker |
| La torre de control | El **plano de control**, *control plane*: la máquina que manda |
| Los aviones | Los **nodos**, *nodes*: las que ejecutan tus programas |
| La radio | **`kubectl`**: la orden con la que le hablas |

**kind** monta todo eso. El nombre viene de *Kubernetes in Docker*.

## Construcción

### 1 · Instalar dos programas

Necesitas Docker en marcha, y dos órdenes nuevas:

| Sistema | Orden |
|---|---|
| macOS, con Homebrew | `brew install kind kubectl` |
| Windows | `winget install Kubernetes.kind` y `winget install Kubernetes.kubectl` |
| Linux | Se descargan de [kind](https://kind.sigs.k8s.io/docs/user/quick-start/) y de [kubectl](https://kubernetes.io/docs/tasks/tools/) |

Comprueba que están con `kind version` y `kubectl version --client`.

### 2 · Levantarlo

El plano del clúster también es un archivo. Pide una máquina que manda y dos que trabajan:

```{literalinclude} ../programas/20/tres.yaml
:language: yaml
```

El trozo de `extraPortMappings` es un viejo conocido: abre el puerto 8080 de tu ordenador hacia el 30080 de dentro. Lo usaremos en el capítulo 22.

```bash
kind create cluster --name academia --config tres.yaml
```

La primera vez descarga una imagen de más de 1 GB. Con ella ya descargada, aquí tardó 22 segundos. Y después:

```text
$ kubectl get nodes
NAME                     STATUS   ROLES           AGE   VERSION
academia-control-plane   Ready    control-plane   47s   v1.37.0
academia-worker          Ready    <none>          36s   v1.37.0
academia-worker2         Ready    <none>          36s   v1.37.0
```

:::{tip} Predice
Acabas de crear tres «máquinas». ¿Qué enseñará `docker ps`?
:::

Tres contenedores, con esos mismos nombres. Ahí está el truco. Dentro de cada uno hay un Linux con su propio programa de ejecutar contenedores. Son contenedores que llevan contenedores.

### 3 · ¿Quién hace qué?

En la máquina que manda hay cuatro programas importantes:

| Nombre | Su trabajo |
|---|---|
| `kube-apiserver` | La **centralita**. Todos hablan con ella, y solo con ella |
| `etcd` | El **cuaderno**, donde está apuntado lo que has pedido |
| `kube-controller-manager` | El **que vigila**: compara lo pedido con lo que hay |
| `kube-scheduler` | El **que reparte**: decide en qué máquina va cada copia |

Y en cada máquina que trabaja, dos: `kubelet`, que arranca y vigila los contenedores de esa máquina, y `kube-proxy`, que reparte las visitas.

La mejor manera de entender una pieza es quitarla. Con tres copias de una página en marcha, hemos apagado una pieza cada vez.

:::{tip} Predice
Si apagas la centralita, ¿la página deja de contestar?
:::

```{anywidget} ../widgets/prueba.mjs
{"titulo":"¿Qué deja de funcionar?","etiqueta":"1 · Quitar una pieza","idea":"La página está en marcha, con tres copias. Apagamos una pieza de la máquina que manda y probamos tres cosas.","archivo":"datos/parte5/piezas.json","motor":"kubernetes",
"ejes":[{"nombre":"Qué apagas","opciones":{"ninguna":"Nada","api":"La centralita","planificador":"El que reparte","controlador":"El que vigila"}},{"nombre":"Qué pruebas","opciones":{"web":"Abrir la página","kubectl":"Preguntar con kubectl","repone":"Que reponga una copia"}}],
"tramos":[],"pregunta":"¿Funciona?","si":"Funciona","no":"No funciona",
"casos":[
["ninguna/*",null,"Con todo en marcha, funciona todo. Guárdalo para comparar."],
["api/web",null,"Contesta como si nada. **La centralita no está en medio de las visitas.** Las reglas para repartirlas ya están puestas en cada máquina."],
["*/web",null,"La página no necesita a ninguno de los dos. Solo hacen falta para **cambiar** cosas."],
["api/kubectl",0,"`kubectl` solo sabe hablar con la centralita. Sin ella estás a ciegas. Los programas siguen en marcha, pero no puedes verlos ni tocarlos."],
["api/repone",0,"No puedes ni pedirlo. Todo pasa por la centralita."],
["*/kubectl",null,"La centralita está en marcha, así que contesta."],
["planificador/repone",0,"El que vigila ha visto que faltaba una y la ha pedido. Pero nadie le ha buscado sitio, y se queda en `Pending`, esperando."],
["controlador/repone",0,"Quedan dos copias, y nadie se da cuenta de que falta una. No sale ningún error."]]}
```

Quédate con la primera sorpresa. Si se estropea lo que manda, **lo que ya estaba en marcha sigue en marcha**. Lo que se pierde es la capacidad de cambiar y de reponer.

### 4 · Tus imágenes no están ahí

Construyes una imagen en tu ordenador, y Kubernetes dice que no la encuentra. Es normal: cada máquina del clúster tiene su propio almacén. Con kind se la pasas así:

```bash
docker build -t academia-web:1 .
kind load docker-image academia-web:1 --name academia
```

Y ponle siempre un número. Si la etiqueta es `latest`, o si no pones ninguna, Kubernetes intenta **descargarla cada vez** de internet, y la tuya no está en internet.

### 5 · Probarlo en tu ordenador

El programa está en [la carpeta `programas/19`](https://github.com/achanesespigares/docker-acinstitut/tree/main/programas/19) del libro, y el plano del clúster, en [`programas/20`](https://github.com/achanesespigares/docker-acinstitut/tree/main/programas/20).

| Con Docker | Con Kubernetes |
|---|---|
| `docker ps` | `kubectl get pods` |
| `docker logs web` | `kubectl logs deployment/web` |
| `docker exec -it web sh` | `kubectl exec -it deployment/web -- sh` |
| `docker inspect web` | `kubectl describe pod web-…` |
| `docker compose up -d` | `kubectl apply -f web.yaml` |

Cuando acabes, bórralo entero. No pasa nada: se vuelve a crear en medio minuto.

```bash
kind delete cluster --name academia
```

::::{div}
:class: afondo
### 6 · ¿Con quién estás hablando?

El mismo `kubectl` sirve para el clúster de tu ordenador y para el de una empresa. Guarda una lista de direcciones, los **contextos**, y usa el último que elegiste.

```bash
kubectl config get-contexts
kubectl config use-context kind-academia
```

El de kind se llama `kind-` y el nombre del clúster. Antes de borrar algo, mira con quién estás hablando. La orden es la misma en el simulador y en el avión.

kind no es la única manera. La documentación de Kubernetes propone también **minikube**, y Docker Desktop trae un clúster propio que se enciende en sus ajustes. Los archivos de los próximos capítulos valen en todos. Cambia cómo se cargan las imágenes y cómo se abre un puerto.
::::

## Conexiones

- El cuaderno, `etcd`, se puede tener repetido en varias máquinas. Para dar algo por apuntado tiene que estar de acuerdo **más de la mitad**, $\lfloor n/2 \rfloor + 1$. Así nunca hay dos grupos que decidan cosas distintas a la vez.
- Es la misma idea del capítulo 4: por dentro parece otra máquina, y por fuera es un programa más.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"go","ruta":"/capitulos/goroutines","texto":"Cómo un programa vigila muchas cosas a la vez."},
{"libro":"librerias","ruta":"/capitulos/internet","texto":"Hablar con una centralita: pedir y leer respuestas."}
]}
```

## La grieta

Tienes tres máquinas, y están vacías.

Al jefe de sala no se le dice «llama a Marta, y luego a Luis». ¿Cómo se le pide «siempre tres»?

## Ejercicios

1. **¿Qué es qué?** Relaciona: a) nodo, b) plano de control, c) `kubectl`, d) kind, con: 1) la orden con la que hablas, 2) la máquina que manda, 3) el programa que monta el clúster de prácticas, 4) una máquina del clúster.

2. **Contar contenedores.** Con el clúster de este capítulo y tres copias de la página en marcha, ¿cuántos contenedores enseña `docker ps`? ¿Dónde están los de la página?

3. **Tres síntomas.** Di qué pieza falla: a) `kubectl` no conecta, pero la página se abre; b) las copias nuevas se quedan en `Pending`, aunque hay sitio; c) borras una copia y nadie la repone, sin ningún error.

4. **No la encuentra.** Construyes `academia-web:2` y Kubernetes dice `ErrImagePull`. En `docker images` sí sale. ¿Qué falta?

5. **El susto.** Un compañero escribe `kubectl delete deployment --all` creyendo que está en su clúster de prácticas. ¿Qué tenía que haber mirado antes? ¿Con qué orden?

6. **¿Verdadero o falso?**
   - a) Con kind, las «máquinas» son contenedores.
   - b) Si se apaga la máquina que manda, se paran todos los programas.
   - c) `kubectl` habla directamente con cada máquina.
   - d) Un archivo que funciona en kind funciona también en un clúster de verdad.

::::{div}
:class: afondo
7. **Más de la mitad.** El cuaderno está repetido en $n$ máquinas, y hace falta más de la mitad para apuntar algo. ¿Cuántas pueden fallar con $n = 1, 2, 3, 4, 5$? ¿Por qué se usan números impares?

8. **La línea que se parte.** Hay cinco cuadernos. Se corta un cable, y quedan dos a un lado y tres al otro. ¿Qué lado puede seguir apuntando? ¿Qué pasaría si bastara con la mitad y fueran cuatro?
::::

## Solucionario

1. a) 4. b) 2. c) 1. d) 3.

2. Tres: las tres máquinas. Los de la página están **dentro** de esas máquinas, y `docker ps` no los ve. Se ven con `kubectl get pods`.

3. a) La centralita, `kube-apiserver`. b) El que reparte, `kube-scheduler`. c) El que vigila, `kube-controller-manager`.

4. Pasársela al clúster: `kind load docker-image academia-web:2 --name academia`.

5. Con qué clúster estaba hablando. `kubectl config get-contexts` marca el que está en uso con un asterisco.

6. a) **Verdadero.** b) **Falso.** Siguen en marcha, pero no se pueden cambiar ni reponer. c) **Falso.** Habla con la centralita. d) **Casi siempre verdadero**: es el mismo Kubernetes. Cambian los puertos, los discos y la entrada desde fuera.

::::{div}
:class: afondo
7. Hace falta $\lfloor n/2 \rfloor + 1$: 1, 2, 2, 3 y 3. Pueden fallar **0, 0, 1, 1 y 2**. Pasar de 3 a 4 no permite más fallos, y hay una máquina más que puede romperse.

8. El lado de tres. El de dos sabe que no es mayoría, y deja de apuntar. Con cuatro y bastando la mitad, el cable podría dejar dos y dos, y los dos lados apuntarían cosas distintas. Después nadie sabría cuál es la buena.
::::
