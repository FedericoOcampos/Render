import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import redis.asyncio as aioredis

REDIS_HOST = os.environ.get("REDIS_HOST", "redis")
REDIS_PORT = int(os.environ.get("REDIS_PORT", 6379))
REDIS_LIST_KEY = os.environ.get("REDIS_LIST_KEY", "mylist")

app = FastAPI(title="FastAPI + Redis list")
redis_client: aioredis.Redis | None = None

class Item(BaseModel):
    value: str


@app.on_event("startup")
async def startup_event():
    global redis_client
    redis_client = aioredis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
    try:
        # simple ping to ensure connection
        await redis_client.ping()
    except Exception:
        raise


@app.on_event("shutdown")
async def shutdown_event():
    global redis_client
    if redis_client:
        await redis_client.close()


@app.get("/list")
async def get_list():
    if not redis_client:
        raise HTTPException(status_code=503, detail="Redis not connected")
    items = await redis_client.lrange(REDIS_LIST_KEY, 0, -1)
    return {"items": items}


@app.post("/list", status_code=201)
async def add_item(item: Item):
    if not redis_client:
        raise HTTPException(status_code=503, detail="Redis not connected")
    await redis_client.rpush(REDIS_LIST_KEY, item.value)
    return {"added": item.value}


@app.post("/list/clear", status_code=204)
async def clear_list():
    if not redis_client:
        raise HTTPException(status_code=503, detail="Redis not connected")
    await redis_client.delete(REDIS_LIST_KEY)
    return
