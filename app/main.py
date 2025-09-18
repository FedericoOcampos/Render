import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import redis.asyncio as aioredis

# Configuración para Render
REDIS_HOST = os.environ.get("REDIS_HOST", "localhost")
REDIS_PORT = int(os.environ.get("REDIS_PORT", 6379))
REDIS_LIST_KEY = "mylist"  # Valor fijo, ya no configurable

app = FastAPI(
    title="FastAPI + Redis List API",
    description="API para gestionar listas en Redis",
    version="1.0.0"
)
redis_client: aioredis.Redis | None = None

class Item(BaseModel):
    value: str

class HealthResponse(BaseModel):
    status: str
    redis_connected: bool


@app.on_event("startup")
async def startup_event():
    global redis_client
    redis_client = aioredis.Redis(
        host=REDIS_HOST, 
        port=REDIS_PORT, 
        decode_responses=True,
        socket_connect_timeout=5,
        socket_timeout=5,
        retry_on_timeout=True
    )
    try:
        # Ping para verificar conexión
        await redis_client.ping()
        print(f"✅ Connected to Redis at {REDIS_HOST}:{REDIS_PORT}")
    except Exception as e:
        print(f"❌ Failed to connect to Redis: {e}")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    global redis_client
    if redis_client:
        await redis_client.close()
        print("🔌 Redis connection closed")


@app.get("/", summary="Health Check")
async def root():
    """Endpoint de health check para verificar que la API esté funcionando"""
    redis_status = False
    if redis_client:
        try:
            await redis_client.ping()
            redis_status = True
        except:
            redis_status = False
    
    return HealthResponse(
        status="healthy" if redis_status else "redis_disconnected",
        redis_connected=redis_status
    )


@app.get("/list", summary="Get all items")
async def get_list():
    """Obtiene todos los elementos de la lista"""
    if not redis_client:
        raise HTTPException(status_code=503, detail="Redis not connected")
    
    try:
        items = await redis_client.lrange(REDIS_LIST_KEY, 0, -1)
        return {"items": items, "count": len(items)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Redis error: {str(e)}")


@app.post("/list", status_code=201, summary="Add item to list")
async def add_item(item: Item):
    """Agrega un elemento al final de la lista"""
    if not redis_client:
        raise HTTPException(status_code=503, detail="Redis not connected")
    
    try:
        list_length = await redis_client.rpush(REDIS_LIST_KEY, item.value)
        return {
            "added": item.value,
            "list_length": list_length
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Redis error: {str(e)}")


@app.delete("/list", status_code=204, summary="Clear all items")
async def clear_list():
    """Elimina todos los elementos de la lista"""
    if not redis_client:
        raise HTTPException(status_code=503, detail="Redis not connected")
    
    try:
        await redis_client.delete(REDIS_LIST_KEY)
        return
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Redis error: {str(e)}")


@app.get("/list/length", summary="Get list length")
async def get_list_length():
    """Obtiene la longitud de la lista"""
    if not redis_client:
        raise HTTPException(status_code=503, detail="Redis not connected")
    
    try:
        length = await redis_client.llen(REDIS_LIST_KEY)
        return {"length": length}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Redis error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)