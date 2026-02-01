# auth_service/Dockerfile
FROM python:3.10-slim

WORKDIR /app

# Копируем requirements.txt и устанавливаем зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем всё содержимое auth_service/ в /app
COPY . .

# Запускаем как обычный скрипт (не модуль!)
CMD ["python", "app.py"]
