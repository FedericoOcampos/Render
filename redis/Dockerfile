# Dockerfile para Redis
FROM redis:7.2-alpine

# Copiar configuración personalizada si la necesitas
# COPY redis.conf /usr/local/etc/redis/redis.conf

# Crear directorio para logs si es necesario
RUN mkdir -p /var/log/redis && chown redis:redis /var/log/redis

# Exponer puerto estándar de Redis
EXPOSE 6379

# Comando para ejecutar Redis con configuración optimizada para Render
CMD ["redis-server", "--bind", "0.0.0.0", "--port", "6379", "--maxmemory", "128mb", "--maxmemory-policy", "allkeys-lru", "--save", "", "--appendonly", "no"]