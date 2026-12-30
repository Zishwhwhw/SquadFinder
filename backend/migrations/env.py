from alembic import context

from app.db import engine
from app.models import Base


def migrate(connection=None):
    context.configure(
        connection=connection,
        url=engine.url,
        target_metadata=Base.metadata,
        literal_binds=connection is None,
    )
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    migrate()
else:
    with engine.connect() as conn:
        migrate(conn)
