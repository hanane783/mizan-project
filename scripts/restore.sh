#!/bin/bash
# الاستعمال: ./scripts/restore.sh backups/mizan_XXXX.sql
set -e

if [ -z "$1" ]; then
  echo "Usage: ./scripts/restore.sh <file.sql>"
  exit 1
fi

docker compose exec -T db psql -U mizan mizan < "$1"
echo "Restore done from: $1"
