FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY ml ./ml
COPY tests ./tests

RUN python ml/train.py --out /model

RUN useradd --create-home appuser \
    && mkdir data \
    && chown appuser data
USER appuser

ENV DATABASE_URL=sqlite:////app/data/expenses.db \
    MODEL_DIR=/model

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
