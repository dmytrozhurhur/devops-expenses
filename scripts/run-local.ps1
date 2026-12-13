# Запускає застосунок на комп'ютері (без Docker), а базу бере з контейнера expenses-db.
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot)

# Віртуальне середовище та залежності
if (-not (Test-Path .venv)) { python -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -q -r requirements.txt

# Налаштування з .env -> рядок підключення до бази
$cfg = Get-Content .env | Where-Object { $_ -match '^\w+=' } | Out-String | ConvertFrom-StringData
$env:DATABASE_URL = "postgresql+psycopg://$($cfg.POSTGRES_USER):$($cfg.POSTGRES_PASSWORD)@127.0.0.1:5432/$($cfg.POSTGRES_DB)"

# Порт 8001, бо 8000 зайнятий контейнером із кроку 3
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8001
