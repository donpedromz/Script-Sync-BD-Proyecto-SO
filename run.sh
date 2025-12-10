#!/bin/bash

echo "[INFO] Starting backup worker..."

# -------------------------------------
# 1. Test de conexión MySQL remota
# -------------------------------------
echo "[INFO] Testing remote DB connection..."

mysql --ssl=0 \
    -h"$REMOTE_DB_HOST" -P"$REMOTE_DB_PORT" \
    -u"$REMOTE_DB_USER" -p"$REMOTE_DB_PASS" \
    -e "SELECT 1;" "$REMOTE_DB_NAME"

if [ $? -ne 0 ]; then
    echo "[ERROR] No se pudo conectar a la base de datos remota."
else
    echo "[OK] Conexión exitosa a la base de datos remota."
fi

# -------------------------------------
# 2. Crear log y arrancar cron en primer plano
# -------------------------------------
touch /logs/cron.log

echo "[OK] Cron service started."

# Arrancar cron EN PRIMER PLANO (esto mantiene vivo el contenedor)
cron -f
