#!/usr/bin/env bash
# Збирає образ і запускає застосунок в одному контейнері.
# Запуск: bash scripts/run-container.sh      (інший порт: PORT=8001 bash scripts/run-container.sh)
set -euo pipefail

IMAGE=expenses-app
CONTAINER=expenses-single
PORT="${PORT:-8000}"

# Переходимо в корінь проєкту, щоб скрипт працював з будь-якої папки
cd "$(dirname "$0")/.."

echo "1/3 Збираю образ $IMAGE..."
docker build -t "$IMAGE" .

echo "2/3 Запускаю контейнер $CONTAINER..."
# Прибираємо контейнер від попереднього запуску, якщо він є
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
