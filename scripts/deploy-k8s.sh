#!/usr/bin/env bash
# Розгортає застосунок у Kubernetes однією командою.
# Запуск: bash scripts/deploy-k8s.sh
set -euo pipefail

cd "$(dirname "$0")/.."

echo "1/5 Перевіряю Docker та кластер..."
if ! docker info >/dev/null 2>&1; then
    echo "Docker недоступний. Відкрийте Docker Desktop і повторіть." >&2
    exit 1
fi
if ! kubectl get nodes >/dev/null 2>&1; then
    echo "Кластер недоступний. Увімкніть Kubernetes у Docker Desktop." >&2
    exit 1
fi
if [ ! -f .env ]; then
    echo "Немає файлу .env. Створіть його за зразком .env.example." >&2
    exit 1
fi

echo "2/5 Збираю образ застосунку..."
docker build -q -t expenses-app .

echo "3/5 Створюю або оновлюю Secret з .env..."
kubectl create secret generic expenses-secret --from-env-file=.env \
    --dry-run=client -o yaml | kubectl apply -f -

echo "4/5 Застосовую конфігурації..."
# Чи застосунок уже був запущений раніше
already_running=false
if kubectl get deployment app >/dev/null 2>&1; then
    already_running=true
fi
kubectl apply -f k8s/02-config-storage.yaml -f k8s/03-deployments.yaml -f k8s/04-log-reader.yaml \
    -f k8s/05-ingress.yaml
# Тег образу не змінюється, тому для нового коду поди треба перезапустити
if $already_running; then
    kubectl rollout restart deployment/app
fi

echo "5/5 Чекаю на готовність..."
for name in db app log-reader traefik; do
    kubectl rollout status "deployment/$name" --timeout=120s
done

for _ in $(seq 1 30); do
    if curl -fs http://localhost/expenses >/dev/null; then
        kubectl get deployments,services,ingress
        echo "Готово. Застосунок: http://localhost (через Ingress) або http://localhost:30080"
        exit 0
    fi
    sleep 1
done

echo "Застосунок не відповів. Останні рядки логу:" >&2
kubectl logs deployment/log-reader --tail=30 >&2
exit 1
