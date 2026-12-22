#!/usr/bin/env bash
set -euo pipefail

IMAGE=expenses-app
CONTAINER=expenses-single
PORT="${PORT:-8000}"

cd "$(dirname "$0")/.."

echo "1/3 Збираю образ $IMAGE..."
docker build -t "$IMAGE" .

echo "2/3 Запускаю контейнер $CONTAINER..."
docker rm -f "$CONTAINER" >/dev/null 2>&1 || true
docker run -d --name "$CONTAINER" -p "$PORT:8000" "$IMAGE"

echo "3/3 Чекаю, поки застосунок відповість..."
for _ in $(seq 1 30); do
    if curl -fs "http://localhost:$PORT/expenses" >/dev/null; then
        echo "Готово: http://localhost:$PORT"
        exit 0
    fi
    sleep 1
done

echo "Застосунок не відповів за 30 секунд. Логи контейнера:" >&2
docker logs "$CONTAINER" >&2
exit 1
