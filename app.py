import os
from collections.abc import Mapping

from sqlalchemy import (
    URL,
    Column,
    DateTime,
    Identity,
    Integer,
    MetaData,
    Table,
    Unicode,
    create_engine,
    func,
    text,
)
from sqlalchemy.engine import Engine

DATABASE_NAME = "PythonDev"

metadata = MetaData()
contacts = Table(
    "Contacts",
    metadata,
    Column("id", Integer, Identity(), primary_key=True),
    Column("name", Unicode(100), nullable=False),
    Column("email", Unicode(255), nullable=False),
    Column("city", Unicode(100)),
    Column("created_at", DateTime, nullable=False, server_default=func.sysdatetime()),
    schema="dbo",
)


def database_url_from_env(environ: Mapping[str, str] | None = None) -> URL:
    config = os.environ if environ is None else environ
    required = ("DB_SERVER", "DB_NAME", "DB_USER", "DB_PASSWORD")
    missing = [key for key in required if not config.get(key)]
    if missing:
        raise ValueError(f"Missing required database environment variables: {', '.join(missing)}")

    return URL.create(
        "mssql+pyodbc",
        username=config["DB_USER"],
        password=config["DB_PASSWORD"],
        host=config["DB_SERVER"],
        port=int(config.get("DB_PORT", "1433")),
        database=config["DB_NAME"],
        query={
            "driver": "ODBC Driver 18 for SQL Server",
            "Encrypt": "yes",
            "TrustServerCertificate": "yes",
        },
    )


def create_database_engine(environ: Mapping[str, str] | None = None) -> Engine:
    return create_engine(database_url_from_env(environ), pool_pre_ping=True)


def ensure_database_exists(environ: Mapping[str, str] | None = None) -> None:
    config = dict(os.environ if environ is None else environ)
    config["DB_NAME"] = "master"
    engine = create_database_engine(config)
    try:
        with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as connection:
            connection.execute(
                text("IF DB_ID(:database_name) IS NULL CREATE DATABASE [PythonDev]"),
                {"database_name": DATABASE_NAME},
            )
    finally:
        engine.dispose()


def main() -> None:
    ensure_database_exists()
    engine = create_database_engine()
    try:
        metadata.create_all(engine)
        with engine.connect() as connection:
            version = connection.execute(text("SELECT @@VERSION")).scalar_one()
        print(f"Database {DATABASE_NAME} is ready. Table dbo.Contacts is ready.")
        print(f"Connected to: {version.splitlines()[0]}")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
