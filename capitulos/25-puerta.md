---
title: "Entrar desde fuera"
subtitle: ¿Quién abre la puerta?
---

```{anywidget} ../widgets/rutas.mjs
{}
```

:::{note} Un capítulo A fondo, y con fecha
Este capítulo entero es «A fondo». Quédate con una frase: **hay una sola puerta a la calle, y una lista que dice a qué programa va cada dirección**.

Es la parte de Kubernetes que más ha cambiado. Lo que lees es del **27 de diciembre de 2026**.
:::

## Punto de partida

Un edificio tiene cuarenta oficinas y una sola puerta a la calle.

Dentro hay una recepcionista con una lista. «¿A quién viene a ver?» «A Notas.» «Segunda planta.» Si preguntas por alguien que no está en la lista, no pasas.

Cuarenta puertas a la calle serían cuarenta cerraduras que vigilar.

## La pregunta

Tienes dos programas, `web` y `notas`, cada uno con su servicio. Quieres que `academia.test` lleve al primero, y `academia.test/notas`, al segundo.

¿Dónde se escribe la lista? ¿Y quién la lee?

## La idea

| En el edificio | En Kubernetes |
|---|---|
| La puerta a la calle | Un **Gateway** |
| La lista de la recepcionista | Las **HTTPRoute** |
| La recepcionista | El **controlador**: el programa que recibe a la gente de verdad |
| La empresa de seguridad que la manda | La **GatewayClass** |

**La lista no abre la puerta.** Si no hay nadie que la lea, puedes escribir las reglas que quieras.

## Construcción

### 1 · Primero, la recepcionista

Kubernetes trae las reglas del juego, pero no a quien las cumple. Lo eliges tú, y hay muchos. Para practicar con kind hay uno hecho a propósito:

```bash
docker run -d --name puerta --network kind \
  -v /var/run/docker.sock:/var/run/docker.sock \
  registry.k8s.io/cloud-provider-kind/cloud-controller-manager:v0.12.0 \
  --enable-lb-port-mapping
```

¿Reconoces la segunda línea? Es una de las tres que el capítulo 16 dice que **no se dan nunca sin pensar**: le deja hablar con Docker. Aquí lo hemos pensado. Lo necesita para crear la puerta, que es otro contenedor. Lo hace el propio proyecto de Kubernetes, y es tu ordenador de prácticas. En un servidor no se hace así.

Antes de tenerlo, el clúster ni siquiera sabe qué es una puerta. Si aplicas el archivo, contesta `no matches for kind "Gateway"`. Después, ya hay alguien:

```text
$ kubectl get gatewayclass
NAME                  CONTROLLER                            ACCEPTED
cloud-provider-kind   kind.sigs.k8s.io/gateway-controller   True
```

### 2 · La puerta y la lista

```{literalinclude} ../programas/25/puerta.yaml
:language: yaml
```

El primer trozo abre la puerta, en el puerto 80. El segundo es la lista: para `academia.test`, lo que empiece por `/notas` va a un servicio, y todo lo demás, al otro.

:::{tip} Predice
Dos direcciones y cuatro rutas. ¿Quién contesta? Cuidado con la última.
:::

```{anywidget} ../widgets/prueba.mjs
{"titulo":"¿Quién contesta?","etiqueta":"1 · La lista","idea":"Son respuestas de verdad. El nombre del pod dice qué programa ha contestado.","archivo":"datos/parte5/puerta.json","motor":"kubernetes",
"ejes":[{"nombre":"La dirección","opciones":{"academia":"`academia.test`","otra":"`otra.test`"}},{"nombre":"La ruta","opciones":{"raiz":"`/`","notas":"`/notas`","ana":"`/notas/ana`","notasdehoy":"`/notasdehoy`"}}],
"tramos":[],"pregunta":"¿Quién contesta?","respuestas":{"web":"web","notas":"notas","nadie":"Nadie"},
"casos":[
["academia/raiz",null,"No empieza por `/notas`, así que le toca la regla que lo recoge todo."],
["academia/notas",null,"Es justo la primera regla."],
["academia/ana",null,"`PathPrefix` quiere decir «lo que empiece por ahí». Todo lo que cuelga de `/notas` va al mismo sitio."],
["academia/notasdehoy",null,"Empieza por las mismas letras, pero **no cuelga de `/notas`**. Compara trozos entre barras, no letras. Va a la web."],
["otra/*",0,"La puerta está abierta, pero esa dirección no está en la lista: un `404`. La recepcionista no pregunta a nadie más."]]}
```

