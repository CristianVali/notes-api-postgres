#!/bin/bash
mkdir -p backups
docker exec notes-db pg_dump -U postgres postgres > backups/notes_$(date +%F_%H%M).sql
echo "Backup salvat in backups/"
