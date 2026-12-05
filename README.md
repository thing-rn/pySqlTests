# SqlPyTests

## Python and SQL Server development environment

This project runs Python 3.12 and SQL Server 2022 with Docker Compose. The
application container includes Microsoft ODBC Driver 18, SQLAlchemy, and
`pyodbc`, and connects to the SQL Server service over the Compose network.

## Configure

1. Install Docker Desktop and start it.
2. In PowerShell, create the local environment file:

   ```powershell
   Copy-Item env.example .env
   ```

3. Read the SQL Server terms linked in `.env`, then set `ACCEPT_EULA=Y` only
   after accepting them. Replace `MSSQL_SA_PASSWORD` with a unique, strong
   password. Keep `.env` private; it is excluded from Git.

## Start SQL Server and connect

From the project directory:

```powershell
docker compose up --build -d
docker compose exec app python src/main.py
```

Compose waits for SQL Server to pass its health check before starting the
application service. The Python code connects using the `DB_SERVER=sqlserver`
service name, creates the `PythonDev` database and `dbo.Contacts` table when
needed, and checks the connection.

Run the unit tests with:

```powershell
docker compose exec app python -m pytest -q
```

Stop the containers with `docker compose down`. The SQL Server data volume is
preserved.
