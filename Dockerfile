FROM python:3.11-slim

# -----------------------------
# 1. Instalar dependencias del sistema
# -----------------------------
RUN apt-get update && apt-get install -y \
    default-mysql-client \
    cron \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# -----------------------------
# 2. Crear directorios de backup y logs
# -----------------------------
RUN mkdir -p /backup/sql_backup /backup/json_backup /logs

# -----------------------------
# 3. Copiar archivos del proyecto
# -----------------------------
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backup.py .
COPY run.sh .

# -----------------------------
# 4. Configurar Cron (cada 10 minutos)
# -----------------------------
RUN echo "*/10 * * * * /usr/bin/python3 /app/backup.py >> /logs/cron.log 2>&1" \
    > /etc/cron.d/backup-cron

RUN chmod 0644 /etc/cron.d/backup-cron && \
    crontab /etc/cron.d/backup-cron

# -----------------------------
# 5. Permisos para run.sh
# -----------------------------
RUN chmod +x /app/run.sh

# -----------------------------
# 6. EntryPoint
# -----------------------------
CMD ["/app/run.sh"]
