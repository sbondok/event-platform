import os
import time
import redis
import psycopg

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
DATABASE_URL = os.getenv("DATABASE_URL")

r = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)

print("Worker starting...")

while True:
    try:
        _, message = r.brpop("events")
        print(f"Processing event: {message}")

        with psycopg.connect(DATABASE_URL) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO events (message) VALUES (%s)",
                    (message,)
                )
                conn.commit()

    except Exception as e:
        print("Error:", e)
        time.sleep(5)

