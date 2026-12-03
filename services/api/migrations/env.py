from alembic import context

from gateway.db import make_engine

engine = make_engine()
try:
    with engine.connect() as connection:
        context.configure(connection=connection)
        with context.begin_transaction():
            context.run_migrations()
finally:
    engine.dispose()
