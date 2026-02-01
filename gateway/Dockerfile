# gateway/Dockerfile
FROM python:3.10-slim

WORKDIR /app

# Копируем requirements.txt и устанавливаем зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем всё содержимое gateway/ в /app
COPY . .

# Запускаем шлюз
CMD ["python", "app.py"]