### 3 · Un poco de gente a la nueva

La lista puede mandar una misma dirección a **dos** servicios, y decir cuánto a cada uno:

```{literalinclude} ../programas/25/pesos.yaml
:language: yaml
```

Sirve para probar una versión nueva con unas pocas personas de verdad. Se llama **canario**, por los pájaros que llevaban los mineros: si algo iba mal, se enteraban antes. Si va bien, subes el número. Si va mal, lo pones a cero, y solo lo ha notado una de cada diez.

:::{tip} Predice
Con 90 y 10, de 300 peticiones, ¿cuántas irán a la nueva? ¿Exactamente 30?
:::

```{anywidget} ../widgets/reparto.mjs
{"titulo":"¿Cuántas van a cada una?","etiqueta":"2 · Los pesos","idea":"300 peticiones seguidas con cada reparto. Aquí `notas` hace de versión nueva.","archivo":"datos/parte5/puerta.json",
"pesos":{"100/0":"100 y 0","90/10":"90 y 10","50/50":"50 y 50","0/100":"0 y 100"},"nombres":{"w":"la de siempre","n":"la nueva"},
"notas":{"100/0":"Todas a la de siempre. La nueva está en marcha y no la ve nadie.","90/10":"Cerca de una de cada diez, pero **no exactamente**. Cada petición se sortea. Con pocas, el reparto puede salir bastante distinto.","50/50":"Casi mitad y mitad, y nunca clavado.","0/100":"Cambio completo. Y para volver atrás solo hay que cambiar dos números."}}
```

### 4 · El candado

Para que el navegador ponga el candado hace falta un **certificado**: un documento que dice «este sitio es `academia.test`», firmado por alguien de quien el navegador se fíe. Se guarda en un Secret, y la puerta lo enseña:

```yaml
    - name: https
      protocol: HTTPS
      port: 443
      tls:
        certificateRefs:
          - name: academia-tls
```

Nos hemos firmado uno a nosotros mismos. La puerta lo enseñó, y `curl` lo rechazó:

```text
curl: (60) SSL certificate problem: self-signed certificate
```

Tiene razón. Cualquiera puede escribir un papel que diga que es otro. Cuando le dijimos a `curl` que se fiara de ese certificado en concreto, contestó.

Para una web de verdad lo firma una autoridad reconocida, y hay programas para el clúster que lo piden y lo renuevan solos. Caducan cada pocas semanas o meses, así que **hacerlo a mano es apuntarse a que un día falle**.

### 5 · Si te encuentras con «Ingress»

Muchos tutoriales abren la puerta con otra cosa, **Ingress**. A día de hoy:

- Sigue funcionando, y no piensan quitarlo.
- Está **congelado**: ya no va a cambiar ni a mejorar.
- La documentación de Kubernetes recomienda usar Gateway.
- El controlador más extendido, Ingress NGINX, dejó de mantenerse en marzo de 2026.

Si un proyecto ya lo tiene, no corre prisa por el Ingress en sí, pero sí por mirar **qué controlador** hay detrás. Para uno nuevo, empieza por Gateway.

### 6 · Probarlo en tu ordenador

Los archivos están en [la carpeta `programas/25`](https://github.com/achanesespigares/docker-acinstitut/tree/main/programas/25) del libro. Hacen falta las imágenes `academia-web:1` y `academia-web:2`, cargadas. Primero, la recepcionista del apartado 1.

| Qué quieres | Orden |
|---|---|
| Quitar lo de los capítulos anteriores | `kubectl delete deployment,service web notas --ignore-not-found` |
| Los dos programas | `kubectl apply -f dos-servicios.yaml` |
| La puerta y la lista | `kubectl apply -f puerta.yaml` |
| Ver si está abierta | `kubectl get gateway puerta` |
| Saber por qué puerto se entra | `docker ps --filter name=kindccm` |
| Llamar | `curl -H "Host: academia.test" http://localhost:PUERTO/notas` |

En `docker ps` busca algo como `0.0.0.0:32768->80/tcp`: el puerto es el primero, y cambia cada vez. El `-H` hace falta porque `academia.test` no existe en internet. Así le dices a la puerta por quién preguntas.

## Conexiones

- La lista es una función definida a trozos. Se mira la dirección, luego la ruta, y entre varias reglas que encajan gana **la más larga**, que es la más concreta. No importa en qué orden las hayas escrito.
- Con un peso del 10 % y $n$ peticiones, las que van a la nueva tienen media $0{,}1\,n$ y desviación típica $\sqrt{0{,}09\,n}$. Con 300, $30 \pm 5{,}2$. Con 10 peticiones, la probabilidad de que no vaya **ninguna** es $0{,}9^{10} \approx 0{,}35$. Un canario necesita gente.

```{anywidget} ../widgets/hilo.mjs
{"hilos":[
{"libro":"ciberseguridad","ruta":"/capitulos/https","texto":"Qué garantiza el candado del navegador, y qué no."},
{"libro":"ciberseguridad","ruta":"/capitulos/firmar","texto":"Cómo se comprueba una firma sin conocer a quien firma."},
{"libro":"git","ruta":"/capitulos/pages","texto":"Tener una web con su dirección y su candado, sin nada de esto."}
]}
```

## La grieta

Ya tienes todas las piezas: imágenes, datos, redes, copias, relevos y una puerta.

Falta lo más difícil, que es juntarlas en algo que use alguien.

## Ejercicios

1. **¿Quién contesta?** Con la lista del capítulo, di a qué servicio va: a) `academia.test/notas/2B`; b) `academia.test/apuntes`; c) `academia.test/Notas`; d) `www.academia.test/`.

