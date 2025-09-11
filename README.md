Proyecto FastAPI + Redis para desplegar en Render

Descripción

- API en FastAPI que almacena y consulta una lista en Redis.
- Redis se usa desde su imagen oficial en un contenedor separado.
- Ambos servicios están pensados para desplegarse como servicios separados en Render y comunicarse entre sí (REDIS_HOST=redis).

Archivos clave

- `Dockerfile` - Dockerfile para la API (Python 3.11).
- `docker-compose.yml` - Levanta `redis` y `api` para pruebas locales.
- `app/` - Código fuente de la API.
- `tests/` - Tests de integración que consumen la API HTTP.
- `render.yaml` - Ejemplo orientativo para desplegar ambos servicios en Render.

Uso local (requisitos: Docker, docker-compose)

1) Levantar los servicios:

```powershell
cd "c:\Users\reina\OneDrive\Desktop\Archivos\U\DevOps\TPs\Render"
 docker-compose up -d --build
```

2) Verificar API:

```powershell
# obtener la lista (vacía inicialmente)
Invoke-RestMethod http://localhost:8000/list

# agregar un elemento
Invoke-RestMethod -Method Post -Body (@{value='hola'} | ConvertTo-Json) -ContentType 'application/json' http://localhost:8000/list
```

3) Ejecutar tests (después de levantar los servicios):

```powershell
pytest -q
```

Despliegue en Render

- Crea dos servicios en Render (uno web service para la API y otro private service para Redis) o usa el `render.yaml` como guía en la configuración de infra.
- Asegúrate de setear la variable de entorno `REDIS_HOST` con el nombre del servicio de Redis (por defecto: `redis`).

Notas

- El `render.yaml` incluido es orientativo; la UI de Render permite crear y vincular servicios también.
