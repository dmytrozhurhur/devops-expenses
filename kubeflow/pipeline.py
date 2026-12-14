"""ML-конвеєр Kubeflow: за описом витрати визначити її категорію.

Кроки: підготовка даних -> навчання -> оцінка accuracy -> передбачення.
Передбачення виконується, лише якщо accuracy не нижча за поріг.

Скомпілювати в YAML:   python pipeline.py
Скомпілювати й запустити:   python pipeline.py --host http://адреса:8080
"""

import argparse
from pathlib import Path

from kfp import Client, compiler, dsl
from kfp.dsl import Dataset, Input, Metrics, Model, Output

# Локальний образ (див. Dockerfile поруч); кожен крок - окремий под із нього
IMAGE = "expenses-kfp:1"
NAME = "expense-category"


def step(func):
    """Перетворює звичайну функцію на компонент конвеєра."""
    return dsl.component(func, base_image=IMAGE, install_kfp_package=False)


@step
def prepare_data(test_share: float, train_data: Output[Dataset], test_data: Output[Dataset]):
    """Ділить набір прикладів на навчальну та перевірочну частини."""
    import csv

    from sklearn.model_selection import train_test_split

    from ml.train import DATASET, load_dataset

    texts, labels = load_dataset(DATASET)
    x_train, x_test, y_train, y_test = train_test_split(
        texts, labels, test_size=test_share, random_state=42, stratify=labels
    )
    for path, x, y in [(train_data.path, x_train, y_train), (test_data.path, x_test, y_test)]:
        with open(path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["description", "category"])
            writer.writerows(zip(x, y))
    print(f"Усього прикладів: {len(texts)}, навчання: {len(x_train)}, перевірка: {len(x_test)}")


@step
def train_model(train_data: Input[Dataset], model: Output[Model]):
    """Навчає модель на навчальній частині та зберігає її у файл."""
    import joblib

    from ml.train import build_model, load_dataset

    texts, labels = load_dataset(train_data.path)
    joblib.dump(build_model().fit(texts, labels), model.path)
    print(f"Модель навчена на {len(texts)} прикладах, категорії: {sorted(set(labels))}")


@step
def evaluate_model(test_data: Input[Dataset], model: Input[Model], metrics: Output[Metrics]) -> float:
    """Рахує частку правильних відповідей на прикладах, яких модель не бачила."""
    import joblib
    from sklearn.metrics import accuracy_score

    from ml.train import load_dataset

    texts, labels = load_dataset(test_data.path)
    accuracy = float(accuracy_score(labels, joblib.load(model.path).predict(texts)))
    metrics.log_metric("accuracy", round(accuracy, 4))
    print(f"accuracy = {accuracy:.4f} на {len(texts)} прикладах")
    return accuracy


@step
def predict(model: Input[Model], description: str) -> str:
    """Визначає категорію для нового опису витрати."""
    import joblib

    category = str(joblib.load(model.path).predict([description])[0])
    print(f"Опис: {description!r} -> категорія: {category}")
    return category


@dsl.pipeline(name=NAME, description="Категорія витрати за її описом")
def expense_pipeline(
    description: str = "квиток на автобус до Харкова",
    test_share: float = 0.25,
    min_accuracy: float = 0.7,
):
    data = prepare_data(test_share=test_share)
    trained = train_model(train_data=data.outputs["train_data"])
    score = evaluate_model(test_data=data.outputs["test_data"], model=trained.outputs["model"])
    with dsl.If(score.outputs["Output"] >= min_accuracy, name="accuracy-ok"):
        predict(model=trained.outputs["model"], description=description)


def main():
    parser = argparse.ArgumentParser(description="Конвеєр категорій витрат")
    parser.add_argument("--host", help="адреса Kubeflow Pipelines; без неї лише компіляція")
    args = parser.parse_args()

    package = str(Path(__file__).with_name("pipeline.yaml"))
    compiler.Compiler().compile(expense_pipeline, package)
    print("Скомпільовано:", package)
    if not args.host:
        return

    client = Client(host=args.host)
    if not client.get_pipeline_id(NAME):
        client.upload_pipeline(package, pipeline_name=NAME)
    run = client.create_run_from_pipeline_package(
        package, arguments={}, run_name=f"{NAME}-run", enable_caching=False
    )
    result = client.wait_for_run_completion(run.run_id, timeout=900)
    print("Запуск", run.run_id, "завершено:", result.state)


if __name__ == "__main__":
    main()
