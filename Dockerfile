# Dockerfile

FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Команда по умолчанию будет переопределена в docker-compose.yml
CMD ["python", "--version"]