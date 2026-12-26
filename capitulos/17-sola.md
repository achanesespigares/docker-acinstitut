---
title: "Que se construya sola"
subtitle: ¿Quién la construye cuando guardo un cambio?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Punto de partida

En una panadería, el horno trabaja de noche. Antes de abrir, alguien parte una barra de cada hornada y la prueba.

Si está buena, va al mostrador. Si no, esa hornada no sale, y en el mostrador siguen las de antes.

Lo hacen todos los días, también cuando van con prisa. Sobre todo cuando van con prisa.

## La pregunta

Cambias una línea. Hay que construir la imagen, probarla, ponerle nombre y subirla. Son cuatro pasos aburridos, y el que se salta es siempre el mismo: probar.

¿Y si lo hiciera GitHub cada vez que guardas un cambio?

## La idea

| En la panadería | Con la imagen |
|---|---|
| La hornada | La imagen que sale de cada cambio |
| Partir una barra y probarla | Ejecutar las pruebas **dentro** de esa imagen |
| El mostrador | El registro, de donde la descargan los demás |
| La hornada mala no sale | Si algo falla, no se publica |

**Se publica la misma imagen que se ha probado. Y solo si la prueba sale bien.**

## Construcción

### 1 · Los pasos, por escrito

Es un archivo de **GitHub Actions**, en la carpeta `.github/workflows` del proyecto. Si no los has visto nunca, empieza por [el capítulo de Actions](https://git.antonychanes.com/capitulos/actions) del libro de Git.

```{literalinclude} ../programas/17/imagen.yml
:language: yaml
```

Las órdenes son las que ya conoces. Lo nuevo es lo de alrededor:

| Trozo | Qué quiere decir |
|---|---|
| `on` | Cuándo se hace: al subir un cambio a `main`, y en cada *pull request* |
| `permissions` | Qué puede tocar: leer el código y escribir imágenes. Nada más |
| `docker run --rm prueba python -m unittest` | Las pruebas, dentro de la imagen recién hecha |
| `if: github.ref == 'refs/heads/main'` | Este paso, solo en `main` |
| `secrets.GITHUB_TOKEN` | Una clave que GitHub crea para esta vez y luego caduca. No la escribes tú |

:::{note} Qué hemos ejecutado, y qué no
Las órdenes de este archivo se han ejecutado de verdad, en este orden, en nuestro ordenador y con un registro propio en lugar del de GitHub. En GitHub todavía no lo hemos lanzado.
:::

### 2 · ¿Llega al mostrador?

:::{tip} Predice
Tres cambios, en dos ramas. ¿Se publica?
:::

```{anywidget} ../widgets/prueba.mjs
{"titulo":"¿Se publica?","etiqueta":"2 · Seis cambios","idea":"Guardas un cambio y lo subes. El flujo hace sus pasos en orden, y si uno falla, los siguientes ya no se hacen.","archivo":"datos/parte4/sola.json",
"ejes":[{"nombre":"Qué has cambiado","opciones":{"bien":"Algo que está bien","prueba":"Una barra de más: //","receta":"Una errata en la receta"}},{"nombre":"Dónde lo subes","opciones":{"main":"A main","otra":"A otra rama, con pull request"}}],
"tramos":["Descargar","Construir","Probar","Publicar"],"pregunta":"¿Se publica la imagen?","si":"Se publica","no":"No se publica",
"casos":[
["bien/main",null,"Los cuatro pasos. En el registro hay una imagen con dos etiquetas: `latest` y el número del cambio."],
["bien/otra",3,"Se construye y se prueba, pero no se publica. Lo dice el `if`. Así sabes que está bien **antes** de aceptarlo."],
["prueba/*",2,"Con `//`, la media de 7 y 8 da 7. La prueba lo ve, y ahí se acaba. **En el mostrador sigue la imagen de ayer.**"],
["receta/*",1,"No se puede ni construir. Mejor enterarse aquí que en el servidor."]]}
```

Fíjate en el cambio bueno que subes a otra rama. La prueba no solo protege `main`: te dice si un cambio está bien cuando todavía es una propuesta.

### 3 · Dos etiquetas

Cada imagen sale con dos nombres. Ya sabes por qué, del capítulo 7: `latest` es una pegatina que se mueve, y el otro no se mueve nunca.

| Etiqueta | Para qué |
|---|---|
| `latest` | Para quien quiere la última |
| El número del *commit* | Para saber **de qué cambio salió**, y poder volver |

Un martes la web va mal. Miras la lista de *commits*, eliges el del lunes, y arrancas esa imagen. No hay que construir nada: ya se construyó y se probó el lunes.

### 4 · Del registro al servidor

En el servidor ya no hace falta el código. En su `compose.yaml` cambias `build` por `image`:

```yaml
  web:
    image: ghcr.io/ana/academia:latest
```

Y cuando hay una imagen nueva:

```bash
docker compose pull
docker compose up -d
```

La primera la descarga. La segunda ve que la imagen ha cambiado y cambia solo ese contenedor.

Dos tropiezos de la primera vez:

- **La imagen nace privada**, aunque el proyecto sea público. Se cambia en la página del paquete, en GitHub. Si la quieres privada, el servidor tiene que entrar con `docker login`.
- **Todo en minúsculas.** Si en tu usuario o en el proyecto hay una mayúscula, Docker no la acepta: `repository name (Ana/academia) must be lowercase`. Entonces escribe tú el nombre en `IMAGEN`.

### 5 · Probarlo en tu ordenador

Los archivos están en [la carpeta `programas/17`](https://github.com/achanesespigares/docker-acinstitut/tree/main/programas/17) del libro. Antes de subir el flujo, haz tú sus dos primeros pasos:

| Qué quieres | Orden |
|---|---|
| Construir | `docker build -t prueba .` |
| Probar | `docker run --rm prueba python -m unittest` |
| Romperla | Cambia `/` por `//` en `calcula.py`, y repite las dos |

