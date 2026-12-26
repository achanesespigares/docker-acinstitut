---
title: "Instalar Docker"
subtitle: ¿Qué instalo, y cuánto cuesta?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

En un restaurante no entras en la cocina. Le dices al camarero lo que quieres, él lleva la nota y vuelve con el plato.

Si la cocina está cerrada, el camarero sigue ahí y te oye. Pero vuelve con las manos vacías.

## La pregunta

Buscas «instalar Docker» y salen cuatro nombres: Docker Desktop, Docker Engine, Docker Hub y la orden `docker`.

¿Son lo mismo? ¿Cuál instalas tú? ¿Y hay que pagar?

## La idea

| En el restaurante | En Docker |
|---|---|
| El camarero | La orden **`docker`**, que escribes en la terminal. Lleva el recado |
| La cocina | El **motor**, *Docker Engine*. Construye las imágenes y pone en marcha los contenedores |
| El almacén | **Docker Hub**, en internet. De ahí vienen las imágenes ya hechas |
| El local, con todo montado | **Docker Desktop**: un programa con ventana que instala lo demás y lo enciende |

## Construcción

### 1 · Qué instalar en tu ordenador

| Tienes | Instala | Pide |
|---|---|---|
| Un **Mac** | [Docker Desktop](https://docs.docker.com/desktop/setup/install/mac-install/) | La última versión de macOS o una de las dos anteriores, y 4 GB de memoria |
| Un **Windows** | [Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/), con WSL 2 | Windows 11 23H2 o posterior, o Windows 10 22H2, y 8 GB de memoria |
| Un **Linux** | [Docker Engine](https://docs.docker.com/engine/install/) | Una distribución de su lista. También hay Docker Desktop, si prefieres una ventana |

*Comprobado en la web de Docker el 26 de diciembre de 2026.*

Dos avisos antes de descargar:

- **En un Mac hay dos versiones**, una para los chips de Apple y otra para los de Intel. La tuya está en el menú de la manzana, en «Acerca de este Mac».
- **En Windows, mira qué edición tienes.** La lista oficial nombra Pro, Enterprise y Education. De Home solo dice que ejecuta contenedores de Linux, que son los de este libro. Si tienes Home, lee esa página antes de instalar.

### 2 · Cuánto cuesta

Docker Desktop es **gratis** si es para:

- uso personal;
- aprender o enseñar;
- un proyecto de software libre sin ánimo de lucro;
- una empresa con menos de 250 empleados **y** menos de 10 millones de dólares al año. Tienen que cumplirse las dos cosas.

Las demás empresas y las administraciones públicas necesitan una suscripción de pago.

El motor solo, *Docker Engine* en Linux, es software libre.

:::{note} No es la única opción
**Podman Desktop** es gratis y de código abierto, y funciona en Mac, Windows y Linux. **OrbStack** es solo para Mac: gratis para uso personal y de pago para trabajar. En este libro todo está ejecutado con Docker.
:::

### 3 · Comprobar que está

Abre Docker Desktop y espera a que se encienda. Después, en una terminal:

```bash
docker run hello-world
```

Si contesta `Hello from Docker!`, ya está. No hay más que configurar.

### 4 · Si no va, lee el mensaje

Cinco mensajes de verdad. Uno de ellos no es un problema.

:::{tip} Predice
Hay un mensaje que solo sale en Linux recién instalado. ¿De qué se quejará?
:::

```{anywidget} ../widgets/averia.mjs
{"titulo":"¿Qué está pasando?","etiqueta":"4 · Leer el error","idea":"Lee lo que contesta la terminal y elige la causa.",
"casos":[
{"id":"apagado","causa":"El motor está apagado","arregla":"El camarero ha ido a la cocina y no hay nadie. Abre Docker Desktop y espera a que se encienda. En Linux, `sudo systemctl start docker`."},
{"id":"sin","causa":"Docker no está instalado","arregla":"La terminal no conoce la orden. Si acabas de instalarlo, cierra la terminal y abre otra. En un Mac el mensaje es casi igual: `command not found: docker`."},
{"id":"bien","causa":"Todo está bien","arregla":"Es una tabla con los títulos y ninguna fila. El motor ha contestado: **ahora mismo no hay ningún contenedor en marcha.**"},
{"id":"nombre","causa":"El nombre está mal escrito","arregla":"Docker ha buscado `pyton` en tu ordenador y después en Docker Hub. Allí tampoco está. Habla de permisos porque Docker Hub no te dice si algo no existe o si es de otra persona."},
{"id":"permiso","causa":"Tu usuario no tiene permiso","arregla":"Pasa en Linux, recién instalado. Con `sudo docker ps` funciona. En el apartado 7 tienes cómo quitar el `sudo`, y qué estás dando a cambio."}]}
```

Fíjate en el primero y en el segundo. En los dos falla la misma orden, pero en el segundo no hay camarero, y en el primero no hay cocina.

### 5 · El Linux escondido

Los contenedores de este libro son de **Linux**, y necesitan un Linux debajo. En un Mac o en un Windows no lo hay.

Docker Desktop lo pone. Al abrirse arranca una máquina virtual pequeña, con Linux, y mete ahí todos los contenedores. En Windows esa pieza se llama **WSL 2**.

Por eso, mientras está abierto, gasta memoria aunque no tengas ningún contenedor. Cuando acabes, ciérralo.

En Linux, Docker Engine no la necesita: el Linux ya es el tuyo.

### 6 · Si no puedes instalar nada

Pasa en los ordenadores de un aula o de una empresa. Hay una salida: un ordenador en la nube que se abre en el navegador.

**GitHub Codespaces** trae Docker ya instalado, y también las herramientas de Kubernetes de la parte V. Con una cuenta personal gratuita tienes cada mes 120 horas de núcleo y 15 GB. En una máquina de dos núcleos son **60 horas**.

En cualquier repositorio tuyo de GitHub: botón **Code**, pestaña **Codespaces**, **Create codespace**. Cuando acabes, páralo, porque el tiempo corre mientras está encendido.

| Qué quieres saber | Orden |
|---|---|
| Qué versión tengo | `docker --version` |
| Si el motor contesta, y con qué versión | `docker version` |
| Cuánto disco está usando | `docker system df` |

::::{div}
:class: afondo
### 7 · Quitar el `sudo` en Linux

Recién instalado, solo el administrador puede usar Docker. Para que pueda tu usuario:

```bash
sudo usermod -aG docker $USER
```

Después, cierra la sesión y vuelve a entrar.

La documentación de Docker lo avisa, y conviene leerlo despacio: ese grupo da **los mismos poderes que el administrador**. Quien puede pedirle cosas al motor puede pedirle que abra cualquier carpeta del disco.

En tu portátil, bien. En un ordenador que usa más gente, no. El capítulo 16 trata de esto.
::::

## Conexiones

- La orden `git` hace el trabajo ella misma. La orden `docker`, no: lleva el recado a otro programa que está siempre encendido. Una página web funciona igual, con un navegador que pide y un servidor que contesta.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"librerias","ruta":"/capitulos/internet","texto":"Tu programa también puede pedir y esperar respuesta. Qué contesta un servidor."},
{"libro":"ciberseguridad","ruta":"/capitulos/piezas","texto":"Lo que descargas lo ha hecho otra persona. Qué mirar antes de fiarte."}
]}
```

## La grieta

Has escrito `docker run hello-world` y ha salido un saludo. Escribes `docker ps` para ver el contenedor, y la lista está vacía.

Acaba de funcionar. ¿Dónde se ha metido?

## Ejercicios

1. **¿Quién es quién?** Di si hablamos de la orden `docker`, del motor o de Docker Hub.
   - a) No hay wifi, y no puedes traer una imagen nueva.
   - b) Existe y te contesta, pero dice que no puede conectar con nadie.
   - c) Mantiene en marcha un contenedor aunque cierres la terminal.

2. **Recién instalado.** Instalas Docker Desktop, vuelves a la terminal que tenías abierta y sale `command not found: docker`. ¿Qué pruebas primero?

3. **¿Hay que pagar Docker Desktop?**
   - a) Una alumna, en su portátil.
   - b) Una academia de 12 personas que factura 400 000 dólares al año.
   - c) Una empresa de 100 personas que factura 30 millones.
   - d) Un ayuntamiento.

4. **Las horas de la nube.** Tienes 120 horas de núcleo al mes. ¿Cuántas horas de reloj son en una máquina de 4 núcleos? Si trabajas 3 horas al día en una de 2, ¿para cuántos días te llega?

5. **¿Verdadero o falso?**
   - a) Docker Desktop y Docker Hub son lo mismo.
   - b) En un Mac, los contenedores de Linux están dentro de una máquina virtual.
   - c) Si `docker ps` no enseña ninguna fila, el motor está apagado.
   - d) Con el motor apagado, `docker --version` contesta igual.

::::{div}
:class: afondo
6. **Lo que da el grupo.** En un servidor con treinta alumnos, alguien propone meterlos a todos en el grupo `docker` «para que no molesten pidiendo el `sudo`». ¿Qué le contestas?
::::

## Solucionario

1. a) **Docker Hub**: está en internet. b) La **orden** `docker`, que no encuentra el motor. c) El **motor**.

2. Cerrar esa terminal y abrir otra. La que estaba abierta no se ha enterado de lo que has instalado.

3. a) **No.** Es uso personal, y además para aprender. b) **No.** Cumple las dos condiciones. c) **Sí.** Tiene menos de 250 empleados, pero factura más de 10 millones, y hacen falta las dos. d) **Sí.** Las administraciones necesitan suscripción.

4. $120 / 4 = 30$ horas. En la de 2 núcleos hay $120 / 2 = 60$ horas, y $60 / 3 = 20$ días.

5. a) **Falso.** Uno está en tu ordenador y el otro en internet. b) **Verdadero.** c) **Falso.** Si contesta con los títulos, está encendido. d) **Verdadero.** Esa pregunta la contesta la orden ella sola.

::::{div}
:class: afondo
6. Que es darles a los treinta los poderes del administrador. Cualquiera podría abrir las carpetas de los demás, o las del sistema. Es mejor que cada uno tenga su propia máquina, por ejemplo en la nube.
::::