2. **Falta alguien.** Aplicas el Gateway y la HTTPRoute sin ningún error. `kubectl get gateway` no enseña ninguna dirección, y no entra nadie. ¿Qué falta?

3. **Otra oficina.** Añade a la lista que `academia.test/horario` vaya a un servicio que se llama `horario`. Escribe solo el trozo nuevo. ¿Tiene que ir antes que los otros?

4. **El canario.** Pones la versión nueva al 5 %. En una hora entran 40 personas, una vez cada una, y no se queja nadie. ¿Puedes subirla al 100 %? ¿Cuánta gente la ha visto, más o menos?

5. **«No es seguro».** Entras en la web de tu academia y el navegador dice que el certificado ha caducado. ¿Está rota la web? ¿Alguien la ha atacado? ¿Qué se hace para que no vuelva a pasar?

6. **¿Verdadero o falso?**
   - a) Con un Gateway hace falta un `NodePort` para cada servicio.
   - b) Una HTTPRoute sin ningún controlador no hace nada.
   - c) Ingress ya no funciona.
   - d) Con pesos 90 y 10, de cada diez peticiones exactamente una va a la nueva.

7. **¿Cuántas hacen falta?** La versión nueva falla una de cada 50 veces, y recibe el 10 % de la gente. ¿Cuántas personas tienen que entrar en la página para que esperes ver un fallo? ¿Con qué probabilidad no verías ninguno después de que entren 500?

8. **¿Dos puertas?** Alguien propone tener una puerta para cada programa, «por si se rompe una». Di una ventaja y dos inconvenientes. ¿Cómo se consigue lo mismo con una sola?

## Solucionario

1. a) `notas`. b) `web`. c) `web`: distingue mayúsculas de minúsculas. d) Nadie: `www.academia.test` no está en la lista.

2. El controlador, la recepcionista. Los archivos están bien, y nadie los lee.

3. No importa el orden: gana la ruta más larga que encaje.

   ```yaml
       - matches:
           - path:
               type: PathPrefix
               value: /horario
         backendRefs:
           - name: horario
             port: 80
   ```

4. Todavía no. La han visto unas dos personas, y puede que ninguna: $0{,}95^{40} \approx 0{,}13$. Que no se queje nadie no dice casi nada.

5. Ni una cosa ni la otra, casi siempre: a alguien se le ha pasado renovarlo. Mientras tanto el navegador no puede asegurar que sea la de verdad. Se pone un programa que lo renueve solo, y un aviso por si falla.

6. a) **Falso.** Los servicios pueden ser `ClusterIP`: por fuera solo se ve la puerta. b) **Verdadero.** c) **Falso.** Funciona, pero está congelado. d) **Falso.** Es lo que sale de media.

7. Falla $0{,}1 \cdot \frac{1}{50} = \frac{1}{500}$ de las visitas: hacen falta unas **500** para esperar un fallo. Y aun así, la probabilidad de no ver ninguno es $\left(1 - \frac{1}{500}\right)^{500} \approx 0{,}37$.

8. Ventaja: si una se rompe, las otras siguen. Inconvenientes: más direcciones y certificados que mantener, y más sitios por los que entrar. Con una sola se consigue poniendo **varias copias** del controlador, detrás de un mismo balanceador.
