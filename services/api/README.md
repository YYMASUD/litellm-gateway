# Backend bootstrap

From the repository root with Docker Compose v2 and BuildKit:

```sh
export POSTGRES_PASSWORD="$(openssl rand -hex 24)"  # keep for this volume's lifetime
docker compose up --build -d api
curl --fail --retry 30 --retry-connrefused --retry-delay 1 http://localhost:8000/readyz
docker compose run --build --rm smoke
docker compose down
```

`/healthz` checks the process; `/readyz` requires the packaged Alembic head(s)
and Redis. Only the API is published, on loopback. The one-shot `migrate` service
runs before the API starts. `docker compose down -v` **deletes database data**;
use only on a disposable stack. This is a development entry point, not a TLS deployment.

For host development, set `DATABASE_URL` (SQLAlchemy `postgresql+psycopg://...`)
and `REDIS_URL`. From `services/api` install `requirements.txt` under Python 3.12,
run `alembic upgrade head`, then `uvicorn gateway.main:app`. New migrations
should extend the current head (`alembic revision -m 'description'`).
Route modules can use `request.app.state.engine` and `.redis` (synchronous).
The baseline `teams` table uses client-generated UUID primary keys and unique names.

The test profile uses a real HTTP gateway, PostgreSQL and Redis. A separate
test calls the pinned SDK against an ephemeral local HTTP fixture; it does
not establish compatibility with a live provider or exercise an inference route.
