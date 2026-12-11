# notes-api-postgres

A small FastAPI notes API backed by PostgreSQL, running in Docker containers. The database lives in a Docker volume, so notes survive when the container is deleted. Two bash scripts back up and restore the database. A GitHub Actions workflow runs the tests and builds the image.

## What is inside

- `app.py`: the API (`GET /health`, `POST /notes`, `GET /notes`)
- `test_app.py`: pytest test for `/health`
- `Dockerfile`: builds the API image
- `backup.sh`: dumps the database to `backups/` with `pg_dump`
- `restore.sh`: loads a dump file back into PostgreSQL
- `.github/workflows/ci.yml`: runs pytest and `docker build` on every push to `main`

## How to run

You need Docker. Everything below was tested in Google Cloud Shell.

1. Create a network so the containers can find each other by name:

        docker network create notes-net

2. Start PostgreSQL with a named volume:

        docker run -d --name notes-db --network notes-net -e POSTGRES_PASSWORD=parola123 -v pgdata:/var/lib/postgresql/data postgres:16

3. Create the table (the API does not create it by itself):

        docker exec notes-db psql -U postgres -c "CREATE TABLE notes (id SERIAL PRIMARY KEY, content TEXT NOT NULL, created_at TIMESTAMP DEFAULT NOW());"

4. Build and start the API:

        docker build -t notes-api .
        docker run -d --name notes-app --network notes-net -p 8000:8000 -e DB_PASSWORD=parola123 notes-api

5. Try it:

        curl http://localhost:8000/health
        curl -X POST http://localhost:8000/notes -H "Content-Type: application/json" -d '{"content": "first note"}'
        curl http://localhost:8000/notes

The password `parola123` is only for this local exercise. The same value must be used in `POSTGRES_PASSWORD` (database) and `DB_PASSWORD` (API).

## Persistence test

1. Add a note, then delete the database container (the volume is kept):

        docker rm -f notes-db

2. `curl http://localhost:8000/notes` now returns `Internal Server Error`, because the API has no database.

3. Start the container again with the same command as in "How to run", step 2. Wait a few seconds, then:

        curl http://localhost:8000/notes

The notes are back, because the data is in the `pgdata` volume, not in the container. The API container does not need a restart.

## Backup and restore

Make `backup.sh` and `restore.sh` executable once:

    chmod +x backup.sh restore.sh

Create a backup (saved as `backups/notes_DATE_TIME.sql`):

    ./backup.sh

To test a full restore, delete the container and the volume. This destroys all data in the database, so make a backup first:

    docker rm -f notes-db
    docker volume rm pgdata

Start a new empty PostgreSQL (step 2 of "How to run"), then restore from the backup file:

    ./restore.sh backups/notes_DATE_TIME.sql
    curl http://localhost:8000/notes

The notes come back from the dump file, in a database that started empty. The `backups/` folder is in `.gitignore`, so dumps are not pushed to GitHub.

## Tests

Run the tests locally (inside a virtual environment):

    pip install -r requirements.txt
    pytest -v

The automated test covers only `GET /health`. The routes that use the database (`POST /notes`, `GET /notes`) were checked manually with `curl`, as described above.

## Limitations

- One table, no authentication, no update or delete routes.
- A new database connection is opened on every request, with no error handling. This is on purpose, to keep the code short.
- The API does not create the table; it has to be created once (step 3 of "How to run").
- `restore.sh` does not check that the file exists or whether `psql` reported errors.
- After a forced stop of the database container, `id` values can skip numbers. This is normal for PostgreSQL sequences.

## Troubleshooting

Check each step before moving on:

- `docker ps`: the container should be `Up`.
- `docker logs notes-db`: look for `database system is ready to accept connections`.
- `docker logs notes-app`: look for `Uvicorn running on http://0.0.0.0:8000`.
- `docker network ls` and `docker volume ls`: `notes-net` and `pgdata` should be listed.
- `Internal Server Error` on `/notes`: the database is down, the password in `DB_PASSWORD` does not match `POSTGRES_PASSWORD`, or the table was not created.
- Port mapping is `-p host-port:container-port`; here `8000:8000`.
