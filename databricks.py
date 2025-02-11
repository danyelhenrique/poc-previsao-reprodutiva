"""Lê uma golden table pela SQL Statement Execution API do Databricks."""
import json
import os
import re
import urllib.request


def configured() -> bool:
    return all(os.getenv(v) for v in ("DATABRICKS_HOST", "DATABRICKS_TOKEN", "DATABRICKS_WAREHOUSE_ID"))


def query(table: str, limit: int = 100) -> list[dict]:
    if not re.fullmatch(r"\w+(\.\w+){0,2}", table):
        raise ValueError("nome de tabela inválido")
    body = {"warehouse_id": os.environ["DATABRICKS_WAREHOUSE_ID"], "wait_timeout": "30s",
            "statement": f"SELECT * FROM {table} LIMIT {int(limit)}"}
    req = urllib.request.Request(
        os.environ["DATABRICKS_HOST"].rstrip("/") + "/api/2.0/sql/statements",
        data=json.dumps(body).encode(),
        headers={"authorization": "Bearer " + os.environ["DATABRICKS_TOKEN"], "content-type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as res:
        data = json.load(res)
    if data["status"]["state"] != "SUCCEEDED":
        raise RuntimeError(f"consulta {data['status']['state']}")
    names = [c["name"] for c in data["manifest"]["schema"]["columns"]]
    return [dict(zip(names, row)) for row in data.get("result", {}).get("data_array", [])]
