# Базовий образ: офіційний Python у зменшеному варіанті
FROM python:3.13-slim

# Не створювати .pyc і одразу виводити логи в консоль
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Спочатку лише залежності: цей шар кешується, поки requirements.txt не змінюється
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Код застосунку
COPY app ./app
COPY ml ./ml
COPY tests ./tests

# Початкова модель в образі; конвеєр CD може підмонтувати у /model новішу
RUN python ml/train.py --out /model

# Звичайний користувач замість root і окрема папка для файлу бази SQLite
RUN useradd --create-home appuser \
    && mkdir data \
    && chown appuser data
USER appuser

ENV DATABASE_URL=sqlite:////app/data/expenses.db \
    MODEL_DIR=/model

EXPOSE 8000

# 0.0.0.0 потрібно, щоб застосунок був доступний ззовні контейнера
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
