from fastapi import FastAPI
import socket
import os
import redis
import psycopg
from contextlib import asynccontextmanager

DATABASE_URL = os.getenv("DATABASE_URL")
REDIS_HOST = os.getenv("REDIS_HOST", "redis")

r = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)

@asynccontextmanager
async def lifespan(app: FastAPI):
    global conn
    conn = psycopg.connect(DATABASE_URL)
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id SERIAL PRIMARY KEY,
                message TEXT NOT NULL
            );
        """)
        conn.commit()
    yield
    conn.close()

app = FastAPI(lifespan=lifespan)

@app.get("/")
def root():
    return {
        "message": "Event Platform API (async mode)",
        "hostname": socket.gethostname()
    }

@app.post("/events/{message}")
def create_event(message: str):
    r.lpush("events", message)
    return {"status": "queued"}

@app.get("/events")
def list_events():
    with conn.cursor() as cur:
        cur.execute("SELECT id, message FROM events")
        rows = cur.fetchall()
    return rows

@app.get("/health")
def health():
    return {"status": "ok"}

