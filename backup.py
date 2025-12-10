import os
import json
import subprocess
import mysql.connector
from codename import codename
from datetime import datetime


def backup_database():
    remote_host = os.getenv("REMOTE_DB_HOST")
    remote_port = os.getenv("REMOTE_DB_PORT")
    remote_user = os.getenv("REMOTE_DB_USER")
    remote_pass = os.getenv("REMOTE_DB_PASS")
    remote_name = os.getenv("REMOTE_DB_NAME")
    sql_dir = "/backup/sql_backup"
    json_dir = "/backup/json_backup"

    os.makedirs(sql_dir, exist_ok=True)
    os.makedirs(json_dir, exist_ok=True)

    random_name = codename(separator="-")
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")

    sql_filename = f"{random_name}-{timestamp}.sql"
    json_filename = f"{random_name}-{timestamp}.json"

    sql_path = os.path.join(sql_dir, sql_filename)
    json_path = os.path.join(json_dir, json_filename)

    #
    # ------------------------------
    #       SQL DUMP
    # ------------------------------
    #
    dump_cmd = [
        "mysqldump",
        f"-h{remote_host}",
        f"-P{remote_port}",
        f"-u{remote_user}",
        f"-p{remote_pass}",
        remote_name
    ]

    with open(sql_path, "w") as f:
        subprocess.run(dump_cmd, stdout=f, text=True, check=False)

    #
    # ------------------------------
    #     JSON EXPORT (estructura + datos)
    # ------------------------------
    #
    conn = mysql.connector.connect(
        host=remote_host,
        port=remote_port,
        user=remote_user,
        password=remote_pass,
        database=remote_name
    )

    cursor = conn.cursor()
    cursor.execute("SHOW TABLES")
    tables = [row[0] for row in cursor.fetchall()]

    db_json = {}

    for table in tables:
        # Structure
        cursor.execute(f"DESCRIBE {table}")
        structure = cursor.fetchall()

        # Data
        cursor.execute(f"SELECT * FROM {table}")
        rows = cursor.fetchall()

        columns = [desc[0] for desc in cursor.description]

        db_json[table] = {
            "structure": structure,
            "rows": [dict(zip(columns, row)) for row in rows]
        }

    conn.close()

    with open(json_path, "w", encoding="utf-8") as jf:
        json.dump(db_json, jf, indent=4, ensure_ascii=False)

    print(f"Backup generado:")
    print(f" → SQL: {sql_filename}")
    print(f" → JSON: {json_filename}")


if __name__ == "__main__":
    backup_database()
