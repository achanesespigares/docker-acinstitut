# La academia

Los proyectos del libro *Mirar y ver · Docker y Kubernetes* (capítulos 26 y 27): https://docker.antonychanes.com

Una web pequeña que enseña los grupos, los horarios y los boletines de una academia, y guarda notas.
La base de datos es la del proyecto 2 del libro de SQL: https://sql.antonychanes.com

## Con Compose

Hace falta Docker. En esta carpeta, crea un archivo `clave.txt` con una contraseña tuya, y después:

```
docker compose up -d --wait
```

Está en http://localhost:8080

## Con Kubernetes

Hacen falta el clúster del capítulo 20 y la misma `clave.txt`:

```
docker build -t academia:1 web
kind load docker-image academia:1 --name academia
kubectl apply -k .
```

## Antes de usarla de verdad

No pide usuario ni contraseña: cualquiera que llegue a la página puede guardar una nota.
Por eso solo se abre en tu ordenador. Los datos son inventados: no hay personas reales.