Si aquí va, copia `imagen.yml` a `.github/workflows/` en un proyecto tuyo. El resultado se ve en la pestaña *Actions*.

::::{div}
:class: afondo
### 6 · ¿Y las acciones ya hechas?

Docker tiene acciones propias para construir y publicar. Ahorran líneas, y guardan la caché entre una vez y otra. Aquí no las usamos por dos motivos.

El primero: así son **las mismas órdenes que en tu ordenador**, y si algo falla puedes repetirlo.

El segundo: una acción es un programa de otra persona, y se ejecuta con los permisos de tu flujo. Si usas alguna, no la fijes por su versión, que es una pegatina y se puede mover. La documentación de GitHub la fija por el número completo del *commit*.
::::

## Conexiones

- Si un cambio de cada cincuenta trae un error, la probabilidad de que en 50 cambios haya alguno es $1 - 0{,}98^{50} \approx 0{,}64$. No es mala suerte: es lo normal. Por eso se prueba siempre, y no cuando parece arriesgado.
- El orden importa. Construir, probar y publicar es una composición de funciones, y si la de en medio no está definida, la de fuera no llega a calcularse.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"git","ruta":"/capitulos/actions","texto":"Cómo se escribe un flujo, y dónde se lee lo que ha fallado."},
{"libro":"git","ruta":"/capitulos/secretos","texto":"Dónde vive la clave que usa el flujo."}
]}
```

## La grieta

Ya no construyes tú, ni publicas tú.

¿Y si tampoco programas tú? Un agente de IA escribe el código, ejecuta órdenes y borra archivos en tu ordenador mientras tú estás comiendo.

## Ejercicios

1. **Ordena.** Estos pasos están mezclados: publicar, probar, descargar el código, construir, poner las etiquetas. ¿En qué orden van? ¿Qué pasaría si se publicara antes de probar?

2. **¿Qué hay en el mostrador?** El lunes subes un cambio bueno a `main`. El martes, uno que no pasa las pruebas. El miércoles, uno bueno en otra rama, sin aceptar todavía. ¿Qué imagen es `latest` cada día?

3. **La vuelta atrás.** El jueves descubres que lo del lunes tenía un error que las pruebas no ven. Quieres volver a la imagen del viernes anterior. ¿Con qué etiqueta? ¿Por qué no te sirve `latest`?

4. **La clave.** Un compañero propone escribir su contraseña de GitHub en `imagen.yml` para que el flujo pueda publicar. Dale dos motivos para no hacerlo, y di qué se usa.

5. **La prueba que falta.** El error del jueves era que la media de una lista vacía rompía el programa. ¿Qué añadirías al proyecto para que no vuelva a pasar?

6. **¿Verdadero o falso?**
   - a) Si las pruebas fallan, se publica la imagen, pero con un aviso.
   - b) Para actualizar el servidor hay que copiarle el código.
   - c) Las pruebas se ejecutan en la misma imagen que se publica.
   - d) `latest` es siempre la imagen del último cambio que has subido.

::::{div}
:class: afondo
7. **Dos veces no es igual.** Alguien escribe un flujo que construye y prueba, y para publicar **vuelve a construir**. ¿Qué puede salir mal, si el código es el mismo? Piensa en el capítulo 6.

8. **¿Cuántas pruebas?** Una prueba pilla un error de cada dos. Con $n$ pruebas distintas, que aciertan por separado, ¿qué probabilidad hay de que un error se escape? ¿Cuántas hacen falta para que se escape menos de uno de cada cien?
::::

## Solucionario

1. Descargar el código, construir, probar, poner las etiquetas y publicar. Si se publicara antes, alguien podría descargar la imagen mala mientras la estás probando.

2. Lunes, la del lunes. Martes, **la del lunes**: la nueva no ha pasado. Miércoles, también la del lunes: está probada, pero no aceptada.

3. Con el número del *commit* del viernes. `latest` ya no apunta ahí: se movió el lunes.

4. Quedaría en la historia de Git, a la vista de cualquiera que vea el proyecto. Y da mucho más permiso del necesario. Se usa `secrets.GITHUB_TOKEN`: GitHub lo crea, solo vale para ese flujo y caduca al acabar.

5. Una prueba más, con la lista vacía. Primero se escribe y se ve fallar. Después se arregla el programa. Desde ese día, ese error no puede volver sin que alguien se entere.

6. a) **Falso.** No se publica. b) **Falso.** Descarga la imagen. c) **Verdadero.** d) **Falso.** Solo si ha llegado a `main` y ha pasado las pruebas.

::::{div}
:class: afondo
7. Que salga otra imagen. Entre una construcción y otra puede haber cambiado la base, o una librería sin versión fija. Publicarías algo que nadie ha probado. Se construye una vez, se prueba esa y se publica **esa**.

8. Se escapa si no la pilla ninguna: $0{,}5^n$. Para que sea menos de 0,01 hacen falta $n > \log_2 100 \approx 6{,}6$, es decir, **siete**. Y tienen que ser distintas de verdad: siete copias de la misma prueba pillan lo mismo que una.
::::
