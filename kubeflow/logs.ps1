# Показує результати кроків останнього запуску конвеєра.

# Логи приходять у UTF-8: без цього українські літери в консолі зіпсуються
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

# Workflow - це один запуск конвеєра; беремо найновіший
$run = kubectl get workflows -n kubeflow --sort-by=.metadata.creationTimestamp -o name | Select-Object -Last 1
$name = $run.Split('/')[1]
kubectl get workflows $name -n kubeflow

# Поди "impl" виконують сам код кроків (поди "driver" лише готують запуск)
kubectl logs -n kubeflow -l "workflows.argoproj.io/workflow=$name" -c main --prefix --tail=-1 --max-log-requests=20 |
    Where-Object { $_ -match '-impl-' -and $_ -match 'Усього прикладів|Модель навчена|accuracy =|Опис:' } |
    ForEach-Object { $_ -replace '^\[[^\]]+\] ', '' }
