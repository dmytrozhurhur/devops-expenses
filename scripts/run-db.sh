#!/usr/bin/env bash
set -euo pipefail

CONTAINER=expenses-db
VOLUME=expenses-db-data

cd "$(dirname "$0")/.."

if [ ! -f .env ]; then
    echo "Немає файлу .env. Створіть його за зразком .env.example" >&2
    exit 1
fi

docker rm -f "$CONTAINER" >/dev/null 2>&1 || true
docker run -d --name "$CONTAINER" \
    --env-file .env \
    -p 127.0.0.1:5432:5432 \
    -v "$VOLUME:/var/lib/postgresql/data" \
    postgres:17-alpine

echo "Чекаю, поки база буде готова..."
for _ in $(seq 1 60); do
    if docker exec "$CONTAINER" pg_isready -h 127.0.0.1 >/dev/null 2>&1; then
        echo "База готова: localhost:5432"
        exit 0
    fi
    sleep 1
done

echo "База не відповіла за 60 секунд. Логи:" >&2
docker logs "$CONTAINER" >&2
exit 1
