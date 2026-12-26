docker network create academia
docker volume create datos
docker build -t web .
docker run -d --name db --network academia \
  -v datos:/var/lib/postgresql \
  -v ./notas.sql:/docker-entrypoint-initdb.d/notas.sql:ro \
  -v ./clave.txt:/run/secrets/clave:ro \
  -e POSTGRES_PASSWORD_FILE=/run/secrets/clave \
  postgres:19-alpine
docker run -d --name web --network academia \
  -v ./clave.txt:/run/secrets/clave:ro \
  -e DB=db \
  -p 127.0.0.1:8080:8000 \
  web
