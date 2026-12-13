#!/usr/bin/env bash
# Розгортає весь застосунок (app, PostgreSQL, pgAdmin) однією командою.
# Запуск: bash scripts/deploy.sh
set -euo pipefail

cd "$(dirname "$0")/.."

echo "1/4 Перевіряю Docker..."
if ! docker info >/dev/null 2>&1; then
    echo "Docker не запущений. Відкрийте Docker Desktop і повторіть." >&2
    exit 1
fi

echo "2/4 Перевіряю налаштування (.env)..."
if [ ! -f .env ]; then
    # На новому сервері .env ще немає: створюємо зі зразка з випадковими паролями
    while IFS= read -r line; do
        if [[ "$line" == *=change_me ]]; then
            line="${line%change_me}$(od -An -N12 -tx1 /dev/urandom | tr -d ' \n')"
        fi
        printf '%s\n' "$line"
    done < .env.example > .env
    echo "Створено .env, паролі записані в ньому."
fi

echo "3/4 Збираю образ і запускаю контейнери..."
docker compose up -d --build

echo "4/4 Чекаю, поки застосунок відповість..."
for _ in $(seq 1 60); do
    if curl -fs http://localhost:8000/expenses >/dev/null; then
        docker compose ps --format 'table {{.Service}}\t{{.Status}}\t{{.Ports}}'
        echo "Готово. Застосунок: http://localhost:8000   pgAdmin: http://localhost:5050"
        exit 0
    fi
    sleep 1
done

echo "Застосунок не відповів. Логи:" >&2
docker compose logs --tail 30 app >&2
exit 1
