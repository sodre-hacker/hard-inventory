# =============================================
# Dockerfile - Inventário Housi (Google Cloud Run)
# =============================================
FROM python:3.12-slim

# Evita .pyc e ativa logs em tempo real
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Dependências do sistema (psycopg2 precisa do libpq)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Instala dependências Python primeiro (aproveita cache do Docker)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia o restante do código
COPY . .

# Cloud Run injeta a variável PORT automaticamente (padrão 8080)
ENV PORT=8080
EXPOSE 8080

# Gunicorn como servidor de produção
# --timeout 0 desativa o timeout do worker (Cloud Run já controla isso)
CMD exec gunicorn --bind :$PORT --workers 4 --threads 8 --timeout 0 app:app
