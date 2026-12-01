FROM python:3.13-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
EXPOSE 8000
# Crea la base de datos (si no existe), las tablas y los datos iniciales; después levanta la API
CMD ["sh", "-c", "python -m app.seed --crear-bd && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
