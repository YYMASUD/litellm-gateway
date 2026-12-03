import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from redis import Redis
from redis.backoff import NoBackoff
from redis.exceptions import RedisError
from redis.retry import Retry
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from .db import make_engine, schema_heads


@asynccontextmanager
async def lifespan(app):
    app.state.engine = make_engine()
    app.state.schema_heads = schema_heads()
    app.state.redis = Redis.from_url(
        os.environ["REDIS_URL"], socket_connect_timeout=2, socket_timeout=2,
        retry=Retry(NoBackoff(), 0),
    )
    try:
        yield
    finally:
        app.state.redis.close()
        app.state.engine.dispose()


app = FastAPI(title="Team model gateway", lifespan=lifespan)


@app.get("/healthz")
def health():
    return {"status": "ok"}


@app.get("/readyz")
def ready(request: Request):
    state = request.app.state
    try:
        with state.engine.connect() as conn:
            versions = set(conn.scalars(text("SELECT version_num FROM alembic_version")))
        if versions == state.schema_heads and state.redis.ping():
            return {"status": "ready"}
    except (SQLAlchemyError, RedisError):
        pass
    return JSONResponse({"status": "not_ready"}, status_code=503)
