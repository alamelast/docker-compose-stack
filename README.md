# API de Reservas de Bicicletas

Despliegue con Docker Compose formado por Nginx (`web`), FastAPI (`api`) y PostgreSQL (`db`).

## Preparación

Crear el archivo con la contraseña de la base de datos antes de arrancar:

```bash
mkdir -p secrets
printf "bicipass_seguro_2026" > secrets/db_password.txt
chmod 644 secrets/db_password.txt

## Arrancar
docker compose up -d --build --wait

## Probar

# Comprobar salud y conexión a BD
curl -i http://localhost:8080/health
curl -i http://localhost:8080/ready

# Listar estaciones
curl -s http://localhost:8080/estaciones

# Crear y consultar reservas
curl -i -X POST http://localhost:8080/reservas \
  -H "Content-Type: application/json" \
  -d '{"usuario": "alamelas", "estacion": "Sol"}'

curl -s http://localhost:8080/reservas

## Detener

# Parar contenedores manteniendo los datos de PostgreSQL
docker compose down

# Parar contenedores y borrar también los datos (volumen)
docker compose down -v