from logging.config import fileConfig
import os
import re

from alembic import context
from sqlalchemy import engine_from_config, pool, text

# Alembic Config object providing access to values within alembic.ini.
config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Set target_metadata to your SQLAlchemy Base.metadata once models are defined
# (e.g., from src.models.base import Base; target_metadata = Base.metadata).
target_metadata = None

_SCHEMA_NAME_RE = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]*$")


def _get_target_schema() -> str:
    """Resolve and validate the target PostgreSQL schema for isolated migrations."""
    x_args = context.get_x_argument(as_dictionary=True)
    schema = x_args.get("schema") or os.getenv("DB_SCHEMA")
    if not schema:
        raise RuntimeError(
            "Target schema is required. Set DB_SCHEMA in the environment or pass "
            "'-x schema=<schema_name>' so migrations run in your own schema only."
        )
    if not _SCHEMA_NAME_RE.match(schema):
        raise ValueError(f"Invalid PostgreSQL schema name: {schema!r}")
    return schema


def _get_database_url() -> str:
    """Resolve the database URL from DATABASE_URL or alembic.ini."""
    url = os.getenv("DATABASE_URL") or config.get_main_option("sqlalchemy.url")
    if not url:
        raise RuntimeError(
            "Database URL is required. Set DATABASE_URL in the environment or "
            "configure sqlalchemy.url in alembic.ini."
        )
    return url


def _make_include_name(target_schema: str):
    """Restrict autogenerate inspection to the target schema only."""

    def include_name(name: str | None, type_: str, parent_names: dict) -> bool:
        if type_ == "schema":
            return name == target_schema
        return True

    return include_name


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode scoped to a single schema."""
    target_schema = _get_target_schema()
    url = _get_database_url()

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        version_table_schema=target_schema,
        include_schemas=True,
        include_name=_make_include_name(target_schema),
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode scoped to a single schema."""
    target_schema = _get_target_schema()
    section = config.get_section(config.config_ini_section, {})
    section["sqlalchemy.url"] = _get_database_url()

    connectable = engine_from_config(
        section,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        connection.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{target_schema}"'))
        connection.execute(text(f'SET search_path TO "{target_schema}"'))
        connection.commit()

        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            version_table_schema=target_schema,
            include_schemas=True,
            include_name=_make_include_name(target_schema),
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
