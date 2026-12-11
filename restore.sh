#!/bin/bash
if [ -z "$1" ]; then
    echo "Folosire: ./restore.sh backups/fisier.sql"
    exit 1
fi
docker exec -i notes-db psql -U postgres postgres < "$1"
echo "Restaurare terminata"
