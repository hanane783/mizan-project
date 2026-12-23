#!/bin/bash
# نسخة احتياطية لقاعدة بيانات Mizan
set -e

mkdir -p backups
FILE="backups/mizan_$(date +%Y%m%d_%H%M%S).sql"

docker compose exec -T db pg_dump -U mizan mizan > "$FILE"

echo "Backup saved: $FILE"

# نحذف النسخ الأقدم من 14 يوماً
find backups -name "mizan_*.sql" -mtime +14 -delete
