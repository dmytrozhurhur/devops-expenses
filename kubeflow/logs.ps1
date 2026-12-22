[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$run = kubectl get workflows -n kubeflow --sort-by=.metadata.creationTimestamp -o name | Select-Object -Last 1
$name = $run.Split('/')[1]
kubectl get workflows $name -n kubeflow

kubectl logs -n kubeflow -l "workflows.argoproj.io/workflow=$name" -c main --prefix --tail=-1 --max-log-requests=20 |
    Where-Object { $_ -match '-impl-' -and $_ -match 'Усього прикладів|Модель навчена|accuracy =|Опис:' } |
    ForEach-Object { $_ -replace '^\[[^\]]+\] ', '' }
