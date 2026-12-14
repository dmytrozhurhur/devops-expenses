# Образ для кроків конвеєра Kubeflow.
# Основа - образ застосунку з ЛР4: там уже є Python, scikit-learn, код ml/ та dataset.csv
FROM expenses-ml:latest

# Кроки конвеєра записують файли в службові папки, тому потрібен root
USER root

# Бібліотека Kubeflow Pipelines тієї ж версії, що й сервер у кластері
RUN pip install --no-cache-dir kfp==2.18.3

# Щоб крок міг зробити "from ml.train import ..." з будь-якої папки
ENV PYTHONPATH=/app
